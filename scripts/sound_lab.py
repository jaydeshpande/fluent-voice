#!/usr/bin/env python3
"""
Serve the sound lab on this computer only.

  sound_lab.py serve [--sound y_u] [--level A2] [--tab listen] [--module pharmacy] [--no-open]
  sound_lab.py results      print results saved since the last call, then file them away

The page is served on 127.0.0.1 with a one-time key. It can read the lab page and
the language packs, nothing else, and can save one kind of small JSON result.
Recordings never leave the browser tab. The server stops after two idle hours.
"""
import argparse
import http.server
import json
import secrets
import sys
import threading
import time
import urllib.parse
import webbrowser
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fluent_paths import active_pack, data_dir, ensure_data_dir, force_utf8_io, plugin_root  # noqa: E402

TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8"}
MAX_BODY = 64 * 1024
IDLE_SECONDS = 2 * 3600


def allowed_file(url_path: str):
    """Map a URL to a file inside lab/ or packs/, or None."""
    rel = urllib.parse.unquote(url_path).lstrip("/")
    if rel in ("", "lab", "lab/"):
        rel = "lab/index.html"
    root = plugin_root().resolve()
    target = (root / rel).resolve()
    if target.suffix not in TYPES or not target.is_file():
        return None
    for folder in (root / "lab", root / "packs"):
        if folder in target.parents:
            return target
    return None


def make_handler(token: str, state: dict):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _local(self) -> bool:  # refuse other host names (DNS rebinding)
            return self.headers.get("Host", "") in (f"127.0.0.1:{state['port']}", f"localhost:{state['port']}")

        def _send(self, code, body=b"", kind="application/json; charset=utf-8"):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            # YouTube's player needs to see which page embeds it.
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            state["last"] = time.time()
            if not self._local():
                return self._send(403)
            path = allowed_file(urllib.parse.urlsplit(self.path).path)
            if path is None:
                return self._send(404)
            self._send(200, path.read_bytes(), TYPES[path.suffix])

        def do_POST(self):
            state["last"] = time.time()
            if not self._local() or not secrets.compare_digest(self.headers.get("X-Lab-Key", ""), token):
                return self._send(403)
            size = int(self.headers.get("Content-Length") or 0)
            if self.path != "/api/result" or not 0 < size <= MAX_BODY:
                return self._send(400)
            try:
                data = json.loads(self.rfile.read(size))
                assert isinstance(data, dict) and data.get("v") == 1
            except (ValueError, AssertionError):
                return self._send(400)
            inbox = ensure_data_dir() / "lab-inbox"
            inbox.mkdir(exist_ok=True)
            name = f"{datetime.now():%Y%m%d-%H%M%S}-{secrets.token_hex(3)}.json"
            (inbox / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[Fluent Voice] Result saved: {name}", flush=True)
            self._send(200, b'{"saved": true}')
    return Handler


def serve(a) -> int:
    token = secrets.token_urlsafe(18)
    state = {"last": time.time(), "port": 0}
    server = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(token, state))
    state["port"] = server.server_address[1]
    query = {"pack": active_pack()}
    for key in ("sound", "level", "tab", "module"):
        if getattr(a, key):
            query[key] = getattr(a, key)
    url = f"http://127.0.0.1:{state['port']}/lab/?{urllib.parse.urlencode(query)}#key={token}"
    print(f"[Fluent Voice] Sound lab: {url}", flush=True)
    if not a.no_open:
        webbrowser.open(url)

    def watch():
        while time.time() - state["last"] < IDLE_SECONDS:
            time.sleep(30)
        server.shutdown()
    threading.Thread(target=watch, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def results() -> int:
    inbox = data_dir() / "lab-inbox"
    files = sorted(inbox.glob("*.json")) if inbox.exists() else []
    if not files:
        print("[]")
        return 0
    print(json.dumps([json.loads(f.read_text(encoding="utf-8")) for f in files], ensure_ascii=False, indent=2))
    done = inbox / "done"
    done.mkdir(exist_ok=True)
    for f in files:
        f.replace(done / f.name)
    return 0


def main() -> int:
    force_utf8_io()
    ap = argparse.ArgumentParser(description="Fluent Voice sound lab")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--sound")
    s.add_argument("--level")
    s.add_argument("--tab", choices=("listen", "say", "talk", "video"))
    s.add_argument("--module")
    s.add_argument("--port", type=int, default=0)
    s.add_argument("--no-open", action="store_true")
    sub.add_parser("results")
    a = ap.parse_args()
    return serve(a) if a.cmd == "serve" else results()


if __name__ == "__main__":
    sys.exit(main())
