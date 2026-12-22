"""Download model data only. The inference runtime is pinned in the image."""
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import shutil
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import urlopen

DEFAULT = "SebastianBodza/Kartoffel-TinyVoca-Small"
LEGACY = "SebastianBodza/Kartoffel-TinyVoca-v0.6"
OLD_SHA = "b4eecc2dbec76c85449f85801ef22d60a6b60b71"
BUNDLED = Path(__file__).resolve().parent / "model"
STORE = Path("/data/models")
WEIGHTS = "model.safetensors"
CONFIG = "config.json"
HUB = "https://huggingface.co/"
MAX_SIZE = 128 * 1024**2
SHA = re.compile("[0-9a-f]{40}")


def source(repo, revision):
    repo, revision = repo.strip(), revision.strip()
    if repo == LEGACY and revision in ("", "main", OLD_SHA):
        return DEFAULT, "main"
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo, re.ASCII) or len(repo) > 193:
        raise ValueError("Repository als Anbieter/Name eingeben.")
    if not re.fullmatch(r"[\w./-]{1,160}", revision, re.ASCII):
        raise ValueError("Bitte Branch, Tag oder Commit angeben.")
    if any(not x or x.startswith(".") or x.endswith(".") or ".." in x
           for x in (repo + "/" + revision).split("/")):
        raise ValueError("Ungültiger Pfad in Repository oder Revision.")
    return repo, revision


def version(cfg):
    match = re.fullmatch(r"kartoffel-tinyvoca-v(\d{1,4})(?:-[\w-]+)?", cfg.get("model_format", ""))
    if not match:
        raise ValueError("Unbekanntes TinyVoca-Modellformat in config.json.")
    return "0." + str(int(match[1]))


def validate(cfg):
    # Limit allocations before constructing any Torch modules.
    base = json.loads((BUNDLED / CONFIG).read_text())
    dynamic = {"arch", "emotions", "extra_speakers", "model_format"}
    def fixed(data):
        return {k: v for k, v in data.items() if k not in dynamic}
    if fixed(cfg) != fixed(base):
        raise ValueError("Stimmen, Audioformat oder Vocoder sind inkompatibel.")
    arch = cfg["arch"]
    if not isinstance(arch, dict) or set(arch) - set(base["arch"]):
        raise ValueError("Nicht unterstützte Architektur.")
    for key, val in arch.items():
        limit = 512 if key in ("dim", "flow_dim") else 12
        if key == "default_noise_scale":
            if type(val) in (float, int) and 0 <= val <= 1:
                continue
        elif type(val) is int and 1 <= val <= limit:
            continue
        raise ValueError("Ungültige Dimension in arch.")
    if any(cfg.get(k) not in (None, base[k]) for k in ("extra_speakers", "emotions")):
        raise ValueError("Inkompatible Emotionsparameter.")
    return version(cfg)


def fetch(url, limit, dest=None):
    try:
        with urlopen(url, timeout=30) as resp:
            if not resp.geturl().startswith("https://"):
                raise ValueError("Unsichere Weiterleitung.")
            if dest is None:
                data = resp.read(limit + 1)
                if len(data) > limit:
                    raise ValueError("Metadaten zu groß.")
                return data
            end = time.monotonic() + 180
            with dest.open("wb") as file:
                while data := resp.read(256 * 1024):
                    if file.tell() + len(data) > limit or time.monotonic() > end:
                        raise ValueError("Download überschreitet das Größen- oder Zeitlimit.")
                    file.write(data)
    except HTTPError as exc:
        raise ValueError(f"Hugging Face HTTP {exc.code}. Quelle, Revision und Lesbarkeit prüfen.") from None
    except (URLError, TimeoutError, ConnectionError) as exc:
        raise ValueError("Hugging Face nicht erreichbar. Netzwerk prüfen.") from exc


def inspect_source(repo, revision):
    repo, revision = source(repo, revision)
    url = HUB + "api/models/" + repo + "/revision/" + quote(revision, safe="") + "?blobs=true"
    info = json.loads(fetch(url, 2_000_000))
    commit = info["sha"]
    if not SHA.fullmatch(commit):
        raise ValueError("Ungültige Commit-ID.")
    files = {f["rfilename"]: f for f in info["siblings"]}
    if CONFIG not in files or WEIGHTS not in files:
        raise ValueError("config.json oder model.safetensors fehlt.")
    sha = files[WEIGHTS].get("lfs", {}).get("sha256", "")
    size = files[WEIGHTS].get("size", 0)
    if not re.fullmatch("[a-f0-9]{64}", sha) or not 0 < size <= MAX_SIZE:
        raise ValueError("Keine gültige Prüfsumme oder unzulässige Modellgröße.")
    raw = fetch(HUB + repo + "/resolve/" + commit + "/" + CONFIG, 65536)
    return dict(repo=repo, revision=revision, commit=commit, version=validate(json.loads(raw)),
                sha256=sha, size=size, config_hash=hashlib.sha256(raw).hexdigest()), raw


def verify(folder, meta):
    raw = (folder / CONFIG).read_bytes()
    weights = folder / WEIGHTS
    if (hashlib.sha256(raw).hexdigest() != meta["config_hash"]
            or validate(json.loads(raw)) != meta["version"]
            or weights.stat().st_size != meta["size"]):
        raise ValueError("Modell unvollständig oder Konfiguration verändert.")
    with weights.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != meta["sha256"]:
            raise ValueError("Prüfsumme der Gewichte stimmt nicht.")


def bundled():
    data = json.loads((BUNDLED / "source.json").read_text())
    verify(BUNDLED, data)
    return data


def write_json(path, data):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as file:
        json.dump(data, file)
        os.fchmod(file.fileno(), 0o644)
        file.flush()
        os.fsync(file.fileno())
    tmp.replace(path)


class Manager:
    def __init__(self, factory, directory=STORE):
        self.factory = factory
        self.directory = directory
        directory.mkdir(exist_ok=True, parents=True)
        self.file = directory / "active.json"
        self.busy = threading.Lock()
        self.status = "Bereit."
        self.failed = False
        state = json.loads(self.file.read_text()) if self.file.exists() else {}
        self.options = state.get("options")
        self.previous = state.get("previous")
        self.cache = state.get("cache", [])
        for meta in (state.get("active"), self.previous, bundled()):
            if not meta:
                continue
            try:
                engine = self.load(self.path(meta), meta)
            except Exception:
                logging.exception("Modell %s nicht ladbar", meta["commit"][:12])
                self.failed = True
                self.status = "Gespeichertes Modell fehlerhaft. Ersatzmodell aktiv, bitte prüfen."
                continue
            self.active, self.engine = meta, engine
            if self.failed:
                logging.error("Ersatzmodell v%s aktiv", meta["version"])
            self.save(meta, self.previous, self.cache)
            break
        else:
            raise RuntimeError("Kein funktionsfähiges Modell.")

    def path(self, meta):
        if "folder" not in meta:
            return BUNDLED
        if not re.fullmatch(r"model-[a-zA-Z0-9_-]+", meta["folder"]):
            raise ValueError("Ungültiger Cache-Pfad.")
        return self.directory / meta["folder"]

    def load(self, folder, meta):
        verify(folder, meta)
        engine = self.factory(folder, meta)
        audio = engine.render("Guten Tag.", engine.default)
        if len(audio) < 4800 or not any(audio):
            raise ValueError("Sprachtest hat kein verwertbares Audio geliefert.")
        return engine

    def save(self, active, previous, cache):
        write_json(self.file, dict(active=active, previous=previous, cache=cache, options=self.options))

    def apply(self, repo, revision, action="apply", allow_older=False):
        if not self.busy.acquire(False):
            raise ValueError("Eine andere Prüfung läuft bereits.")
        try:
            self.failed = False
            self.status = "Prüfe Modellquelle …"
            if action == "reset":
                repo, revision = DEFAULT, "main"
            repo, revision = source(repo, revision)
            meta, raw = inspect_source(repo, revision)
            desc = f"v{meta['version']} ({meta['commit'][:12]})"
            if action == "check":
                self.status = f"Quelle erreichbar, Metadaten kompatibel. Gefunden: {desc}."
                return
            if int(meta["version"][2:]) < int(self.active["version"][2:]) and not allow_older:
                raise ValueError("Ältere Version erkannt. Rückstufung ausdrücklich bestätigen.")
            folder = None
            if action != "download":
                for item in [self.active, *self.cache, bundled()]:
                    if item["commit"] == meta["commit"] and item["repo"] == repo:
                        try:
                            verify(self.path(item), meta)
                        except (OSError, ValueError):
                            continue
                        folder = self.path(item)
                        if "folder" in item:
                            meta["folder"] = item["folder"]
                        break
            fresh = folder is None
            if fresh:
                self.status = "Lade " + desc + " herunter …"
                folder = Path(tempfile.mkdtemp(prefix="model-", dir=self.directory))
                meta["folder"] = folder.name
            try:
                if fresh:
                    (folder / CONFIG).write_bytes(raw)
                    fetch(HUB + repo + "/resolve/" + meta["commit"] + "/" + WEIGHTS,
                          meta["size"], folder / WEIGHTS)
                self.status = "Prüfe Gewichte und Sprachausgabe …"
                engine = self.load(folder, meta)
                items = [meta] + [i for i in [self.active, *self.cache]
                                  if i.get("folder") != meta.get("folder")]
                cache = {}
                for item in items:
                    if "folder" in item:
                        cache.setdefault(item["folder"], item)
                keep = list(cache.values())[:4]
                self.save(meta, self.active, keep)
            except Exception:
                if fresh:
                    shutil.rmtree(folder, ignore_errors=True)
                raise
            self.previous, self.active, self.engine = self.active, meta, engine
            self.status = "Aktiv: " + desc
            logging.info("Modell %s %s@%s aktiv", desc, repo, revision)
            for item in cache.values():
                if item not in keep and item != self.previous:
                    shutil.rmtree(self.path(item), ignore_errors=True)
        except Exception as exc:
            self.failed = True
            msg = str(exc) if type(exc) is ValueError else type(exc).__name__ + " beim Laden oder Validieren"
            self.status = f"{msg} Aktiv bleibt v{self.active['version']}."
            logging.error("Modellwechsel: %s", self.status)
            raise ValueError(self.status) from exc
        finally:
            self.busy.release()

    def configure(self, opts):
        """Apply changed native settings once. A UI choice survives ordinary restarts."""
        try:
            repo = opts.get("model_repository", DEFAULT)
            rev = opts.get("model_revision", "main")
            desired = list(source(repo, rev))
            if self.options == desired:
                return
            if (self.options is None and desired == [DEFAULT, "main"]
                    and [self.active["repo"], self.active["revision"]] != desired):
                self.options = desired
                self.save(self.active, self.previous, self.cache)
                return
            if desired == [self.active["repo"], self.active["revision"]]:
                self.options = desired
                self.save(self.active, self.previous, self.cache)
                return
            self.options = desired
            self.apply(*desired)
        except Exception as exc:
            self.failed = True
            if not self.status.endswith(".") or self.status == "Bereit.":
                self.status = "Ungültige Modelloptionen. Bisheriges Modell bleibt aktiv."
            logging.error("Startoptionen nicht übernommen: %s", exc)
