# tauri-hello-world

Astro 前端 + Tauri 2 后端的跨端桌面应用，最简单的主界面：显示 Hello World。

> 这个仓库原来是一个 Next.js + BlockSuite 编辑器实验（inspire-quill），2026-12-02 已清空重建为 Tauri 项目。旧代码没有删除历史，仍可通过旧提交 `81fb679225093ec7128593e59efd9abb513a205e` 找回。

## 下载

直接用已发布的版本，不用自己编译：

1. 打开 [Releases](https://github.com/streamsteel/inspire-quill/releases)
2. 下载最新版的 macOS Apple Silicon `.dmg`（`tauri-hello-world_0.1.0_aarch64.dmg` 这类名字）
3. 打开 `.dmg`，把应用拖进 Applications

注意：目前没有 Apple 开发者证书签名，第一次打开会被 Gatekeeper 拦住。右键点击应用 → 打开 → 再点一次打开，即可运行。签名和公证以后再加。

## 界面

- 主界面：`Hello World`，Astro 5 渲染
- 点「和 Rust 后端打个招呼」，会调 Rust 的 `greet` 命令，返回 `Hello, World! You've been greeted from Rust.`
- 窗口 800×600，标题 Hello World

## 本地开发

环境：

- Node 24 / npm 10
- Rust stable（rustup）
- Linux 还要装 Tauri 系统依赖：`libwebkit2gtk-4.1-dev libgtk-3-dev libappindicator3-dev librsvg2-dev patchelf libsoup-3.0-dev`；macOS 不需要，WebKit 是系统自带的

```bash
git clone https://github.com/streamsteel/inspire-quill.git
cd inspire-quill
./scripts/restore-icons.sh   # 从 icon.png.b64 还原二进制图标，CI 里也是这一步
npm install
npm run tauri dev
```

只看前端，不进 Tauri：

```bash
npm run dev   # http://localhost:1420
```

## 打包

```bash
npm run tauri build
```

产物在 `src-tauri/target/release/bundle/`。Linux 出 `.deb` / `.rpm` / `.AppImage`，macOS 出 `.app` / `.dmg`，Windows 出 `.msi` / NSIS 安装包。

Mac Apple Silicon（M 系列）单独打：

```bash
npm run tauri build -- --target aarch64-apple-darwin --bundles dmg
```

产物在 `src-tauri/target/aarch64-apple-darwin/release/bundle/dmg/`。

## 发布流程（Release + Changelog）

发版不用手动打 tag、写 Release、贴 Changelog，全走 Action：

1. 打开仓库的 Actions → **Release** → Run workflow
2. 填版本号，例如 `v0.1.0`（必须以 `v` 开头，`v<主>.<次>.<修>`）
3. 等跑完，Release 就自动建好了，里面有：
   - macOS Apple Silicon `.dmg`
   - Changelog：从上一个 tag 到这次的提交自动生成，按 `feat:` / `fix:` / `docs:` / `chore:` 等分组，没有规范前缀的提交会进「其他改动」
   - `CHANGELOG.md` 也会在发版时自动更新并提交回仓库

工作流文件在 `.github/workflows/release.yml`。每次发版的 Changelog 规则：

- 有上一个 tag：取 `上一个 tag..这次` 的提交
- 第一次发版：取全部提交
- 只认提交信息，不认 PR 描述，所以写提交信息时尽量用 `feat: ...` / `fix: ...` 的格式

想只验证打包、不发版，用 Actions → **Build macOS (Apple Silicon)**，跑完在 Artifacts 里下载 `.dmg`。

## 项目结构

```
src/pages/index.astro        # 前端主界面，Hello World
src-tauri/src/lib.rs         # Rust 后端，greet 命令
src-tauri/src/main.rs        # 入口
src-tauri/tauri.conf.json    # 应用名、窗口、打包配置
src-tauri/icons/icon.png.b64 # 图标的 base64 文本版，二进制图标不进仓库，CI 和本地都用它还原
scripts/restore-icons.sh     # 还原图标
.github/workflows/release.yml     # 发版：打 tag、更新 CHANGELOG、编译 dmg、建 Release
.github/workflows/build-macos.yml # 只打包，不发版
CHANGELOG.md                 # 版本历史
```

## 技术栈

- 前端：Astro 5，开发端口固定 1420（见 `astro.config.mjs`，要和 `tauri.conf.json` 的 `devUrl` 一致）
- 后端：Tauri 2.13，Rust
- 打包：GitHub Actions，`macos-latest` 跑 `aarch64-apple-darwin`
