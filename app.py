import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from src.auditor import audit_square
from src.builder import build_square
from src.exporter import export_square_to_csv, export_square_to_excel

ROOT_DIR = Path(__file__).resolve().parent


class EngineHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.path = "/web/index.html"
            return super().do_GET()

        if parsed.path == "/api/export-zip":
            qs = parse_qs(parsed.query)
            try:
                n = int(qs.get("n", ["0"])[0])
            except ValueError:
                self.send_error(400, "???? ?????? ??? ?????")
                return
            if not (3 <= n <= 5000):
                self.send_error(400, "???? ???? ??? 3 ? 5000")
                return

            exports_dir = Path("exports")
            exports_dir.mkdir(parents=True, exist_ok=True)
            zip_path = exports_dir / f"magic_square_{n}x{n}_bundle.zip"

            try:
                import zipfile
                matrix, _, _, category = build_square(n)
                report, layers = audit_square(matrix, category)

                csv_path = exports_dir / f"magic_square_{n}x{n}.csv"
                export_square_to_csv(matrix, csv_path)

                layers_path = exports_dir / f"magic_square_{n}x{n}_layers.csv"
                if layers is not None:
                    import numpy as np
                    np.savetxt(layers_path, np.asarray(layers), delimiter=",", fmt="%d")

                report_path = exports_dir / f"magic_square_{n}x{n}_report.json"
                report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

                with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    if csv_path.exists():
                        zf.write(csv_path, arcname=f"matrix_{n}x{n}.csv")
                    if layers_path.exists():
                        zf.write(layers_path, arcname=f"layers_{n}x{n}.csv")
                    zf.write(report_path, arcname=f"report_{n}x{n}.json")

                payload = zip_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="{zip_path.name}"')
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return
            except Exception as exc:
                self.send_error(500, f"???? ????? ???? ZIP: {exc}")
                return

        if parsed.path in ("/api/generate", "/api/export", "/api/export-csv"):
            qs = parse_qs(parsed.query)
            try:
                n = int(qs.get("n", ["20"])[0])
                if n < 3 or n > 5000:
                    raise ValueError("أدخل رتبة بين 3 و 5000.")
                matrix, _, _, category = build_square(n)
                report, layers = audit_square(matrix, category)
            except Exception as exc:
                return self._send_json({"error": str(exc)}, status=400)

            if parsed.path == "/api/generate":
                return self._send_json({
                    "n": n,
                    "category": category,
                    "magic_constant": n * (n**2 + 1) // 2,
                    "matrix": matrix.tolist(),
                    "layers": layers.tolist(),
                    "report": report,
                })

            out_path = ROOT_DIR / "outputs" / f"Magic_Square_{n}x{n}.xlsx"
            export_square_to_excel(matrix, layers, report, out_path)
            data = out_path.read_bytes()
            self.send_response(200)
            self.send_header(
                "Content-Type",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            self.send_header(
                "Content-Disposition",
                f'attachment; filename="Magic_Square_{n}x{n}.xlsx"',
            )
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        return super().do_GET()


def main() -> None:
    host, port = "127.0.0.1", 8000
    server = ThreadingHTTPServer((host, port), EngineHandler)
    print(f"الواجهة تعمل على: http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nتم إيقاف الخادم.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()