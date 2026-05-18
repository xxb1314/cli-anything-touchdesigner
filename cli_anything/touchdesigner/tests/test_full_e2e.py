import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import subprocess
import sys
import threading


def _run(args):
    return subprocess.run(
        [sys.executable, "-m", "cli_anything.touchdesigner", *args],
        capture_output=True,
        text=True,
        check=True,
    )


def test_help_subprocess():
    result = _run(["--help"])
    assert "Control TouchDesigner through a local Web Server DAT bridge" in result.stdout


def test_bootstrap_print_subprocess():
    result = _run(["bootstrap", "--print"])
    assert result.stdout.startswith("exec(")
    assert "TouchDesigner main-thread Web API listening" in result.stdout


def test_status_against_fake_bridge():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            payload = {"ok": True, "touchdesigner": True, "project": "fake.toe"}
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        result = _run(["--port", str(server.server_address[1]), "--json", "status"])
        data = json.loads(result.stdout)
        assert data["ok"] is True
        assert data["project"] == "fake.toe"
    finally:
        server.shutdown()
        server.server_close()
