#!/usr/bin/env bash
# 在 Ventoy U 盘上给如承 OS 配持久化（Ventoy persistence 插件）
# 用法: setup-ventoy-persist.sh [挂载点=/media/wangcheng/Ventoy] [大小GB=8]
# 会在 U 盘第一分区创建 persistence/ruchengos.dat（ext4，卷标 casper-rw），
# 并在 /ventoy/ventoy.json 里登记 image→backend 映射（其余已有配置保留）。
set -euo pipefail
MNT="${1:-/media/wangcheng/Ventoy}"
SIZE_GB="${2:-8}"
ISO_NAME="rucheng-os-1.0-amd64.iso"

[ -d "$MNT" ] || { echo "找不到挂载点: $MNT（请先插上并挂载 Ventoy U 盘）" >&2; exit 1; }
mkdir -p "$MNT/persistence" "$MNT/ventoy"
DAT="$MNT/persistence/ruchengos.dat"
if [ -f "$DAT" ]; then
  echo "已存在 $DAT，跳过创建（要重建请先手动删除）"
else
  echo "创建 $DAT（${SIZE_GB}G sparse ext4，卷标 casper-rw）..."
  truncate -s "${SIZE_GB}G" "$DAT"
  sudo /usr/sbin/mke2fs -F -q -L casper-rw -t ext4 "$DAT"
fi

python3 - "$MNT" "$ISO_NAME" <<'PY'
import json, os, sys
mnt, iso = sys.argv[1], sys.argv[2]
p = os.path.join(mnt, "ventoy", "ventoy.json")
cfg = {}
if os.path.exists(p):
    try:
        cfg = json.load(open(p, encoding="utf-8"))
    except Exception:
        os.rename(p, p + ".bak")
        cfg = {}
items = cfg.setdefault("persistence", [])
entry = {"image": "/" + iso, "backend": "/persistence/ruchengos.dat"}
if not any(i.get("image") == entry["image"] for i in items):
    items.append(entry)
else:
    for i in items:
        if i.get("image") == entry["image"]:
            i["backend"] = entry["backend"]
json.dump(cfg, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=4)
print("已写入", p)
PY
sync
echo "完成：拔盘前请执行一次 sync（已自动执行）。"
echo "提示：Ventoy 启动菜单里选 Rucheng OS 后会出现 Persistence 启动项。"
