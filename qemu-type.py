#!/usr/bin/env python3
"""通过 QEMU monitor 向 VM 键盘逐字发送文本（sendkey）。
用法: qemu-type.py <monitor.sock> "text"   （文本里的空格、减号、斜杠、点、下划线、回车用 \n 表示回车）"""
import socket, sys, time

KEYMAP = {
    " ": "spc", "-": "minus", "/": "slash", ".": "dot", "_": "shift-minus",
    ",": "comma", ":": "shift-semicolon", "=": "equal", "'": "apostrophe",
    ";": "semicolon", "0": "0", "1": "1", "2": "2", "3": "3", "4": "4",
    "5": "5", "6": "6", "7": "7", "8": "8", "9": "9",
    "@": "shift-2", "&": "shift-7", "~": "shift-grave_accent", "`": "grave_accent", "|": "shift-backslash", ";": "semicolon", "$": "shift-4", "(": "shift-9", ")": "shift-0", "<": "shift-comma", ">": "shift-dot", "[": "bracket_left", "]": "bracket_right", "!": "shift-1", "#": "shift-3", "*": "shift-8", "?": "shift-slash", "\"": "shift-apostrophe", "=": "equal", "+": "shift-equal", "\\": "backslash",
}

def key_for(ch):
    if ch == "\n":
        return "ret"
    if ch in KEYMAP:
        return KEYMAP[ch]
    if ch.isupper():
        return "shift-" + ch.lower()
    return ch

sock, text = sys.argv[1], sys.argv[2]
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.settimeout(10)
s.connect(sock)
time.sleep(0.3)
try:
    s.recv(65536)
except Exception:
    pass
for ch in text:
    k = key_for(ch)
    s.sendall(("sendkey %s\n" % k).encode())
    time.sleep(0.06)
    try:
        s.recv(4096)
    except Exception:
        pass
time.sleep(0.3)
s.close()
print("typed", repr(text))
