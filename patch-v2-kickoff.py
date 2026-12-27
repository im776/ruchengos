#!/usr/bin/env python3
"""v2 收尾：恢复被误写的 breeze 图标；Kickoff 开始按钮改用 icon=rucheng"""
import re

# 1) captured appletsrc：给 kickoff 配 icon=rucheng
p = "/home/wangcheng/ruchengos/captured/plasma-org.kde.plasma.desktop-appletsrc"
s = open(p).read()
if "icon=rucheng" not in s:
    s = s.replace("[Containments][2][Applets][3][Configuration][General]\nfavoritesPortedToKAstats=true\n",
                  "[Containments][2][Applets][3][Configuration][General]\nfavoritesPortedToKAstats=true\nicon=rucheng\n")
    open(p, "w").write(s)
    print("kickoff icon set in captured appletsrc")

# 2) make-assets.py：去掉污染 breeze 的覆盖块，改为给 kickoff 写 icon 配置（同时保留布局脚本处理）
p = "/home/wangcheng/ruchengos/make-assets.py"
s = open(p).read()
start = s.find("# ---------- 8d. 覆盖 Breeze 的开始按钮图标")
end = s.find("# ---------- 9. 用户默认配置 ----------")
if start != -1 and end != -1 and start < end:
    s = s[:start] + s[end:]
    open(p, "w").write(s)
    print("removed 8d override block from make-assets.py")

# 3) branding.sh 的布局脚本：kickoff 写 icon=rucheng
p = "/home/wangcheng/ruchengos/branding.sh"
s = open(p).read()
if 'kickoff.writeConfig("icon", "rucheng")' not in s:
    s = s.replace('''var kickoff = panel.addWidget("org.kde.plasma.kickoff")
kickoff.currentConfigGroup = ["Shortcuts"]
kickoff.writeConfig("global", "Alt+F1")''',
'''var kickoff = panel.addWidget("org.kde.plasma.kickoff")
kickoff.currentConfigGroup = ["General"]
kickoff.writeConfig("icon", "rucheng")
kickoff.currentConfigGroup = ["Shortcuts"]
kickoff.writeConfig("global", "Alt+F1")''')
    open(p, "w").write(s)
    print("layout.js kickoff icon updated")
