#!/usr/bin/env bash
# 从 base64 文本版还原二进制图标，并生成 Tauri 需要的各尺寸图标。
# 仓库里不存二进制图标（src-tauri/icons/*.png / *.icns / *.ico 都在 .gitignore 里），
# 本地克隆后和 CI 里都要先跑这一步。
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f src-tauri/icons/icon.png.b64 ]; then
  echo "missing src-tauri/icons/icon.png.b64" >&2
  exit 1
fi

if base64 --help 2>&1 | grep -q '\-d'; then
  base64 -d src-tauri/icons/icon.png.b64 > src-tauri/icons/icon.png
else
  # macOS: base64 -D
  base64 -D src-tauri/icons/icon.png.b64 > src-tauri/icons/icon.png
fi

# 生成 icon.icns / icon.ico / 各尺寸 png，供 tauri.conf.json 使用
npx @tauri-apps/cli icon src-tauri/icons/icon.png
echo "icons restored"
