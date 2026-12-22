"""Notify Home Assistant about stable upstream models without downloading them."""
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request

from models import STORE, inspect_source

NOTIFY = "http://supervisor/core/api/services/persistent_notification/create"
STATE = Path("/data/model_check")
DAY = 86400


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check(active, token, state):
    client = build_opener(ProxyHandler({}), NoRedirect())
    latest, _ = inspect_source(active["repo"], active["revision"])
    logging.info("Modell installiert v%s, verfügbar v%s", active["version"], latest["version"])
    if (latest["commit"] != active["commit"] and latest["commit"] != state.get("notified")
            and int(latest["version"][2:]) >= int(active["version"][2:])):
        payload = {
            "notification_id": "kartoffel_tinyvoca_model",
            "title": f"TinyVoca v{latest['version']} auf Hugging Face verfügbar",
            "message": f"Installiert ist v{active['version']}. Eine neue Revision ist verfügbar. "
                       "Öffne die Modellverwaltung der App zum Prüfen und Aktivieren.",
        }
        request = Request(NOTIFY, data=json.dumps(payload).encode(),
                          headers={"Authorization": "Bearer " + token,
                                   "Content-Type": "application/json"})
        with client.open(request, timeout=15):
            state["notified"] = latest["commit"]
    state.update(checked=time.time(), installed=active["commit"], latest=latest["version"])


def monitor():
    logging.basicConfig(level=logging.INFO)
    token = os.environ.pop("SUPERVISOR_TOKEN")
    path = STATE / "status.json"
    try:
        state = json.loads(path.read_text())
    except (OSError, ValueError):
        state = {}
    while True:
        try:
            active = json.loads((STORE / "active.json").read_text())["active"]
        except (OSError, ValueError, KeyError):
            time.sleep(20)
            continue
        delay = state.get("checked", 0) + DAY - time.time()
        if state.get("installed") == active["commit"] and 0 < delay <= DAY:
            time.sleep(min(delay, 600))
            continue
        try:
            check(active, token, state)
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
