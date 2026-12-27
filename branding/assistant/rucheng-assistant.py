#!/usr/bin/env python3
"""如承助手 — 常驻 AI 助手面板（Win10 浅色风格）

用法:
  rucheng-assistant              打开面板
  rucheng-assistant --ask TEXT   打开并直接提问
  rucheng-assistant --fix-last   带上上一条失败命令，让如承修复
"""
import os
import re
import sys
import json
import time
import html
import shutil
import subprocess
import threading
import urllib.request

from PyQt5 import QtCore, QtGui, QtWidgets

PORT = 8787
BASE = "http://127.0.0.1:%d" % PORT
CONF = os.path.expanduser("~/.config/rucheng")
ENVF = os.path.join(CONF, "rucheng.env")
WORK = os.path.expanduser("~/.local/share/rucheng")
FAILF = os.path.expanduser("~/.cache/rucheng/last_fail.json")
BIN = "/opt/rucheng/rucheng"
ICON = "/usr/share/icons/hicolor/32x32/apps/rucheng.png"

ACCENT = "#2b67ff"
FG = "#1f2430"
SUB = "#6b7280"
LINE = "#e3e6ee"
SOFT = "#f3f5f9"

# ---------- 失败命令脱敏 ----------
# rucheng-failtrack.sh 落盘前已经抹过一次；这里再抹一遍，兜住旧文件、手改的文件
# 以及「让如承修」把命令发给模型前的最后一道。原则：宁可多抹。
_SECRET_RES = [
    (re.compile(r"(?i)((?:^|[^\w])(?:--)?(?:password|passwd|pass|secret|token|apikey"
                r"|api[-_]key|auth|authorization|credential)(?:=|\s+))(\S+)"), r"\1<redacted>"),
    (re.compile(r"([A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Za-z0-9_]*=)(\S+)"), r"\1<redacted>"),
    (re.compile(r"(https?://[^:/\s]+:)([^@/\s]+)(@)"), r"\1<redacted>\3"),
    (re.compile(r"(^|\s)(?:sk|pk|ghp|gho|ghs|xox[baprs])-[A-Za-z0-9_-]{8,}"), r"\1<redacted>"),
    (re.compile(r"((?:curl|wget)[^|;&]*(?:--user|-u)\s+[^:\s]+:)(\S+)"), r"\1<redacted>"),
    (re.compile(r"((?:mysql|mysqldump|mariadb|smbclient|ldapsearch)[^|;&]*\s-p)(\S+)"), r"\1<redacted>"),
    (re.compile(r"((?:redis-cli|valkey-cli)[^|;&]*\s-a)\s*(\S+)"), r"\1 <redacted>"),
]


def redact(cmd):
    """把命令里的密码/令牌抹掉（会落盘、会发给模型，所以两处都要过）。"""
    out = str(cmd or "")
    for rx, rep in _SECRET_RES:
        out = rx.sub(rep, out)
    return out


def human(n):
    n = float(n)
    for u in ("B", "K", "M", "G", "T"):
        if n < 1024 or u == "T":
            return ("%d%s" % (n, u)) if u == "B" else ("%.1f%s" % (n, u))
        n /= 1024.0


def _statvfs(path):
    st = os.statvfs(path)
    total = st.f_blocks * st.f_frsize
    free = st.f_bavail * st.f_frsize
    return total, free


def persist_usage():
    """Live 会话的存储情况：casper 把持久化盘挂在 /cow，没有 /cow 就是纯内存模式。"""
    lines = []
    if os.path.isdir("/cow") and os.path.ismount("/cow"):
        try:
            total, free = _statvfs("/cow")
            used = total - free
            pct = int(used * 100 // total) if total else 0
            lines.append("持久化盘（casper-rw / /cow）：已用 %s / %s（%d%%），剩余 %s"
                         % (human(used), human(total), pct, human(free)))
            if pct >= 90:
                lines.append("⚠ 快写满了 —— 重启前建议清掉大文件，或换更大的持久化盘。")
        except OSError as e:
            lines.append("读不到持久化盘容量：%s" % e)
    else:
        lines.append("当前是纯内存模式（没挂持久化盘），本次会话的改动重启后不保留。")
        lines.append("要保存改动：用 GRUB 第一项「Rucheng OS 1.0」启动，并插着持久化盘。")
    try:
        total, free = _statvfs("/")
        used = total - free
        pct = int(used * 100 // total) if total else 0
        lines.append("会话层（/）：已用 %s / %s（%d%%），剩余 %s"
                     % (human(used), human(total), pct, human(free)))
    except OSError:
        pass
    return "\n".join(lines)


def load_env():
    if not os.path.exists(ENVF):
        return
    try:
        for line in open(ENVF, encoding="utf-8", errors="ignore"):
            line = line.strip()
            if line.startswith("export "):
                line = line[7:]
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))
    except Exception:
        pass


def health(timeout=0.7):
    try:
        with urllib.request.urlopen(BASE + "/api/health", timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def ensure_server(wait=10.0):
    load_env()
    h = health()
    if h:
        return h
    load_env()
    os.makedirs(CONF, exist_ok=True)
    os.makedirs(os.path.join(os.path.expanduser("~"), ".cache"), exist_ok=True)
    cfg = os.path.join(CONF, "config.json")
    if not os.path.exists(cfg) and os.path.exists("/opt/rucheng/config.example.json"):
        shutil.copyfile("/opt/rucheng/config.example.json", cfg)
    os.makedirs(WORK, exist_ok=True)
    web = os.path.join(WORK, "web")
    if not os.path.exists(web):
        try:
            os.symlink("/opt/rucheng/web", web)
        except OSError:
            pass
    log = open(os.path.expanduser("~/.cache/rucheng-assistant-server.log"), "ab")
    env = dict(os.environ)
    try:
        subprocess.Popen(
            [BIN, "--config", cfg, "--web", str(PORT), "--no-open"],
            stdout=log, stderr=log, stdin=subprocess.DEVNULL,
            start_new_session=True, cwd=WORK, env=env,
        )
    except Exception:
        return None
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(0.4)
        h = health(0.5)
        if h:
            return h
    return None


def sse_chat(message, on_delta, on_done, on_error):
    body = json.dumps({"message": message}).encode("utf-8")
    req = urllib.request.Request(BASE + "/api/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    ev = None
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            for raw in r:
                line = raw.decode("utf-8", "replace").rstrip("\r\n")
                if line.startswith("event:"):
                    ev = line[6:].strip()
                elif line.startswith("data:"):
                    try:
                        payload = json.loads(line[5:].strip())
                    except Exception:
                        continue
                    if ev == "delta":
                        t = payload.get("text", "")
                        if t:
                            on_delta(t)
                    elif ev == "done":
                        on_done(payload)
                    elif ev == "error":
                        on_error(payload)
    except Exception as e:  # noqa: BLE001
        on_error({"hint": str(e), "error": str(e)})


def read_last_fail(max_age=1800):
    try:
        st = os.stat(FAILF)
        if time.time() - st.st_mtime > max_age:
            return None
        d = json.load(open(FAILF, encoding="utf-8"))
        if d.get("cmd") and int(d.get("code", 0)) != 0:
            d["cmd"] = redact(d["cmd"])
            return d
    except Exception:
        pass
    return None


def popen_detached(cmd):
    try:
        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except Exception:
        return False


class Assistant(QtWidgets.QWidget):
    sig_delta = QtCore.pyqtSignal(str)
    sig_done = QtCore.pyqtSignal(dict)
    sig_error = QtCore.pyqtSignal(dict)
    sig_status = QtCore.pyqtSignal(dict)

    def __init__(self, ask=None, fix_last=False):
        super().__init__(None, QtCore.Qt.FramelessWindowHint | QtCore.Qt.Tool | QtCore.Qt.WindowStaysOnTopHint)
        self.setWindowTitle("如承助手")
        self.setWindowIcon(QtGui.QIcon(ICON))
        self.msgs = []          # list of [role, text]
        self.busy = False
        self._drag = None
        self._build_ui()
        self._refresh_fail_chip()
        scr = QtWidgets.QApplication.primaryScreen().availableGeometry()
        self.resize(430, 580)
        self.move(scr.left() + 16, scr.bottom() - 580 + 6)
        self.sig_delta.connect(self._on_delta)
        self.sig_done.connect(self._on_done)
        self.sig_error.connect(self._on_error)
        self.sig_status.connect(self._apply_status)
        self.add_system("如承就在任务栏：直接在这里输入，或用搜索框问我。也可以说「锁屏」「截图」「打开浏览器」。")
        threading.Thread(target=self._boot, daemon=True).start()
        if fix_last:
            d = read_last_fail(max_age=86400)
            if d:
                QtCore.QTimer.singleShot(600, lambda: self.send(self.fix_prompt(d)))
        if ask:
            QtCore.QTimer.singleShot(700, lambda: self.send(ask))

    # ---------- UI ----------
    def _build_ui(self):
        self.setStyleSheet("""
            QWidget { font-family: "Noto Sans CJK SC", "Noto Sans", sans-serif; font-size: 13px; color: %s; }
            QFrame#card { background: #ffffff; border: 1px solid #cfd5e2; }
            QFrame#hdr { background: #ffffff; border-bottom: 1px solid %s; }
            QLabel#title { font-size: 15px; font-weight: 700; }
            QLabel#sub { font-size: 11px; color: %s; }
            QLabel#status { font-size: 11px; color: %s; }
            QToolButton#close { border: none; font-size: 14px; color: #6b7280; padding: 2px 8px; }
            QToolButton#close:hover { background: #fee2e2; color: #b91c1c; }
            QTextBrowser { background: #ffffff; border: none; }
            QLineEdit#in { border: 1px solid #cfd5e2; border-radius: 4px; padding: 6px 8px; background: #ffffff; }
            QLineEdit#in:focus { border: 1px solid %s; }
            QPushButton#send { background: %s; color: #ffffff; border: none; border-radius: 4px; padding: 7px 16px; font-weight: 600; }
            QPushButton#send:disabled { background: #a9bdf5; }
            QPushButton.quick { background: #f3f5f9; color: #374151; border: 1px solid #e3e6ee; border-radius: 4px; padding: 3px 9px; font-size: 12px; }
            QPushButton.quick:hover { background: #e8f0ff; border-color: #b9ceff; color: #1d4ed8; }
            QPushButton#fixbtn { background: #fff4e5; color: #9a4a00; border: 1px solid #ffd8a8; border-radius: 3px; padding: 2px 8px; font-size: 12px; }
            QPushButton#fixbtn:hover { background: #ffe8cc; }
        """ % (FG, LINE, SUB, SUB, ACCENT, ACCENT))
        outer = QtWidgets.QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        card = QtWidgets.QFrame(self)
        card.setObjectName("card")
        outer.addWidget(card)
        lay = QtWidgets.QVBoxLayout(card)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # 头部
        hdr = QtWidgets.QFrame(card)
        hdr.setObjectName("hdr")
        hdr.setFixedHeight(48)
        hl = QtWidgets.QHBoxLayout(hdr)
        hl.setContentsMargins(12, 6, 6, 6)
        hl.setSpacing(8)
        ic = QtWidgets.QLabel(hdr)
        pm = QtGui.QPixmap(ICON)
        if not pm.isNull():
            ic.setPixmap(pm.scaled(26, 26, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        hl.addWidget(ic)
        tl = QtWidgets.QVBoxLayout()
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(0)
        t = QtWidgets.QLabel("如承", hdr)
        t.setObjectName("title")
        s = QtWidgets.QLabel("AI 助手 · 系统级", hdr)
        s.setObjectName("sub")
        tl.addWidget(t)
        tl.addWidget(s)
        hl.addLayout(tl)
        hl.addStretch(1)
        self.lbl_status = QtWidgets.QLabel("● 检测中…", hdr)
        self.lbl_status.setObjectName("status")
        hl.addWidget(self.lbl_status)
        btn_x = QtWidgets.QToolButton(hdr)
        btn_x.setObjectName("close")
        btn_x.setText("✕")
        btn_x.setCursor(QtCore.Qt.PointingHandCursor)
        btn_x.clicked.connect(self.close)
        hl.addWidget(btn_x)
        lay.addWidget(hdr)

        # 失败命令条
        self.failbar = QtWidgets.QFrame(card)
        self.failbar.setStyleSheet("background:#fffaf0; border-bottom:1px solid #f5e0bc;")
        fl = QtWidgets.QHBoxLayout(self.failbar)
        fl.setContentsMargins(10, 5, 8, 5)
        fl.setSpacing(6)
        self.lbl_fail = QtWidgets.QLabel("", self.failbar)
        self.lbl_fail.setStyleSheet("font-size:12px; color:#7a4b00;")
        self.lbl_fail.setTextInteractionFlags(QtCore.Qt.NoTextInteraction)
        fl.addWidget(self.lbl_fail, 1)
        self.btn_fix = QtWidgets.QPushButton("让如承修", self.failbar)
        self.btn_fix.setObjectName("fixbtn")
        self.btn_fix.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_fix.clicked.connect(self._on_fix_clicked)
        fl.addWidget(self.btn_fix)
        self.failbar.hide()
        lay.addWidget(self.failbar)

        # 对话区
        self.view = QtWidgets.QTextBrowser(card)
        self.view.setOpenLinks(False)
        self.view.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.view.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.view.document().setDocumentMargin(12)
        lay.addWidget(self.view, 1)

        # 快捷动作
        qrow = QtWidgets.QWidget(card)
        ql = QtWidgets.QHBoxLayout(qrow)
        ql.setContentsMargins(10, 4, 10, 4)
        ql.setSpacing(6)
        for name in ("锁屏", "截图", "终端", "文件", "浏览器", "设置"):
            b = QtWidgets.QPushButton(name, qrow)
            b.setProperty("class", "quick")
            b.setCursor(QtCore.Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, n=name: self.send(n))
            ql.addWidget(b)
        ql.addStretch(1)
        lay.addWidget(qrow)

        # 输入行
        irow = QtWidgets.QWidget(card)
        il = QtWidgets.QHBoxLayout(irow)
        il.setContentsMargins(10, 4, 10, 10)
        il.setSpacing(6)
        self.edit = QtWidgets.QLineEdit(irow)
        self.edit.setObjectName("in")
        self.edit.setPlaceholderText("问问如承…（Enter 发送，Esc 关闭）")
        self.edit.returnPressed.connect(self._on_submit)
        il.addWidget(self.edit, 1)
        self.btn_send = QtWidgets.QPushButton("发送", irow)
        self.btn_send.setObjectName("send")
        self.btn_send.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn_send.clicked.connect(self._on_submit)
        il.addWidget(self.btn_send)
        lay.addWidget(irow)
        self.edit.setFocus()

    # ---------- 状态 ----------
    def _boot(self):
        h = ensure_server()
        self.sig_status.emit(h or {})

    def _apply_status(self, h):
        if not h or not h.get("ok"):
            self.lbl_status.setText("● 服务未启动")
            self.lbl_status.setStyleSheet("font-size:11px; color:#b91c1c;")
            return
        model = h.get("model") or "?"
        prov = h.get("provider") or "?"
        if h.get("has_api_key"):
            self.lbl_status.setText("● 就绪 · %s" % model)
            self.lbl_status.setStyleSheet("font-size:11px; color:#15803d;")
        else:
            self.lbl_status.setText("● 未配置 Key · %s" % model)
            self.lbl_status.setStyleSheet("font-size:11px; color:#b45309;")

    def _refresh_fail_chip(self):
        d = read_last_fail()
        if d:
            cmd = d["cmd"]
            if len(cmd) > 34:
                cmd = cmd[:33] + "…"
            self.lbl_fail.setText("上一条命令失败： %s  （退出码 %s）" % (cmd, d["code"]))
            self.failbar.show()
        else:
            self.failbar.hide()

    def _on_fix_clicked(self):
        d = read_last_fail(max_age=86400)
        if d:
            self.send(self.fix_prompt(d))

    @staticmethod
    def fix_prompt(d):
        return ("我在终端里执行命令 `%s` 失败了（退出码 %s）。请先解释原因，再给出修复命令或直接帮我修好。"
                % (d.get("cmd", ""), d.get("code", "?")))

    # ---------- 消息 ----------
    def add_system(self, text):
        self.msgs.append(["sys", text])
        self._render()

    def add_assistant(self, text):
        self.msgs.append(["assistant", text])
        self._render()

    def _render(self):
        out = ["<body style='color:%s'>" % FG]
        for role, text in self.msgs:
            esc = html.escape(text).replace("\n", "<br>")
            if role == "user":
                out.append(
                    "<table align='right' cellpadding='6' cellspacing='0' bgcolor='#e8f0ff'>"
                    "<tr><td style='font-size:13px; color:#14213d'>%s</td></tr></table>"
                    "<br clear='all'>" % esc)
            elif role == "assistant":
                out.append("<table cellpadding='0' cellspacing='0'><tr><td style='font-size:13px; color:#1f2430'>%s</td></tr></table>"
                           "<br clear='all'>" % esc)
            else:
                out.append("<p style='font-size:12px; color:#6b7280; margin:4px 2px'>%s</p>" % esc)
        out.append("</body>")
        sb = self.view.verticalScrollBar()
        pos = sb.value()
        self.view.setHtml("".join(out))
        sb.setValue(sb.maximum() if sb.maximum() - pos < 80 else pos)
        sb.setValue(sb.maximum())

    def _on_submit(self):
        txt = self.edit.text().strip()
        self.edit.clear()
        if txt:
            self.send(txt)

    def send(self, text):
        text = text.strip()
        if not text:
            return
        # 本地系统级快捷动作（不需要 LLM）
        local = self._try_local(text)
        if local is not None:
            self.msgs.append(["user", text])
            self.add_assistant(local)
            return
        if self.busy:
            self.add_system("（上一条还在回复中…）")
            return
        self.msgs.append(["user", text])
        self.msgs.append(["assistant", ""])
        self.busy = True
        self.btn_send.setEnabled(False)
        self._render()
        threading.Thread(target=sse_chat, args=(text, self.sig_delta.emit, self.sig_done.emit,
                                                 self.sig_error.emit), daemon=True).start()

    def _try_local(self, t):
        tl = t.strip().rstrip("。.!！")
        if tl in ("锁屏", "锁定", "锁定屏幕"):
            popen_detached(["loginctl", "lock-session"])
            return "已锁屏。"
        if tl in ("关机", "关机吧"):
            popen_detached(["systemctl", "poweroff"])
            return "正在关机…"
        if tl in ("重启", "重启吧"):
            popen_detached(["systemctl", "reboot"])
            return "正在重启…"
        if tl in ("睡眠", "休眠"):
            popen_detached(["systemctl", "suspend"])
            return "正在进入睡眠…"
        if tl in ("截图", "截屏", "屏幕截图"):
            d = os.path.expanduser("~/Pictures")
            os.makedirs(d, exist_ok=True)
            p = os.path.join(d, "rucheng-shot-%s.png" % time.strftime("%Y%m%d-%H%M%S"))
            popen_detached(["spectacle", "-b", "-n", "-o", p])
            return "已截图：%s" % p
        if tl in ("清空", "clear", "清屏"):
            self.msgs = []
            self._render()
            return "已清空对话。"
        if tl in ("持久化用量", "持久化", "空间", "磁盘用量", "磁盘空间", "存储", "还剩多少空间"):
            return persist_usage()
        target = tl[2:].strip() if tl.startswith("打开") else tl
        apps = {
            "终端": ["konsole"], "命令行": ["konsole"], "konsole": ["konsole"],
            "文件": ["dolphin", os.path.expanduser("~")], "文件管理器": ["dolphin", os.path.expanduser("~")],
            "主文件夹": ["dolphin", os.path.expanduser("~")],
            "浏览器": ["microsoft-edge-stable"], "edge": ["microsoft-edge-stable"],
            "设置": ["systemsettings"], "系统设置": ["systemsettings"],
            "截图工具": ["spectacle", "-b", "-n"],
            "记事本": ["kate"],
        }
        if target in apps:
            ok = popen_detached(apps[target])
            return ("已打开 %s。" % target) if ok else ("没能启动 %s。" % target)
        return None

    def _on_delta(self, txt):
        if self.msgs and self.msgs[-1][0] == "assistant":
            self.msgs[-1][1] += txt
            self._render()

    def _on_done(self, payload):
        self.busy = False
        self.btn_send.setEnabled(True)
        if self.msgs and self.msgs[-1][0] == "assistant" and not self.msgs[-1][1].strip():
            final = payload.get("text", "").strip()
            self.msgs[-1][1] = final or "（无回复）"
        self._render()

    def _on_error(self, payload):
        self.busy = False
        self.btn_send.setEnabled(True)
        msg = payload.get("hint") or payload.get("error") or "未知错误"
        if self.msgs and self.msgs[-1][0] == "assistant" and not self.msgs[-1][1].strip():
            self.msgs[-1][1] = "⚠ " + str(msg)
        else:
            self.add_system("⚠ " + str(msg))
        self._render()

    # ---------- 窗口拖动 / 键盘 ----------
    def mousePressEvent(self, e):
        if e.button() == QtCore.Qt.LeftButton and e.pos().y() < 48:
            self._drag = e.globalPos() - self.frameGeometry().topLeft()
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self._drag is not None and e.buttons() & QtCore.Qt.LeftButton:
            self.move(e.globalPos() - self._drag)
        super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self._drag = None
        super().mouseReleaseEvent(e)

    def keyPressEvent(self, e):
        if e.key() == QtCore.Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(e)


def main():
    load_env()
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("Rucheng Assistant")
    app.setDesktopFileName("rucheng-assistant")
    ask = None
    fix_last = False
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--ask" and i + 1 < len(args):
            ask = args[i + 1]
            i += 1
        elif a.startswith("--ask="):
            ask = a.split("=", 1)[1]
        elif a == "--fix-last":
            fix_last = True
        i += 1
    w = Assistant(ask=ask, fix_last=fix_last)
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
