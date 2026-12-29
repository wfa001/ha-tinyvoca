"""Literal, bounded pronunciation rules, persisted atomically in app data."""
import json
import logging
import os
from pathlib import Path
import re
from threading import RLock

DEFAULTS = [
    dict(text="Home Assistant", replacement="Houm Assistent", variants=["Home Assistent"], enabled=True, case_sensitive=False, whole_words=True),
    dict(text="ID.3", replacement="Eidii drei", variants=["ID3", "ID 3"], enabled=True, case_sensitive=False, whole_words=True),
]
MAX_BYTES = 131072


def validate(rules):
    if not isinstance(rules, list) or len(rules) > 1000:
        raise ValueError("Bitte höchstens 1000 Regeln als Liste angeben.")
    clean = []
    for rule in rules:
        if not isinstance(rule, dict):
            raise ValueError("Ungültiger Eintrag.")
        item = {}
        for name in ("text", "replacement"):
            value = rule.get(name)
            if not isinstance(value, str) or not value.strip() or len(value) > 200 or any(ord(c) < 32 for c in value):
                raise ValueError("Text und Aussprache müssen 1 bis 200 Zeichen ohne Steuerzeichen enthalten.")
            item[name] = value.strip()
        variants = rule.get("variants", [])
        if not isinstance(variants, list) or len(variants) > 20 or any(not isinstance(v,str) or not v.strip() or len(v)>200 or any(ord(c)<32 for c in v) for v in variants):
            raise ValueError("Bitte höchstens 20 gültige Schreibvarianten angeben.")
        item["variants"] = list(dict.fromkeys(v.strip() for v in variants))
        for name, default in (("enabled", True), ("case_sensitive", False), ("whole_words", True)):
            value = rule.get(name, default)
            if not isinstance(value, bool):
                raise ValueError("Ungültige Schalterstellung.")
            item[name] = value
        clean.append(item)
    if len(json.dumps(clean,ensure_ascii=False).encode()) > MAX_BYTES:
        raise ValueError("Die Ausspracheliste ist zu groß (höchstens 128 KiB).")
    return clean


def compile_rules(rules):
    compiled = []
    for rule in rules:
        if not rule["enabled"]:
            continue
        words = sorted(set([rule["text"], *rule["variants"]]), key=len, reverse=True)
        pattern = "(?:" + "|".join(re.escape(w) for w in words) + ")"
        if rule["whole_words"]:
            pattern = r"(?<!\w)" + pattern + r"(?!\w)"
        compiled.append((re.compile(pattern, 0 if rule["case_sensitive"] else re.IGNORECASE), rule["replacement"]))
    return compiled


def apply_rules(text, compiled):
    # Match the original only; replacement text cannot trigger another rule.
    candidates = []
    for priority, (pattern, replacement) in enumerate(compiled):
        candidates.extend((m.start(), priority, m.end(), replacement) for m in pattern.finditer(text))
    candidates.sort()
    end, out = 0, []
    for start, _, stop, replacement in candidates:
        if start < end:
            continue
        out.extend((text[end:start], replacement))
        end = stop
    out.append(text[end:])
    return "".join(out)


class Pronunciations:
    def __init__(self, path=Path("/data/pronunciation/rules.json"), initial_rules=None):
        self.path = Path(path)
        self.lock = RLock()
        if self.path.exists():
            # Refuse damaged saved data instead of silently replacing user rules.
            if self.path.stat().st_size > MAX_BYTES:
                raise ValueError("Gespeicherte Ausspracheliste ist zu groß.")
            self.rules = validate(json.loads(self.path.read_text()))
            self.compiled = compile_rules(self.rules)
        else:
            self.save(DEFAULTS if initial_rules is None else initial_rules)

    def get(self):
        with self.lock:
            return json.loads(json.dumps(self.rules))

    def save(self, rules):
        rules = validate(rules)
        compiled = compile_rules(rules)
        payload = json.dumps(rules,ensure_ascii=False,indent=2)
        with self.lock:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            try:
                with tmp.open("w",encoding="utf-8") as handle:
                    os.chmod(tmp,0o600)
                    handle.write(payload)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(tmp,self.path)
            finally:
                tmp.unlink(missing_ok=True)
            self.rules, self.compiled = rules, compiled
        logging.info("Ausspracheliste gespeichert: %d Regeln",len(rules))

    def apply(self, text):
        with self.lock:
            compiled = self.compiled
        return apply_rules(text,compiled)
