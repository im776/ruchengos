#!/usr/bin/env python3
"""通过 QEMU monitor 抓屏并转成 PNG。用法: qemu-shot.py <monitor.sock> <out.png> [timeout]"""
import socket, sys, time, os
from PIL import Image

sock_path, out_png = sys.argv[1], sys.argv[2]
timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 10
ppm = out_png + ".ppm"
if os.path.exists(ppm):
    os.remove(ppm)

s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.settimeout(timeout)
s.connect(sock_path)
try:
    s.recv(65536)
except Exception:
    pass
s.sendall(b"screendump %s\n" % ppm.encode())
deadline = time.time() + timeout
while time.time() < deadline:
    if os.path.exists(ppm) and os.path.getsize(ppm) > 1000:
        break
    time.sleep(0.2)
s.close()
time.sleep(0.3)
Image.open(ppm).save(out_png)
print("saved", out_png, Image.open(out_png).size)
