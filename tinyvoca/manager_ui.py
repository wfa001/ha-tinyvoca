"""Internal Home Assistant Ingress page. No published host port."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
from pathlib import Path
import secrets
from threading import Thread
from urllib.parse import parse_qs

from models import DEFAULT, source
from pronunciation import DEFAULTS, MAX_BYTES, validate, compile_rules, apply_rules


class Page(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send(self, code, body, mime="text/plain"):
        payload = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def allowed(self):
        if self.client_address[0] != self.server.gateway:
            self.send_error(403)
            return False
        return True

    def do_GET(self):
        if not self.allowed():
            return
        manager = self.server.manager
        if self.path == "/pronunciation":
            return self.send(200,json.dumps(self.server.pronunciations.get()),"application/json")
        if self.path == "/status":
            return self.send(200, json.dumps(dict(active=manager.active, message=manager.status,
                                                  busy=manager.busy.locked(), failed=manager.failed)),
                             "application/json")
        if self.path.split("?")[0] != "/":
            return self.send_error(404)
        self.send(200, self.server.page.replace("CSRF_TOKEN", self.server.token), "text/html")

    def do_POST(self):
        if not self.allowed():
            return
        if self.path in ("/pronunciation", "/pronunciation/preview", "/pronunciation/reset"):
            return self.pronunciation_post()
        if self.path != "/change" or self.headers.get("X-Model-Token") != self.server.token:
            return self.send_error(403)
        if not self.headers.get("Content-Length", "").isdigit() or int(self.headers["Content-Length"]) > 2048:
            return self.send_error(413)
        manager = self.server.manager
        try:
            form = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode(), max_num_fields=6)
            action = form["action"][0]
            if action not in ("check", "apply", "download", "reset"):
                raise ValueError("Unbekannte Aktion.")
            repo, rev = (DEFAULT, "main") if action == "reset" else source(form["repo"][0], form["revision"][0])
            allow = form.get("older") == ["yes"]
        except (ValueError, KeyError):
            return self.send(400, "Bitte Repository und Revision prüfen.")
        if manager.busy.locked():
            return self.send(409, "Modellverwaltung beschäftigt.")
        def run():
            try:
                manager.apply(repo, rev, action, allow)
            except ValueError:
                pass  # The manager reports the error in /status and the app log.
        Thread(target=run, daemon=True).start()
        self.send(202, "OK")

    def pronunciation_post(self):
        if self.headers.get("X-Model-Token") != self.server.token:
            return self.send_error(403)
        raw_length = self.headers.get("Content-Length", "")
        if not raw_length.isdigit() or int(raw_length) > MAX_BYTES:
            return self.send_error(413)
        try:
            data = json.loads(self.rfile.read(int(raw_length)))
            if self.path.endswith("/preview"):
                text = data.get("text", "")
                if not isinstance(text,str) or len(text)>1500:
                    raise ValueError("Vorschautext: höchstens 1500 Zeichen.")
                rules = validate(data.get("rules"))
                return self.send(200,json.dumps({"text":apply_rules(text,compile_rules(rules))}),"application/json")
            self.server.pronunciations.save(DEFAULTS if self.path.endswith("/reset") else data)
            return self.send(200,json.dumps(self.server.pronunciations.get()),"application/json")
        except (ValueError,TypeError,AttributeError,UnicodeError) as exc:
            return self.send(400,str(exc))
        except OSError as exc:
            logging.error("Ausspracheliste speichern fehlgeschlagen: %s errno=%s", type(exc).__name__, exc.errno)
            return self.send(500,"Ausspracheliste konnte nicht gespeichert werden; bisherige Regeln bleiben aktiv.")


def serve(manager, pronunciations, host="0.0.0.0", port=8099, gateway="172.30.32.2"):
    server = ThreadingHTTPServer((host, port), Page)
    server.gateway = gateway
    server.manager = manager
    server.pronunciations = pronunciations
    server.token = secrets.token_hex(32)
    server.page = Path(__file__).with_name("models.html").read_text()
    Thread(target=server.serve_forever, daemon=True).start()
    return server
