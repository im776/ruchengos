#!/usr/bin/env python3
"""v2：开始按钮改用白色 R 镂空图标 rucheng-start"""
p = "/home/wangcheng/ruchengos/make-assets.py"
s = open(p).read()
block = '''# 开始按钮（白色镂空 R）装进 hicolor，供 kickoff 的 icon=rucheng-start 解析
for _sz in (16, 22, 24, 32, 48, 64, 128, 256):
    put(f"usr/share/icons/hicolor/{_sz}x{_sz}/apps/rucheng-start.png",
        open(os.path.join(BRAND, f"icons/start-{_sz}.png"), "rb").read())
put("usr/share/icons/hicolor/scalable/apps/rucheng-start.svg",
    open(os.path.join(BRAND, "rucheng-start.svg"), "rb").read())

'''
marker = "# ---------- 6. 壁纸包 ----------"
if "rucheng-start" not in s:
    s = s.replace(marker, block + marker, 1)
    open(p, "w").write(s)
    print("make-assets: start icon added")

p = "/home/wangcheng/ruchengos/captured/plasma-org.kde.plasma.desktop-appletsrc"
s = open(p).read()
if "icon=rucheng\n" in s:
    s = s.replace("icon=rucheng\n", "icon=rucheng-start\n")
    open(p, "w").write(s)
    print("captured: kickoff icon -> rucheng-start")

p = "/home/wangcheng/ruchengos/branding.sh"
s = open(p).read()
if 'kickoff.writeConfig("icon", "rucheng")' in s:
    s = s.replace('kickoff.writeConfig("icon", "rucheng")', 'kickoff.writeConfig("icon", "rucheng-start")')
    open(p, "w").write(s)
    print("layout.js: kickoff icon -> rucheng-start")
