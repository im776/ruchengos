#!/usr/bin/env bash
# 发布 GitHub Release，并把本地两个 ISO + sha256 传上去当附件。
# 不依赖 gh CLI，只走 GitHub API（curl），所以只要有个带 repo 权限的 token 就能跑。
#
# 用法:
#   read -rs TOK && echo
#   TOK="$TOK" bash publish-release.sh                 # 默认 tag v1.0
#   TOK="$TOK" bash publish-release.sh v1.0 "如承 OS 1.0"
#
# 注意：ISO 单个约 1.8GB（GitHub 附件上限 2GB/文件），上传时间取决于你的上行带宽；
#       重复执行是安全的 —— 已存在的同名附件会先删掉再传。
set -euo pipefail

BASE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
REPO="${REPO:-im776/ruchengos}"
TAG="${1:-v1.0}"
TITLE="${2:-如承 OS 1.0}"
API=https://api.github.com
UPLOAD=https://uploads.github.com

: "${TOK:?需要 TOK 环境变量（Personal Access Token，classic 带 repo 权限）}"

ASSETS=(
  rucheng-os-1.0-amd64.iso
  rucheng-os-1.0-installer-amd64.iso
  rucheng-os-1.0-amd64.iso.sha256
  rucheng-os-1.0-installer-amd64.iso.sha256
)

# ---------- 前置检查 ----------
missing=0
for f in "${ASSETS[@]}"; do
  [ -f "$BASE/$f" ] || { echo "[!] 缺文件: $f"; missing=1; }
done
[ "$missing" = 0 ] || { echo "先在 $BASE 里把 ISO 构建出来：sudo bash build-iso.sh"; exit 1; }

AUTH=(-H "Authorization: Bearer $TOK" -H "Accept: application/vnd.github+json")

# ---------- 1) 建 release（已存在就复用） ----------
BODY='如承 OS 1.0 — 基于 Ubuntu 24.04 + KDE Plasma 的可启动 Linux，内置如承 AI 助手。

## 下载

| 文件 | 说明 |
| --- | --- |
| `rucheng-os-1.0-amd64.iso` | Live 桌面，开机直接进桌面；start menu 里也有「安装如承 OS」。1.8 GB |
| `rucheng-os-1.0-installer-amd64.iso` | 安装器 ISO，开机直接进文本安装器（英文 UI）。1.8 GB |
| `rucheng-os-1.0-amd64.iso.sha256` | 校验值 |
| `rucheng-os-1.0-installer-amd64.iso.sha256` | 校验值 |

校验：`sha256sum -c rucheng-os-1.0-amd64.iso.sha256`

## 注意

- 默认账号 `rucheng`，密码 `rucheng`（sudo 免密）。**不要在存有真实数据、或不可信的物理环境里直接跑。**
- 未做 Secure Boot 签名，真机需先在固件里关掉 Secure Boot。
- 国内直连慢可以用 gh-proxy：`https://gh-proxy.com/https://github.com/im776/ruchengos/releases/download/'"$TAG"'/<文件名>`

安装器尚未在真机验证；Live 体验是一等公民，持久化盘写满即停（8 GB）。'

json_body=$(python3 - "$TAG" "$TITLE" "$BODY" <<'PY'
import json, sys
tag, title, body = sys.argv[1], sys.argv[2], sys.argv[3]
print(json.dumps({"tag_name": tag, "name": title, "body": body, "draft": False, "prerelease": False}))
PY
)

echo "== 建 release：$TAG（$TITLE）"
resp=$(curl -sS -X POST "${AUTH[@]}" -H "Content-Type: application/json" \
  -d "$json_body" "$API/repos/$REPO/releases" || true)
ID=$(printf '%s' "$resp" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id',''))" 2>/dev/null || true)
if [ -z "$ID" ]; then
  echo "   POST 没拿到 id（可能已存在），按 tag 取回来…"
  resp=$(curl -sS "${AUTH[@]}" "$API/repos/$REPO/releases/tags/$TAG")
  ID=$(printf '%s' "$resp" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id',''))" 2>/dev/null || true)
fi
[ -n "$ID" ] || { echo "[x] 建不了 release，API 返回："; printf '%s\n' "$resp" | head -20; exit 1; }
echo "   release id = $ID"

# ---------- 2) 传附件 ----------
# 已存在的同名附件先删掉（GitHub 不允许重名）
existing=$(curl -sS "${AUTH[@]}" "$API/repos/$REPO/releases/$ID/assets")
for f in "${ASSETS[@]}"; do
  aid=$(printf '%s' "$existing" | python3 - "$f" <<'PY'
import json, sys
want = sys.argv[1]
try:
    for a in json.load(sys.stdin):
        if a.get("name") == want:
            print(a.get("id"))
except Exception:
    pass
PY
)
  if [ -n "$aid" ]; then
    echo "   - 删掉旧附件 $f (id=$aid)"
    curl -sS -X DELETE "${AUTH[@]}" "$API/repos/$REPO/releases/assets/$aid" >/dev/null
  fi
done

for f in "${ASSETS[@]}"; do
  size=$(du -h "$BASE/$f" | cut -f1)
  echo "== 上传 $f（$size）…"
  code=$(curl -sS -o /tmp/rucheng-up.json -w '%{http_code}' -X POST "${AUTH[@]}" \
      -H "Content-Type: application/octet-stream" \
      --data-binary "@$BASE/$f" \
      "$UPLOAD/repos/$REPO/releases/$ID/assets?name=$f" || echo 000)
  if [ "$code" = 201 ]; then
    echo "   ✓ 完成（HTTP 201）"
  else
    echo "   ✗ 失败（HTTP $code）："
    head -c 400 /tmp/rucheng-up.json; echo
  fi
done

echo
echo "== 发布页：https://github.com/$REPO/releases/tag/$TAG"
