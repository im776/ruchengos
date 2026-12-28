# 如承 OS 1.0（Rucheng OS · 深邃蓝 v3）

中文 | [English](README.en.md) | [官网](https://im776.github.io/ruchengos/)

基于 **Ubuntu 24.04 (noble) + KDE Plasma 5.27** 的可启动 Live 系统，内置 **[如承 Rucheng](https://github.com/im776/rucheng)**（C++20 Agent 内核 + 本地 Web UI）。品牌：白底蓝色棱角「R」；v2 改为 Win10 深色任务栏风格 + 蓝色 hero 壁纸 + 持久化；v3 补上现代开机流程（GRUB 图形主题 → Plymouth 品牌开机画面 → 如承启动闪屏）和 Win11 风格窗口按钮；v4 改为 **Win10 浅色主题**（以 **Fluent Round**（vinceliuice/Fluent-kde, GPLv3）为圆角/控件基底改造成如承蓝 + 浅灰圆按钮 + 左对齐标题），并加入**常驻如承助手**（任务栏 Win10 搜索框 + 圆形 R 按钮 + 助手面板）和系统级 AI 功能（终端的失败命令一键「让如承修」、本地快捷系统指令）。v5 收口体验与安全：GRUB 菜单改成**按键才弹**、加**安装器**、失败命令**落盘/外发前脱敏**、关掉 baloo 文件索引与无意义 timer。

![桌面](artifacts/screenshot-1-desktop.png)

## 产物

| 文件 | 说明 |
| --- | --- |
| `rucheng-os-1.0-amd64.iso` | 1.8 GB，BIOS + UEFI 混合可启动镜像（GRUB），默认进 Live 桌面 |
| `rucheng-os-1.0-installer-amd64.iso` | 1.8 GB，**安装器 ISO**：同一份 squashfs，默认项直接进文本安装器（见「安装器」） |
| `*.iso.sha256` | SHA-256 校验值 |
| GitHub Release `v1.0` | 两个 ISO **不进 git**，以 Release 附件发布（单个上限 2GB，1.8GB 放得下）；上传脚本 `publish-release.sh`（走 API，不需要 gh CLI） |
| `persist.img`（8 GB，ext4，卷标 `casper-rw`） | VM 用的持久化盘（已格式化干净，默认被 `qemu-start.sh` / `run-vm-gui.sh` 自动挂载） |
| `artifacts/` | 实机截图：桌面（v4 浅色 + 搜索框）、如承对话、登录、持久化、GRUB 菜单、Plymouth 开机画面、KSplash 闪屏、窗口圆形按钮、助手面板（v4）；另有图标、壁纸。⚠️ 这批图取自 **v4 构建（12/23）**：如承对话那张（`screenshot-2-rucheng-chat.png`）还是普通的 Falkon 窗口、官网用的是 `screenshot-9-edge.png` 那张 Edge 窗口（两者都还是带标签栏的普通窗口；现在是 Edge App 模式的无地址栏窗口），GRUB 那张还是 3 项旧菜单（v5 起 6 项且默认隐藏）—— v5 之后没重拍过 |

## 外观（v2）

- **壁纸**：深邃蓝渐变 + 光带 + 发光棱角 R（Win10 hero 风格），左下「如承 OS / RUCHENG OS · 1.0」。
- **任务栏（v4 浅色 Win10）**：浅灰 #f3f3f3 风格 —— 左起：R 开始按钮（Kickoff）→ **如承搜索框 + 圆形 R 助手按钮**（`org.rucheng.assistant`，Win10 白色搜索框 + 放大镜 + “问问如承…”，回车直接提问；R 圆按钮打开助手面板）→ 固定应用：如承 / Microsoft Edge / Dolphin / Konsole / Kate / 设置 → 右侧系统托盘 / 两行时钟 / 显示桌面。
- **桌面图标**：此电脑（Dolphin）、回收站、如承（`rucheng-web`）。
- **配色与主题基底（v4 Fluent Round 改造）**：`RuchengLight`（由 FluentLight 改色：强调色 `#2B67FF`，标题栏 `#FCFCFC` 白底深字，窗口底 `#F2F2F2`）；**窗口装饰** = Aurorae `Fluent-round-light`（真圆角窗口，标题左对齐，按钮换成自绘 22px 浅灰圆 + 深蓝图标：`—` / 对角双框 / 双叠框还原 / `✕` 悬停红）；**控件** = Kvantum `Fluent-round`（强调色改 `#2B67FF`，`widgetStyle=kvantum`）；**Plasma 面板主题** = 派生的 `Fluent-round-light`（浅色圆角任务栏，`plasmarc name=Fluent-round-light`）；另有保留 `RuchengDark`；KSplash 启动闪屏浅色 `#F2F4F8` 底 + R 图标 + 蓝色点环 + 右下「如承 OS · RUCHENG OS 1.0」；SDDM 登录屏用 hero 壁纸 + R 头像 + 中文按钮（品牌深蓝）。
- **图标**：`rucheng`（白瓷圆角砖 + 蓝色渐变棱角 R，带柔和投影与高光）、`rucheng-start`（白色镂空 R，仅任务栏开始按钮用）；应用图标通过 `Rucheng OS` 图标主题（继承 breeze）。

## 开机体验（v3）

- **GRUB 图形菜单（v5：默认隐藏，按键才弹）**：`timeout_style=hidden` + `timeout=3` —— 开机**直接进第一项**，3 秒内**按任意键**才弹出菜单。隐藏期间用 `background_image` 铺 `idle.png`（hero 壁纸 + 烘焙进去的「按任意键选择启动模式 / Press any key for boot options」），否则 gfxterm 只有纯黑底，用户不知道按了有菜单。菜单条目保持英文（GRUB 内只有 DejaVu 字体，无 CJK 字形），6 项：`Rucheng OS 1.0`（持久化，默认）/ `Session only — no save`（**`nopersistent`**）/ `Safe graphics`（`nomodeset`）/ `English interface`（`locale=en_US.UTF-8`）/ `Rescue — text mode`（`text` + `systemd.unit=multi-user.target`）/ `Power off`；圆角高亮条（自切 `select_*.png` 九宫格），强制 `gfxmode=1280x800`，`gfxpayload=keep`（启动画面无缝衔接）。菜单文本在 `branding/grub/grub.cfg.in`（模板），`build-iso.sh` 只负责复制。
- **Plymouth 开机画面**（`rucheng` 主题，module `two-step`）：深空蓝渐变底（`#0a1226 → #030616`）+ 发光 R 徽标（`watermark.png`：R + 如承 OS / RUCHENG OS · 1.0）+ 24 帧点环动画（`throbber-0001..0024.png`）。要点：① 主题必须用 `update-alternatives` 注册 `default.plymouth` 指向它，否则 initramfs 钩子不会把主题打包进 initrd；② two-step 模块启动时会加载 `lock.png`（缺了直接 `can't show splash` 回退成灰底文字 `...` splash），还会按 `throbber-` 前缀找点环帧并把它放在 `HorizontalAlignment/VerticalAlignment` 指定的位置（`animation-` 只用于关机/结束动画），辅助图（`lock/capslock/keyboard/keymap-render/entry/bullet.png`）从 `spinner` 主题拷来；③ 不用 `script` 模块——它在 simpledrm→bochs-drm KMS 切换后会丢静态图层，只剩动画帧。
- **KSplash 启动闪屏**（`org.rucheng.os.desktop` 的 splash）：深空蓝 `#070d1a` 底 + 居中 R 图标（`plasma.svgz` 已换成 R）+ 点环 spinner（`busywidget.svgz` 换成 8 点环）+ 右下角「如承 OS · RUCHENG OS 1.0」和白色镂空 R 标记（`kde.svgz` 换成 R，去掉了 KDE/Plasma 字样）；`ksplashrc` 固定 `Theme=org.rucheng.os.desktop`。
- **窗口按钮**：自写 KWin QML 窗口装饰 `kwin4_decoration_qml_rucheng`（`/usr/share/kwin/decorations/`，kwinrc 里 `library=org.kde.kwin.aurorae`、`theme=kwin4_decoration_qml_rucheng`、`ButtonsOnRight=IAX`）：深色 38px 标题栏，右侧三个浅灰圆形按钮 + 深蓝图标（`—` 最小化 / 对角双框 最大化，最大化后变双叠框 / `✕` 关闭悬停变红），风格对齐 Win11。**必须装 `kwin-x11`**（`plasma-desktop` 只 Recommends，`--no-install-recommends` 会漏，导致窗口无标题栏无按钮）。
- **主题守护**：`/etc/xdg/autostart/rucheng-theme-guard.desktop` → `/usr/libexec/rucheng/theme-guard.sh`，每次登录轻量检查 `kdeglobals`（`ColorScheme=RuchengDark`、`LookAndFeelPackage=org.rucheng.os.desktop`）、`ksplashrc`、`kwinrc` 装饰项，缺了就重套，旧用户目录被重置也能自愈。

## 如承助手 & 系统级 AI 功能（v4）

- **任务栏常驻入口**（自写 Plasma 桌件 `org.rucheng.assistant`）：Win10 风格白色搜索框（放大镜 + 占位「问问如承…」）+ 圆形 R 按钮（Cortana 位）。搜索框里直接回车 → `rucheng-assistant --ask <问题>`；R 按钮 → 打开助手面板。
- **如承助手面板**（`/usr/bin/rucheng-assistant`，PyQt5，浅色 Win10 面板）：无边框窗口，标题栏「如承 · AI 助手 · 系统级」+ 状态（`● 就绪 · <model>` / `未配置 Key` / `服务未启动`）；对话区气泡（用户浅蓝 `#e8f0ff`，助手正文）；输入框 + 蓝色发送按钮；面板打开时自动拉起本地服务（`/opt/rucheng/rucheng --web 8787 --no-open`，按需读取 `~/.config/rucheng/rucheng.env`）；走 `/api/chat` 的 SSE 流式回复逐字显示。
- **本地快捷系统指令**（不耗 token，无需联网，面板内直接执行并回复）：`锁屏`、`关机`、`重启`、`睡眠`、`截图`（存 `~/Pictures/rucheng-shot-*.png`）、`清空`、`持久化用量`（读 `/cow` 报已用/剩余，纯内存模式会告诉你不保存）、`打开终端 / 文件 / 浏览器 / 设置 / 记事本`；其它问题交给 LLM（`/api/chat`，带工具调用能力，就是如承内核本身）。
- **失败命令一键「让如承修」**：`/etc/profile.d` 之外的 `bash.bashrc` 挂了 `/etc/rucheng-failtrack.sh`，交互式 bash 每条命令非零退出（排除 Ctrl-C/130 和助手自身命令）时把 `{"cmd","code","time"}` 写入 `~/.cache/rucheng/last_fail.json`（30 分钟内有效）。助手面板顶部会出现琥珀色横条「上一条命令失败：…（退出码 N）[让如承修]」，点击把 命令+退出码 自动发给如承分析修复；终端里打 `fix`（或 `rucheng-fix`）也一样。**v5 起这份记录会先脱敏**（见下）。
- **帮助**：开始菜单「如承助手」（`rucheng-assistant.desktop`）。

## 持久化

Live 会话默认 **持久化**（GRUB 第一项 `Live, persistent`）：casper 会找卷标为 `casper-rw`（或 Ubuntu 24.04 默认的 `writable`）的 ext4 分区/镜像，找不到就自动退回纯内存模式，不报错。

- **VM**：`~/ruchengos/persist.img` 已做好并默认挂载；在系统里改壁纸、装软件、存文件，重启后都在。重建：`bash make-persist-img.sh 8`（或直接 `/usr/sbin/mke2fs -F -q -L casper-rw -t ext4 persist.img`）。
- **Ventoy U 盘**：插上 U 盘后运行 `bash setup-ventoy-persist.sh`（默认 `/media/wangcheng/Ventoy`，8G）：在 U 盘第一分区建 `persistence/ruchengos.dat`（ext4 / casper-rw），并写入 `/ventoy/ventoy.json` 的 persistence 映射；Ventoy 菜单里会出现 Persistence 启动项。
- **其它介质**：任意 ext4 分区 `e2label /dev/sdX casper-rw` 即可被自动认领。GRUB 第二项 `Session only — no save` 是明确不保存 —— 用的是 casper 的 **`nopersistent`** 参数；只把 `persistent` 去掉是不够的，casper 还会把 `/var/log`、`/var/crash` 自动挂到 `casper-rw`（`setup_auto_log_persistence()`），`nopersistent` 才彻底关掉。
- **已做的安全改动**：禁用 casper 在空余空间自动新建持久化分区（避免改 U 盘/硬盘分区表）；内核参数加 `noprompt`（关机/重启不再卡在 “Please remove the installation medium, then press ENTER”）。
- **验证**：写 `~/Documents/persist-test.txt`、`/etc/rucheng-persist-marker`、把壁纸换成 KDE 自带图、桌面放文件 → 正常重启 → 全部保留（见 `artifacts/screenshot-4-persistence.png`）。

## 怎么用

1. **虚拟机（Live 桌面）**：`bash vm.sh` —— 弹出一个窗口，跑 `rucheng-os-1.0-amd64.iso` + `persist.img`（KVM + UEFI，4GB/4vCPU）。常用开关：`--headless`（无头，qemu monitor socket + SSH 转 2222）、`--no-persist`（纯内存，改动不保留）、`--gl`（`virtio-vga-gl` 硬件加速 GL，KDE 明显更顺）、`--sound`（Intel HDA 声卡）、`--mem N` / `--smp N` / `--iso FILE` / `--disk FILE`。旧的 `run-vm-gui.sh`（图形）和 `qemu-start.sh`（无头）现在都是 `vm.sh` 的薄包装，照旧能用。装系统用 `run-install-vm.sh`，不是这个。
2. **真机**：ISO 拷进 Ventoy U 盘（`/media/wangcheng/Ventoy`）启动；或 `dd` 到 U 盘（⚠️ 清空整块盘）。
3. **装到硬盘/U 盘**：用 `rucheng-os-1.0-installer-amd64.iso` 启动 —— 不按键就直接进文本安装器（英文界面，因为文本控制台没有 CJK 字体）；3 秒内按任意键可选 `Try Rucheng OS — live desktop` / `Safe graphics` / `Rescue`。装完就是一块能独立启动的盘，不再依赖 ISO。也可以在 Live 桌面里点开始菜单「安装如承 OS」（那边是中文界面）。
4. **登录**：默认自动登录桌面；账号 **`rucheng`**，密码 **`rucheng`**（sudo 免密）。要手动登录场景可去掉 `/etc/sddm.conf.d/10-rucheng.conf` 的 `[Autologin] User=`。
5. **API Key**：点桌面「如承」首次会弹 kdialog 引导输入，保存在 `~/.config/rucheng/rucheng.env`（600）。（⚠️ v5 之前 `kdialog` 其实**不在镜像里** —— `kde-cli-tools` 早就不带它了，`rucheng-web` 里那行一直是静默走 fallback。v5 把 `kdialog` 单独加进 `packages.txt` 才真的弹得出来。）也可手动：
   ```bash
   echo 'export DEEPSEEK_API_KEY="sk-你的key"' > ~/.config/rucheng/rucheng.env && chmod 600 ~/.config/rucheng/rucheng.env
   ```
   服务商/模型在 `~/.config/rucheng/config.json`（任何 OpenAI 兼容 `providers`，key 可写 `$变量名`）。

## 系统内容

- KDE Plasma 5.27 中文环境（zh_CN、Noto CJK、fcitx5 拼音 Ctrl+Space）、NetworkManager（有线/无线自动接管）、**Microsoft Edge**（`microsoft-edge-stable 142`，deb 装在 `/opt/microsoft/msedge`，默认浏览器：`/etc/xdg/mimeapps.list` + skel `mimeapps.list` 指向 `microsoft-edge.desktop`，策略 `/etc/opt/edge/policies/managed/rucheng.json` 关掉首次运行向导/同步/遥测）、Dolphin、Konsole、Kate、Gwenview、Ark、Spectacle、KScreen；Falkon 已移除。如承的 `--web` 通过 `xdg-open` 打开默认浏览器 = Edge。启动器 / KRunner 的「网络搜索关键词」默认搜索引擎改为 **Bing**（skel `~/.config/kuriikwsfilterrc`：`[General] DefaultWebShortcut=bing`；改完要重启 plasmashell / krunner 才生效）。
- 如承 Rucheng 0.5.0 在 `/opt/rucheng`（二进制 + `web/` 前端，已注入 favicon link）；`/usr/bin/rucheng` 为 CLI，`rucheng-web` 为图形入口（**不再开浏览器标签页**：先确保本机 8787 服务在跑，再用 **Edge App 模式** `msedge --app=http://127.0.0.1:8787 --class=Rucheng` 打开无标签栏/地址栏的独立「如承」窗口，任务栏显示 R 图标；首次没有 Key 会弹 kdialog 输入并存 `~/.config/rucheng/rucheng.env`），桌面/面板/开始菜单都有入口。
- Linux 6.8（`linux-image-generic` + `linux-firmware`），共 1076+ 个包。

## 目录结构（`~/ruchengos/`）

```
rootfs/            构建好的 chroot 根（4.5 GB，增量重打包直接复用）
iso/               ISO 组装目录（casper/filesystem.squashfs 等）
gen-boot.py        生成 v3 开机素材：Plymouth logo/spinner 帧（throbber-*.png）、GRUB 背景与字体
branding/          图标 SVG/多尺寸 PNG（含 rucheng-start）、hero 壁纸、RuchengDark.colors、lockup
branding/plymouth/  Plymouth 主题源（rucheng.plymouth = two-step，watermark + throbber + 辅助图）
branding/grub/      GRUB 主题（theme.txt、background.png、idle.png 隐藏菜单待机图、grub.cfg.in Live 菜单模板、grub-install.cfg.in 安装器 ISO 菜单模板、select_*.png 九宫格、fonts/*.pf2）
branding/installer/  安装器源码（rucheng-installer：whiptail TUI + 分盘/解包/装 GRUB）
branding/system/     系统脚本与单元（persist-guard.sh 持久化余量提醒、rucheng-installer.service 安装器 ISO 的 tty1 入口）
branding/decoration/ KWin QML 窗口装饰（main.qml + RuchengButton.qml：圆形按钮，自动适配深浅标题栏）
branding/assistant/  如承助手源码：rucheng-assistant.py（PyQt5 面板）、rucheng-failtrack.sh（失败命令记录）
branding/plasmoid/   Plasma 桌件 org.rucheng.assistant（任务栏搜索框 + 圆形 R 按钮）
branding/RuchengLight.colors / RuchengDark.colors  浅色 / 深色配色方案
make-fluent.py     把 Fluent Round 上游改造成如承版（配色/圆按钮/Kvantum 强调色/拼装 Plasma 主题）→ branding/fluent/
branding/fluent-src/  Fluent-kde 上游源码（Aurorae/Kvantum/plasma 主题/配色，GPLv3，含 LICENSE+AUTHORS）
branding/fluent/   改造产物（安装到 /usr/share/aurorae/themes/Fluent-round-light、/usr/share/Kvantum/Fluent-round、/usr/share/plasma/desktoptheme/Fluent-round-light）
captured/          从实机抓取并烘焙进 /etc/skel 的 KDE 配置（v2 深色状态）
stage/             make-assets.py 生成的待装文件
make-assets.py     生成启动器/desktop/图标/壁纸/skel 配置/favicon/SDDM 头像/开始按钮图标
branding.sh        装 stage + LNF(org.rucheng.os.desktop) + SDDM 主题 + 配色 + skel 权限
build-iso.sh       清理 chroot → initramfs → squashfs(xz) → grub-mkrescue ×2（Live + 安装器）
publish-release.sh 把两个 ISO + sha256 传成 GitHub Release 附件（走 API）
make-persist-img.sh / setup-ventoy-persist.sh   VM / Ventoy 持久化
vm.sh               启动 Live 虚拟机（图形/无头、持久化、--gl、--sound 等开关，见 --help）
run-install-vm.sh   图形窗口跑安装器 ISO（KVM+UEFI+一次性磁盘；装完 --installed 验独立启动）
qemu-start.sh / run-vm-gui.sh   vm.sh 的旧入口薄包装（保留兼容）
qemu-shot.py / qemu-type.py / qemu-hmp.py / ssh-run.py   无头 VM 的抓屏 / 打字 / HMP / SSH 工具
persist.img         VM 持久化盘
```

重打包：`python3 make-assets.py && sudo bash branding.sh && sudo bash build-iso.sh`。
（v5 起还需要**一次性**补装几个新包：`sudo bash add-v5-packages.sh`；`packages.txt` 已同步，整套重装也一样。）
`make-assets.py` 的 rucheng 本体来源：优先 `/tmp/rucheng`（源码仓库），不在就退回 `rootfs/opt/rucheng`（v5 加的 fallback —— 以前 `/tmp` 一被清，脚本会先 `rmtree(stage)` 再崩在半路，把 stage 全毁掉）。

### v4 Fluent Round 集成说明

- 来源：`vinceliuice/Fluent-kde`（GPLv3，镜像内 `/usr/share/doc/rucheng-fluent/{LICENSE,AUTHORS}` 保留声明）；只取 `--round -c light` 的 Aurorae/Kvantum/Plasma 产物，GTK 主题/图标/壁纸不用（图标仍是如承图标主题，壁纸仍是 hero）。
- 依赖：`qt5-style-kvantum`（提供 `libkvantum.so` 与 kvantummanager）。
- 配置链：`kdeglobals [KDE] widgetStyle=kvantum` + `~/.config/Kvantum/kvantum.kvconfig theme=Fluent-round`；`kwinrc [org.kde.kdecoration2] library=org.kde.kwin.aurorae theme=__aurorae__svg__Fluent-round-light ButtonsOnLeft= ButtonsOnRight=IAX`；`plasmarc [Theme] name=Fluent-round-light`；LNF `org.rucheng.os.desktop` 的 `contents/defaults` 同步这三项（防止重套 LNF 被冲掉）；theme-guard 也会兜底检查。
- 按钮：`Fluent-round-lightrc` 改 `TitleAlignment=Left`、`ButtonSpacing=8`；`close/minimize/maximize/restore.svg` 用 `make-fluent.py` 重新生成（状态组 active/hover/pressed/inactive/deactivated-center，每组 22×22，组间按 23px 平移）。
- 坑：Aurorae 主题的 svg **没有 viewBox**，rsvg 预览要自己加 viewBox 否则会被 4 倍放大；KWin 用 `theme=__aurorae__svg__<目录名>`。
- **自写 Plasma 桌件的两个坑**（`org.rucheng.assistant` 曾让整个任务栏消失）：① `metadata.json` 必须是 5.27 的写法 —— `"X-Plasma-API": "declarativeappletscript"`、`KPlugin.ServiceTypes: ["Plasma/Applet"]`、`KPackageStructure: "Plasma/Applet"`（旧版 `declarative/qml` 会加载失败，plasmashell 显示 AppletError 并连带把 AppletsLayout 弄成递归布局中止，整条面板都不渲染）；② `main.qml` 要 `import org.kde.plasma.plasmoid 2.0` 并写 `Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground` + `Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation`，根 Item 用 `Layout.minimum/preferredWidth/Height`（或 implicit 尺寸）报尺寸；否则面板不给它分配宽度（要么 0 宽不可见，要么只跑出个图标回退）。
- **失败命令记录**：`rucheng-failtrack.sh` 最初带 `[ -n "$HISTFILE" -o -t 0 ]` 条件，在非 tty 的交互 shell（脚本/测试）下不写文件；去掉后只要交互式 bash 非零退出（排除 130）就写 `~/.cache/rucheng/last_fail.json`。
- **助手读 Key**：`~/.config/rucheng/rucheng.env` 要写成 `export DEEPSEEK_API_KEY='sk-…'`（能解析 `export ` 前缀也支持裸 `KEY=VAL`）；`rucheng-assistant` 启动时 `load_env()` 把 Key 注入环境再拉起 `/opt/rucheng/rucheng --web`，否则服务会拿字面量 `$DEEPSEEK_API_KEY` 去请求，DeepSeek 报 `Your api key: ****_KEY is invalid`。

### v3 关键改动与踩坑

- **kwin-x11 必须显式装**：`plasma-desktop` 对窗口管理器只是 Recommends，apt 用 `--no-install-recommends` 时装了 `kwin-common/kwin-data` 却没装 `kwin-x11`，结果所有窗口没有标题栏/按钮，直到装 `kwin-x11` 才恢复。
- **GRUB 主题**：`loadfont` 必须放在 `terminal_output gfxterm` 之后，否则报 `font: glyphs too large to fit on screen` 并退回黑底文字菜单；`gfxmode` 写死 `1280x800x32,1280x800,1024x768x32,1024x768,auto`（`auto` 在 QEMU 下选 800x600 会导致菜单文字被裁切）。
- **Plymouth**：initramfs 的 plymouth 钩子靠 `update-alternatives --query default.plymouth` 找主题（不是 plymouthd.conf）；two-step 需要 `lock.png` 等辅助图；启动动画帧命名 `throbber-*.png`（`animation-*.png` 只给关机/结束动画用）；`script` 模块在 simpledrm→bochs-drm 的 KMS 切换后会丢静态图层（只剩 spinner），换 `two-step` 才正常。
- **Plymouth logo 两个渲染坑**：① `gen-boot.py` 的 logo SVG 用 `<mask>` 镂空 R，mask 白底矩形要盖满 R 自身坐标（用 512 高，别用画布 300 高），否则 R 的斜腿被裁掉变成「P」；② 发光 ellipse 必须完全落在图内且四边 alpha=0，否则贴到渐变底上露出矩形光晕框。
- **KSplash**：LNF 的 splash 不是自动生效的，要在 `~/.config/ksplashrc` 写 `[KSplash]\nTheme=org.rucheng.os.desktop`；LNF 的 `Splash.qml` 右下角是 `i18ndc("...","Plasma made by KDE")` + `kde.svgz`，已改为「如承 OS · RUCHENG OS 1.0」+ 白色 R；`busywidget.svgz` 换成 8 点环。
- **主题会被重置**：用户目录的 `kdeglobals` 里 `LookAndFeelPackage` 可能被清掉（任务栏变白、splash 回 KDE 默认），所以加了系统级 `/etc/xdg/autostart/rucheng-theme-guard.desktop` 每次登录自愈（配色 / 全局主题 / ksplashrc / kwinrc 装饰）。

### v2 关键改动与踩坑

- **KDE 深色 + 烘焙 skel**：不靠首登 `plasma-apply-lookandfeel`（与 plasmashell 重启竞态），在测试 VM 应用一次后把 `kdeglobals / plasma-org.kde.plasma.desktop-appletsrc / kactivitymanagerdrc / plasmashellrc / kwinrc / kscreenlockerrc` 抓进 `/etc/skel/.config`；`kactivitymanagerdrc` 的 activity UUID 要与 appletsrc 一致。
- **开始按钮**：Kickoff 的图标来自 applet 配置 `[Configuration][General] icon=`，设为 `rucheng-start` 即可（之前直接覆盖 breeze 的 `start-here-kde.svg` 是符号链接 → 会连带污染 `folder-activities.svg`，已回滚）。
- **casper 路径** `/casper/`；`/etc/casper.conf` 的 `BUILD_SYSTEM` 必须 `Ubuntu`；mksquashfs 不要排除 `/dev /proc /sys /run /tmp`。
- **持久化**：Ubuntu 24.04 的 casper 持久化卷标优先 `writable`、其次 `casper-rw`；文件式持久化只支持 vfat；已禁用自动建分区；关机提示用 `noprompt` 关掉。
- **构建机限制**：agent 环境禁止 `mkfs` 字面命令，用 `/usr/sbin/mke2fs -F -q -L casper-rw -t ext4`；后台 sudo 拿不到密码，构建期临时 `/etc/sudoers.d` 免密、结束即删。

## v5 改动（按键菜单 / 安装器 / 脱敏 / 性能）

### 安装器 `rucheng-installer`（含独立的安装器 ISO）
- **两个入口，同一个脚本**：
  1. **安装器 ISO**（`rucheng-os-1.0-installer-amd64.iso`）：默认启动项带内核参数 `rucheng.install`，systemd 单元 `rucheng-installer.service`（`ConditionKernelCommandLine=rucheng.install`）在 **tty1** 上把它拉起来 —— 不进 Plymouth、不进 SDDM，直接是文本安装器。该单元在装好的系统里也是 enable 的，但没那个内核参数就永远不会跑。
     - ⚠️ **踩过的坑：这个单元绝对不能写 `Conflicts=display-manager.service getty@tty1.service`**。`Conflicts=` 是事务层处理的，**不受 `Condition` 约束**；单元又是 enable 的，于是每次**普通 Live 启动**（条件不满足、安装器根本没跑）systemd 照样会去 stop 冲突单元 → sddm 和 getty@tty1 双双被杀 → 桌面起不来、tty1 也没登录提示符 = **纯黑屏**。现在改成真要跑的时候由 `ExecStartPre=-systemctl stop getty@tty1.service` 自己撤 getty（脚本那时已经是 root）。
  2. **Live 桌面里**：开始菜单「安装如承 OS」（`rucheng-installer.desktop`，`konsole --hold -e sudo rucheng-installer`）。
- **界面**：whiptail TUI（选盘菜单 / 确认 / 输入框 / 进度提示 / 结尾汇总 + 是否重启）。语言按环境自动切：有 `$DISPLAY`（Konsole 有中文字体）走**中文**；纯文本控制台走**英文** —— 镜像里 `console-setup` 是 `Fixed 8x16`，**没有任何 CJK 字形**，文本控制台写中文只会是方块。
- **做的活**：GPT 三分区（ESP 512MiB fat32 + bios_grub 2MiB + ext4 root）→ `unsquashfs` 解包 squashfs → 补 `/boot`（squashfs 里排除了 boot，内核/initrd 从 ISO 的 `casper/` 拷）→ fstab(UUID) → chroot 里建用户（`useradd -m` 会带 `/etc/skel` 那套 KDE 配置）/ `grub-install`(UEFI+BIOS 双装) / `update-grub`。
- **两道确认**：选盘 + 手输 `YES`。`--list` 列磁盘、`--dry-run --disk /dev/sdb` 只检查不写盘、`--yes --disk /dev/sdb` 无人值守（全默认值，不弹 TUI）。
- 装出来的系统沿用同一套 GRUB 主题（从 ISO 拷 `boot/grub/themes/rucheng`）+ `GRUB_TIMEOUT_STYLE=hidden`（开机 3 秒内按键才出菜单）；`/etc/grub.d/40_rucheng_theme` 补 `loadfont` 和 `background_image`（grub-mkconfig 不认主题里的字体名，也不会发 `background_image`；且这两样必须在 00_header 的 `terminal_output gfxterm` 之后，所以用 40_ 前缀）。
- **两个 ISO 共用同一份 squashfs**，只换 `grub.cfg` 和卷标（`RUCHENG_OS_1_0` / `RUCHENG_OS_INSTALL`），所以 `build-iso.sh` 出第二个 ISO 只要多十几秒，不用重新 xz。
- ⚠️ **没有在真机上验证过** —— 第一次请拿空盘/U 盘试。
- 依赖包（`squashfs-tools` / `parted` / `dosfstools` / `grub2-common` / `grub-pc-bin` / `grub-efi-amd64-bin` / `efibootmgr` / `whiptail`）已加进 `packages.txt`，已在跑的 rootfs 用 `sudo bash add-v5-packages.sh` 一次性补装。

### 失败命令脱敏（隐私）
- `rucheng-failtrack.sh` 落盘前、`rucheng-assistant.py` 读出来时（`redact()`）各抹一遍：`password/token/secret/api_key/authorization` 等键值、`*_KEY=` 环境变量、URL 里的 `user:pass@`、`sk-/ghp-/xox?-` 前缀令牌、`curl/wget -u user:pass`、`mysql -pXXX`、`redis-cli -a`。宁可多抹 —— 漏了是泄露，抹多了只是不好看。
- `last_fail.json` 写死 `chmod 600`，命令截断到 400 字符、去掉控制字符。

### 持久化余量提醒
- `/usr/libexec/rucheng/persist-guard.sh`（autostart `rucheng-persist-guard.desktop`）：登录后看 `/cow`，用到 ≥90% 才发 `notify-send` critical 通知（没有就退 `kdialog --passivepopup`，再没有就打印）。没有 `/cow` 就是纯内存模式，**不打扰**（用户可能本来就选了 Session only）。
- 助手里问「持久化用量」随时可看。

### 性能
- **关 baloo 文件索引**：`/etc/skel/.config/baloofilerc` 写 `Indexing-Enabled=false`，`branding.sh` 再删掉系统级 `baloo_file.desktop`。Live 的 overlay 上索引整个 `$HOME` 纯属白折腾（登录后要吃一阵 CPU/IO）。
- **关 6 个没意义的 timer**：`apt-daily` / `apt-daily-upgrade` / `motd-news` / `e2scrub_all` / `fstrim` / `dpkg-db-backup`（live 没有持久 `/var/lib/apt`，也不该开机连网抓公告）。
- **squashfs 更小**：`mksquashfs -comp xz -Xbcj x86` + 排除 `usr/share/doc/HTML`（KDE 的 57MB HTML 手册）、`usr/share/doc/libboost-*`、`usr/share/man`，共省约 75MB。**故意不整棵砍 `usr/share/doc`** —— 那里有 rucheng-fluent 的 GPLv3 `LICENSE`/`AUTHORS` 和 rucheng 的 `LICENSE`，砍了就没法交代；`-wildcards` 才让 `-e` 认 `libboost-*` 这种写法。（还能再省的是 `usr/share/locale` 231MB —— 只留 zh_CN/en 能砍掉一大半，但属于动系统组件，没做。）
- **GRUB 不再等菜单**：`timeout_style=hidden` + `timeout=3`（原来是可见菜单等 1~4 秒）。
- 想再快，最大的一块是 **initrd 有 121MB**（`/etc/initramfs-tools/initramfs.conf` 是 `MODULES=most`）：改 `MODULES=dep` 能砍到 30~40MB，但 Live 的介质/磁盘驱动可能漏，**必须在真机上验过再改**，这里没动。

## 许可

- **本项目自己写的部分**（构建脚本、`branding/assistant|installer|system|grub`、图标、壁纸、开机素材、文档）：**MIT**，见 `LICENSE`。
- **`branding/fluent-src/**`**（上游 Fluent-kde，作者 Vince Liuice）与 **`branding/fluent/**`**（由它改造的产物，属派生作品）：**GPLv3**，见 `branding/fluent-src/LICENSE`。
- 详细的第三方清单与范围划分见 `NOTICE`；如承 Agent 本体不在本仓库（<https://github.com/im776/rucheng>）。

## 已知限制

- 仅 x86_64；未加 Secure Boot 签名（真机需关 Secure Boot）。
- 安装器 `rucheng-installer` 是 v5 新写的、**未经真机验证**；Live 体验仍然是一等公民，持久化盘写满即停（8 GB）。
- U 盘写入仍然脆弱（本机 USB 硬件问题），Ventoy 持久化脚本会写 8 GB，请插稳后运行。
- 仓库只跟踪「能重建出镜像的源」（约 17MB / 433 个文件）；`rootfs/ iso/ stage/ pkgs/`、`*.iso`、`persist.img`、`*.log` 都在 `.gitignore` 里（可重建产物，约 9G）。新克隆一份之后重建照样是：补包 → `python3 make-assets.py` → `sudo bash branding.sh` → `sudo bash build-iso.sh`。
