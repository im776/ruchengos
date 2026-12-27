#!/usr/bin/env python3
"""向 QEMU monitor 发任意 HMP 命令。用法: qemu-hmp.py <monitor.sock> "<command>" [more...]"""
import socket, sys, time
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.settimeout(5)
s.connect(sys.argv[1])
time.sleep(0.2)
try:
    s.recv(65536)
except Exception:
    pass
for cmd in sys.argv[2:]:
    s.sendall((cmd + "\n").encode())
    time.sleep(0.15)
    try:
        print(s.recv(4096).decode(errors="replace").strip())
    except Exception:
        pass
s.close()
