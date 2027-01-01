import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
DATA_DIR = WEB_DIR / "data"


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_POST(self):
        if self.path != "/api/save-square":
            self.send_error(404, "Not Found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        body = json.loads(raw.decode("utf-8"))

        n = int(body.get("n", 0))
        payload = body.get("payload")
        if n < 4 or n > 1000 or not isinstance(payload, dict):
            self.send_error(400, "Invalid payload")
            return

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        target = DATA_DIR / f"square_{n}.json"
        target.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        response = json.dumps({"ok": True, "path": f"web/data/square_{n}.json"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8080), AppHandler)
    print("Serving web/ at http://127.0.0.1:8080 (POST /api/save-square enabled)")
    server.serve_forever()
