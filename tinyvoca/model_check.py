"""Notify Home Assistant about stable upstream models without downloading them."""
import json
import logging
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request

PREFIX = "SebastianBodza/Kartoffel-TinyVoca-v"
INDEX = "https://huggingface.co/api/models?author=SebastianBodza&search=Kartoffel-TinyVoca&limit=100"
NOTIFY = "http://supervisor/core/api/services/persistent_notification/create"
STATE = Path("/data/model_check")
DAY = 86400


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def version(value):
    parts = [int(x) for x in value.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def newest(models):
    versions = []
    for model in models:
        name = model.get("id", "")
        if name.startswith(PREFIX) and not model.get("private") and not model.get("disabled"):
            suffix = name[len(PREFIX):]
            if re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,6}){1,2}", suffix):
                versions.append(suffix)
    return max(versions, key=version)


def check(installed, token, state):
    client = build_opener(ProxyHandler({}), NoRedirect())
    with client.open(INDEX, timeout=15) as result:
        latest = newest(json.loads(result.read(2_000_000)))
    logging.info("Modell installiert v%s, verfügbar v%s", installed, latest)
    if version(latest) > version(installed) and latest != state.get("notified"):
        payload = {
            "notification_id": "kartoffel_tinyvoca_model",
            "title": f"TinyVoca v{latest} auf Hugging Face verfügbar",
            "message": f"Installiert ist v{installed}. [Modell v{latest}]"
                       f"(https://huggingface.co/{PREFIX}{latest}) ist veröffentlicht. "
                       "Bitte warte auf eine passende App-Version und aktualisiere sie "
                       "manuell im App-Store. Das Modell bleibt bis dahin unverändert.",
        }
        request = Request(NOTIFY, data=json.dumps(payload).encode(),
                          headers={"Authorization": "Bearer " + token,
                                   "Content-Type": "application/json"})
        with client.open(request, timeout=15):
            state["notified"] = latest
    state.update(checked=time.time(), installed=installed, latest=latest)


def monitor():
    logging.basicConfig(level=logging.INFO)
    token = os.environ.pop("SUPERVISOR_TOKEN")
    installed = os.environ["MODEL_VERSION"]
    path = STATE / "status.json"
    try:
        state = json.loads(path.read_text())
    except (OSError, ValueError):
        state = {}
    while True:
        delay = state.get("checked", 0) + DAY - time.time()
        if state.get("installed") == installed and 0 < delay <= DAY:
            time.sleep(delay)
        try:
            check(installed, token, state)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(state))
            tmp.replace(path)
        except Exception as exc:
            logging.warning("Modellprüfung fehlgeschlagen (%s), neuer Versuch in einer Stunde",
                            type(exc).__name__)
            time.sleep(3600)


def launch():
    token = os.environ.pop("SUPERVISOR_TOKEN", "")
    os.environ.pop("HASSIO_TOKEN", None)
    try:
        options = json.loads(Path("/data/options.json").read_text())
        if options.get("model_check", True) and token:
            STATE.mkdir(mode=0o700, exist_ok=True)
            os.chown(STATE, 65533, 65533)
            subprocess.Popen([sys.executable, __file__, "monitor"], user=65533,
                             group=65533, extra_groups=[],
                             env=dict(os.environ, SUPERVISOR_TOKEN=token))
    except Exception as exc:
        logging.warning("Modellprüfung nicht gestartet (%s)", type(exc).__name__)
    os.execv(sys.executable, [sys.executable, "server.py"])


if __name__ == "__main__":
    if sys.argv[1:] == ["monitor"]:
        monitor()
    else:
        launch()
