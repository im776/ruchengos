#!/bin/sh
# 如承 OS：登录后检查持久化盘余量，快写满时提醒一次。
# casper 把持久化盘（卷标 casper-rw / writable）挂在 /cow；没有 /cow 就是纯内存模式 ——
# 那种情况用户多半本来就选了「Session only」，不打扰。
[ -d /cow ] || exit 0

# df -P -k 输出：文件系统 1024块 已用 可用 容量% 挂载点
set -- $(df -P -k /cow 2>/dev/null | awk 'NR==2 {print $2, $3, $4, $5}')
total_kb="${1:-}"
avail_kb="${3:-}"
pct="${4:-}"
p="${pct%\%}"

# 解析失败就安静退出（不要把登录搞出错误弹窗）
case "${total_kb}${p}" in ''|*[!0-9]*) exit 0 ;; esac
[ "$total_kb" -gt 0 ] && [ "$p" -ge 90 ] || exit 0

avail_h=$(awk -v k="$avail_kb" 'BEGIN { printf "%.1f", k / 1048576 }')
msg="持久化盘已用 ${p}%，只剩 ${avail_h} GB。改动还能存住，但快写满了 —— 清理大文件，或在如承助手里问「持久化用量」。"

if command -v notify-send >/dev/null 2>&1; then
  notify-send -u critical -a "如承 OS" -i drive-harddisk "持久化空间不足" "$msg"
elif command -v kdialog >/dev/null 2>&1; then
  kdialog --title "如承 OS" --passivepopup "$msg" 20
else
  printf '%s\n' "$msg"
fi
exit 0
