import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dice_core import evaluate

# 本地运行时默认监听所有网卡；也可以设置 HOST=127.0.0.1 只允许本机访问
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
MAX_BODY = 4096

INDEX_FILE = Path(__file__).with_name("index.html")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return

        html = INDEX_FILE.read_text(encoding="utf-8")
        self._send(200, "text/html; charset=utf-8", html.encode("utf-8"))

    def do_POST(self):
        if self.path != "/roll":
            self.send_error(404)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or length > MAX_BODY:
                raise ValueError("请求过大或长度不对")
            body = self.rfile.read(length)
            data = json.loads(body)

            if not isinstance(data, dict):
                raise ValueError("请求格式不对")

            expr = data.get("expr")
            if not isinstance(expr, str):
                raise ValueError("缺少骰子表达式")

            total, lines = evaluate(expr)
            result = {"ok": True, "total": total, "lines": lines}

        except (ValueError, TypeError) as error:
            result = {"ok": False, "error": str(error)}

        payload = json.dumps(result, ensure_ascii=False).encode("utf-8")
        self._send(200, "application/json; charset=utf-8", payload)

    def _send(self, status, content_type, payload):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    if HOST in ("0.0.0.0", "::"):
        print(f"本机访问：http://127.0.0.1:{PORT}")
    else:
        print(f"打开网页：http://{HOST}:{PORT}")
    print("按 Ctrl+C 停止服务器。")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
