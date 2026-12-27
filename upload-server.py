#!/usr/bin/env python3
"""VM 调试用的极简上传服务：POST /save/<name> 把 body 存到 /home/wangcheng/ruchengos/vm-inbox/<name>，GET /cmd 返回命令文本。"""
import http.server, os, socketserver

INBOX = "/home/wangcheng/ruchengos/vm-inbox"
os.makedirs(INBOX, exist_ok=True)

class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        name = os.path.basename(self.path.split("/save/")[-1]) or "unnamed"
        n = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(n)
        open(os.path.join(INBOX, name), "wb").write(data)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok\n")
    def do_GET(self):
        if self.path.startswith("/file/"):
            p = os.path.join(INBOX, os.path.basename(self.path))
            if os.path.exists(p):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(open(p, "rb").read())
            else:
                self.send_response(404)
                self.end_headers()
            return
        p = os.path.join(INBOX, "command.txt")
        self.send_response(200)
        self.end_headers()
        if os.path.exists(p):
            self.wfile.write(open(p, "rb").read())
    def log_message(self, *a):
        print("REQ", self.path, flush=True)

class S(socketserver.ThreadingTCPServer):
    allow_reuse_address = True

S(("0.0.0.0", 8888), H).serve_forever()
