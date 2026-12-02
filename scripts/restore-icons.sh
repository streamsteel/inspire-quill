#!/usr/bin/env bash
# 从 base64 文本版还原二进制图标，并生成 Tauri 需要的各尺寸图标。
# 仓库里不存二进制图标（src-tauri/icons/*.png / *.icns / *.ico 都在 .gitignore 里），
# 本地克隆后和 CI 里都要先跑这一步。
# 注意：不要用 base64 -d / -D，Linux 和 macOS 的 base64 参数不一样，
# 上一版就是在这里挂的。直接用 python3 解码，两个系统都一样。
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f src-tauri/icons/icon.png.b64 ]; then
  echo "missing src-tauri/icons/icon.png.b64" >&2
  exit 1
fi

echo "decoding icon.png from base64..."
python3 -c "import base64; open('src-tauri/icons/icon.png','wb').write(base64.b64decode(open('src-tauri/icons/icon.png.b64').read()))"
ls -l src-tauri/icons/icon.png

# 生成 icon.icns / icon.ico / 各尺寸 png，供 tauri.conf.json 使用
# 优先用本地装好的 tauri CLI，不走 npx 联网下载
echo "generating icons with tauri cli..."
if [ -x node_modules/.bin/tauri ]; then
  ./node_modules/.bin/tauri icon src-tauri/icons/icon.png
else
  npx --no-install @tauri-apps/cli icon src-tauri/icons/icon.png
fi
ls -l src-tauri/icons/icon.icns src-tauri/icons/icon.png
echo "icons restored"
