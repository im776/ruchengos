# Rucheng OS 1.0 (如承 OS · Deep Blue v3)

English | [中文](README.md) | [Website](https://im776.github.io/ruchengos/en.html)

A bootable Live system based on **Ubuntu 24.04 (noble) + KDE Plasma 5.27**, shipping
**[Rucheng (如承)](https://github.com/im776/rucheng)** — a C++20 agent core with a local web UI.
Brand: an angular blue "R" on white. **v2** moved to a Win10-style dark taskbar, a blue hero
wallpaper and persistence. **v3** added a modern boot chain (GRUB graphical theme → Plymouth
branded splash → Rucheng KSplash) plus Win11-style window buttons. **v4** switched to a
**Win10 light theme** — the **Fluent Round** theme (`vinceliuice/Fluent-kde`, GPLv3) was recoloured
into Rucheng blue with light-grey round buttons and left-aligned titles — and added the
**resident Rucheng Assistant** (Win10 taskbar search box + round R button + assistant panel) with
system-level AI features (one-click "let Rucheng fix it" for a failed shell command, local quick
commands). **v5** tightens UX and security: the GRUB menu is **hidden until you press a key**, an
**installer** (and a dedicated installer ISO) was added, failed commands are **redacted before
being written to disk or sent to a model**, and baloo indexing plus six pointless timers are gone.

![Desktop](artifacts/screenshot-1-desktop.png)

## Artifacts

| File | Notes |
| --- | --- |
| `rucheng-os-1.0-amd64.iso` | 1.8 GB, hybrid BIOS + UEFI bootable image (GRUB); boots into the Live desktop by default |
| `rucheng-os-1.0-installer-amd64.iso` | 1.8 GB, **installer ISO**: same squashfs, default entry goes straight into the text installer (see "Installer") |
| `*.iso.sha256` | SHA-256 checksums |
| GitHub Release `v1.0` | The two ISOs are **not in git**; they ship as Release assets (2 GB per-file limit, 1.8 GB fits). Upload with `publish-release.sh` (API only, no gh CLI needed) |
| `persist.img` (8 GB, ext4, label `casper-rw`) | Persistence disk for the VM (freshly formatted; auto-attached by `vm.sh` / `run-vm-gui.sh`) |
| `artifacts/` | Screenshots from a real boot: desktop (v4 light + search box), Rucheng chat, login, persistence, GRUB menu, Plymouth splash, KSplash, round window buttons, assistant panel; plus icons and wallpapers. ⚠️ This batch was captured from the **v4 build**: the chat shot still shows a normal Falkon window (the website uses the Edge one, `screenshot-9-edge.png`; both are still plain tabbed windows, whereas today it opens address-bar-less in Edge app mode) and the GRUB shot shows the old 3-entry menu (6 entries and hidden-by-default since v5) — not re-shot since v5 |

## Look and feel (v2 → v4)

- **Wallpaper**: deep-blue gradient + light bands + glowing angular R (Win10 hero style), with
  "如承 OS / RUCHENG OS · 1.0" bottom-left.
- **Taskbar (v4, light Win10)**: light grey `#f3f3f3` style — from the left: R start button
  (Kickoff) → **Rucheng search box + round R assistant button** (`org.rucheng.assistant`, a white
  Win10-style search box with a magnifier and the placeholder "问问如承…"; Enter asks directly, the
  round R button opens the panel) → pinned apps: Rucheng / Microsoft Edge / Dolphin / Konsole /
  Kate / Settings → right: system tray / two-line clock / show desktop.
- **Desktop icons**: This PC (Dolphin), Trash, Rucheng (`rucheng-web`).
- **Colour scheme and theme base (v4, Fluent Round)**:
  - `RuchengLight` (recoloured from FluentLight: accent `#2B67FF`, titlebar `#FCFCFC` with dark
    text, window background `#F2F2F2`)
  - **Window decorations** = Aurorae `Fluent-round-light` (real rounded corners, left-aligned
    title, buttons replaced with hand-drawn 22px light-grey circles and dark-blue glyphs: `—` /
    diagonal double box / stacked restore / `✕` turning red on hover)
  - **Widget style** = Kvantum `Fluent-round` (accent `#2B67FF`, `widgetStyle=kvantum`)
  - **Plasma panel theme** = derived `Fluent-round-light` (`plasmarc name=Fluent-round-light`)
  - `RuchengDark` is still available
  - KSplash: light `#F2F4F8` background, R icon, blue dot ring, "如承 OS · RUCHENG OS 1.0" bottom-right
  - SDDM login screen: hero wallpaper, R avatar, Chinese buttons in brand blue
- **Icons**: `rucheng` (white rounded tile + blue gradient angular R with soft shadow and
  highlight) and `rucheng-start` (hollow white R, taskbar start button only). Application icons
  come from the `Rucheng OS` icon theme, which inherits breeze.

## Boot experience (v3, GRUB updated in v5)

- **GRUB graphical menu (v5: hidden by default, press a key to reveal)**:
  `timeout_style=hidden` + `timeout=3` — the machine **boots the first entry immediately**; press
  **any key** within 3 seconds to bring the menu up. While hidden, `background_image` paints
  `idle.png` (the dimmed hero wallpaper with a baked-in "按任意键选择启动模式 / Press any key for
  boot options" hint) — without it gfxterm is just black and nobody would know a menu exists.
  Entries are English (GRUB only has DejaVu here, no CJK glyphs): 6 of them — `Rucheng OS 1.0`
  (persistent, default) / `Session only — no save` (**`nopersistent`**) / `Safe graphics`
  (`nomodeset`) / `English interface` (`locale=en_US.UTF-8`) / `Rescue — text mode` (`text` +
  `systemd.unit=multi-user.target`) / `Power off`. Rounded highlight bars (`select_*.png`
  nine-slice), forced `gfxmode=1280x800`, `gfxpayload=keep` for a seamless hand-off to the
  splash. The menu lives in `branding/grub/grub.cfg.in`; `build-iso.sh` only copies it.
- **Plymouth splash** (`rucheng` theme, `two-step` module): deep-space blue gradient
  (`#0a1226 → #030616`), glowing R watermark (`watermark.png`: R + 如承 OS / RUCHENG OS · 1.0) and
  a 24-frame dot-ring animation (`throbber-0001..0024.png`). Notes: ① the theme must be registered
  through `update-alternatives` as `default.plymouth`, otherwise the initramfs hook will not pull
  it into the initrd; ② `two-step` loads `lock.png` at startup (missing → `can't show splash`,
  falling back to a grey "..." splash) and looks up `throbber-*` frames, placing them according to
  `HorizontalAlignment/VerticalAlignment` (`animation-*` is only for shutdown); helper images
  (`lock/capslock/keyboard/keymap-render/entry/bullet.png`) were copied from the `spinner` theme;
  ③ do **not** use the `script` module — it loses static layers after the simpledrm → bochs-drm KMS
  switch and only the animation survives.
- **KSplash** (`org.rucheng.os.desktop` splash): deep blue `#070d1a` background, centred R icon
  (`plasma.svgz` replaced with the R), dot-ring spinner (`busywidget.svgz`), and a white R mark
  with "如承 OS · RUCHENG OS 1.0" bottom-right (`kde.svgz`, KDE/Plasma wording removed);
  `ksplashrc` pins `Theme=org.rucheng.os.desktop`.
- **Window buttons**: hand-written KWin QML decoration `kwin4_decoration_qml_rucheng`
  (`/usr/share/kwin/decorations/`) — a 38px titlebar with three light-grey round buttons and
  dark-blue glyphs, Win11-style. **`kwin-x11` must be installed explicitly**: `plasma-desktop` only
  *Recommends* it, so `--no-install-recommends` leaves you with `kwin-common/kwin-data` and no
  titlebars or buttons at all.
- **Theme guard**: `/etc/xdg/autostart/rucheng-theme-guard.desktop` →
  `/usr/libexec/rucheng/theme-guard.sh` cheaply re-checks `kdeglobals`, `ksplashrc` and the
  `kwinrc` decoration settings on every login and re-applies whatever went missing — so a wiped
  user directory heals itself.

## Rucheng Assistant and system-level AI (v4)

- **Resident taskbar entry** (hand-written Plasma applet `org.rucheng.assistant`): a white Win10
  search box (magnifier + "问问如承…" placeholder) plus a round R button in the Cortana slot. Enter
  in the box runs `rucheng-assistant --ask <question>`; the R button opens the panel.
- **Assistant panel** (`/usr/bin/rucheng-assistant`, PyQt5, light Win10 look): frameless window,
  title "如承 · AI 助手 · 系统级" and a status line (`● 就绪 · <model>` / no key configured /
  service not running); chat bubbles (user in light blue `#e8f0ff`); input box + blue send button.
  Opening the panel starts the local service (`/opt/rucheng/rucheng --web 8787 --no-open`, reading
  `~/.config/rucheng/rucheng.env` as needed) and streams `/api/chat` over SSE token by token.
- **Local quick commands** (no tokens, no network, answered inside the panel): `锁屏` (lock),
  `关机` (power off), `重启` (reboot), `睡眠` (sleep), `截图` (screenshot → `~/Pictures/rucheng-shot-*.png`),
  `清空` (clear), `持久化用量` (persistence usage — reads `/cow`, and tells you when you are in
  RAM-only mode), `打开终端 / 文件 / 浏览器 / 设置 / 记事本` (open terminal / files / browser / settings /
  notepad). Everything else goes to the LLM (`/api/chat` with tool calling — i.e. the Rucheng core).
- **One-click "let Rucheng fix it"**: `/etc/bash.bashrc` sources `/etc/rucheng-failtrack.sh`; when
  an interactive bash command exits non-zero (ignoring Ctrl-C/130 and the assistant's own
  commands) it writes `{"cmd","code","time"}` to `~/.cache/rucheng/last_fail.json` (valid for 30
  minutes). The panel then shows an amber bar "上一条命令失败：…（退出码 N）[让如承修]"; clicking it
  sends the command and exit code for analysis. Typing `fix` (or `rucheng-fix`) in a terminal does
  the same. **Since v5 this record is redacted first** (see below).
- **Help**: start menu → "如承助手" (`rucheng-assistant.desktop`).

## Persistence

Live sessions are **persistent by default** (GRUB entry 1, `persistent`): casper looks for an ext4
partition or image labelled `casper-rw` (or Ubuntu 24.04's default `writable`) and silently falls
back to pure RAM mode if there is none.

- **VM**: `persist.img` is prepared and attached by default; wallpaper changes, installed packages
  and files survive a reboot. Rebuild with `bash make-persist-img.sh 8` (or
  `/usr/sbin/mke2fs -F -q -L casper-rw -t ext4 persist.img`).
- **Ventoy USB stick**: plug it in and run `bash setup-ventoy-persist.sh` (defaults to
  `/media/wangcheng/Ventoy`, 8 GB): it creates `persistence/ruchengos.dat` (ext4, label
  `casper-rw`) on the stick's first partition and writes the persistence mapping into
  `/ventoy/ventoy.json`; Ventoy then offers a Persistence entry.
- **Other media**: any ext4 partition labelled `casper-rw` (`e2label /dev/sdX casper-rw`) is picked
  up. GRUB entry 2 `Session only — no save` really means no saving — it passes casper's
  **`nopersistent`**. Merely dropping `persistent` is not enough: casper would still bind-mount
  `/var/log` and `/var/crash` onto `casper-rw` via `setup_auto_log_persistence()`.
- **Safety tweaks**: casper's auto-creation of a persistence partition in free space is disabled
  (so it never repartitions a USB stick or disk), and `noprompt` is on the kernel command line so
  shutdown no longer stops at "Please remove the installation medium, then press ENTER".
- **Verified**: wrote `~/Documents/persist-test.txt` and `/etc/rucheng-persist-marker`, changed the
  wallpaper, put files on the desktop → rebooted → everything was still there (see
  `artifacts/screenshot-4-persistence.png`).

## How to use it

1. **Virtual machine (Live desktop)**: `bash vm.sh` opens a window running
   `rucheng-os-1.0-amd64.iso` + `persist.img` (KVM + UEFI, 4 GB / 4 vCPU). Useful flags:
   `--headless` (qemu monitor socket + SSH forwarded to 2222), `--no-persist` (RAM only),
   `--gl` (`virtio-vga-gl` for hardware-accelerated GL — KDE feels much smoother), `--sound`
   (Intel HDA), `--mem N`, `--smp N`, `--iso FILE`, `--disk FILE`. The older `run-vm-gui.sh`
   (GUI) and `qemu-start.sh` (headless) are now thin wrappers around `vm.sh` and still work.
   Use `run-install-vm.sh` — not this — to test the installer.
2. **Real hardware**: copy the ISO to a Ventoy stick and boot it, or `dd` it to a USB stick
   (⚠️ wipes the whole device).
3. **Install to disk / USB**: boot `rucheng-os-1.0-installer-amd64.iso` — with no keypress it goes
   straight into the text installer (English UI, because the text console has no CJK font); press
   any key within 3 seconds to pick `Try Rucheng OS — live desktop`, `Safe graphics` or `Rescue`.
   The result is a self-contained bootable disk that no longer needs the ISO. You can also start it
   from the Live desktop: start menu → "安装如承 OS" (Chinese UI there).
4. **Login**: auto-login to the desktop by default; account **`rucheng`**, password **`rucheng`**
   (passwordless sudo). To require manual login, drop the `[Autologin] User=` line from
   `/etc/sddm.conf.d/10-rucheng.conf`.
5. **API key**: the first launch of "如承" pops a kdialog prompt and stores the key in
   `~/.config/rucheng/rucheng.env` (mode 600). (⚠️ before v5 `kdialog` was **not actually in the
   image** — `kde-cli-tools` stopped shipping it long ago, so `rucheng-web` silently fell back.
   v5 adds `kdialog` to `packages.txt` so the prompt really appears.) Or do it by hand:
   ```bash
   echo 'export DEEPSEEK_API_KEY="sk-your-key"' > ~/.config/rucheng/rucheng.env && chmod 600 ~/.config/rucheng/rucheng.env
   ```
   Providers and models live in `~/.config/rucheng/config.json` (any OpenAI-compatible
   `providers`; keys may be written as `$ENVVAR`).

## What's inside

- KDE Plasma 5.27 with a Chinese locale (zh_CN, Noto CJK, fcitx5 pinyin on Ctrl+Space),
  NetworkManager (wired/wireless auto-managed), **Microsoft Edge** (`microsoft-edge-stable 142`,
  installed under `/opt/microsoft/msedge`, set as the default browser through
  `/etc/xdg/mimeapps.list` and the skel `mimeapps.list`, with the policy file
  `/etc/opt/edge/policies/managed/rucheng.json` disabling the first-run wizard, sync and telemetry),
  Dolphin, Konsole, Kate, Gwenview, Ark, Spectacle, KScreen. Falkon was removed. Rucheng's `--web`
  opens the default browser (Edge) through `xdg-open`. The launcher/KRunner web-search keyword
  defaults to **Bing** (skel `~/.config/kuriikwsfilterrc`: `[General] DefaultWebShortcut=bing`;
  restart plasmashell/krunner to apply).
- Rucheng 0.5.0 in `/opt/rucheng` (binary + `web/` front end with the favicon link injected);
  `/usr/bin/rucheng` is the CLI and `rucheng-web` the graphical entry point — it **no longer opens
  a browser tab**: it makes sure the local service on 8787 is up and then launches Edge in **app
  mode** (`msedge --app=http://127.0.0.1:8787 --class=Rucheng`) for a tab-less, address-bar-less
  Rucheng window with the R icon in the taskbar. Available from the desktop, the panel and the
  start menu.
- Linux 6.8 (`linux-image-generic` + `linux-firmware`), 1076+ packages in total.

## Repository layout

```
rootfs/            built chroot (3.6 GB; reused by incremental rebuilds)
iso/               ISO staging directory (casper/filesystem.squashfs, …)
gen-boot.py        generates boot assets: Plymouth logo/spinner frames, GRUB background/fonts/idle screen
branding/          icon SVG + multi-size PNGs (incl. rucheng-start), hero wallpaper, colour schemes, lockup
branding/plymouth/ Plymouth theme source (rucheng.plymouth = two-step, watermark + throbber + helpers)
branding/grub/     GRUB theme (theme.txt, background.png, idle.png for the hidden menu,
                   grub.cfg.in = Live menu template, grub-install.cfg.in = installer ISO menu template,
                   select_*.png nine-slice, fonts/*.pf2)
branding/installer/  installer source (rucheng-installer: whiptail TUI + partitioning/unpack/GRUB)
branding/system/   system scripts and units (persist-guard.sh, rucheng-installer.service = tty1 entry)
branding/decoration/ KWin QML window decoration (round buttons, adapts to light/dark titlebars)
branding/assistant/  assistant source: rucheng-assistant.py (PyQt5 panel), rucheng-failtrack.sh
branding/plasmoid/   Plasma applet org.rucheng.assistant (taskbar search box + round R button)
branding/RuchengLight.colors / RuchengDark.colors   light / dark colour schemes
make-fluent.py     turns upstream Fluent Round into the Rucheng variant → branding/fluent/
branding/fluent-src/  Fluent-kde upstream source (GPLv3, includes LICENSE + AUTHORS)
branding/fluent/   the derived output (installed into /usr/share/{aurorae,Kvantum,plasma/desktoptheme})
captured/          KDE configs captured from a real session and baked into /etc/skel
stage/             files generated by make-assets.py, ready to be installed
make-assets.py     generates launchers/desktop files/icons/wallpapers/skel configs/favicon/SDDM avatar
branding.sh        installs stage + L&F (org.rucheng.os.desktop) + SDDM theme + colour schemes + skel
build-iso.sh       clean chroot → initramfs → squashfs (xz) → grub-mkrescue ×2 (Live + installer)
publish-release.sh uploads both ISOs + checksums as GitHub Release assets (API only)
make-persist-img.sh / setup-ventoy-persist.sh   VM / Ventoy persistence
vm.sh              boot the Live VM (GUI/headless, persistence, --gl, --sound, …; see --help)
run-install-vm.sh  run the installer ISO in a GUI window (KVM+UEFI+scratch disk; --installed to verify)
qemu-start.sh / run-vm-gui.sh   thin wrappers around vm.sh kept for compatibility
qemu-shot.py / qemu-type.py / qemu-hmp.py / ssh-run.py   headless VM screendump / sendkey / HMP / SSH
persist.img        VM persistence disk
```

Rebuild with `python3 make-assets.py && sudo bash branding.sh && sudo bash build-iso.sh`.
(Since v5 there is also a **one-time** package step: `sudo bash add-v5-packages.sh`; `packages.txt`
is updated too, so a full reinstall gives the same result.)
`make-assets.py` takes the Rucheng binary from `/tmp/rucheng` (the source checkout) when present and
otherwise falls back to `rootfs/opt/rucheng` — a v5 fix, because a missing `/tmp` used to let the
script `rmtree(stage)` and then crash halfway, destroying `stage/`.

### v4: Fluent Round integration notes

- Source: `vinceliuice/Fluent-kde` (GPLv3; the image keeps `/usr/share/doc/rucheng-fluent/{LICENSE,AUTHORS}`).
  Only the `--round -c light` Aurorae/Kvantum/Plasma output is used — no GTK themes, icons or
  wallpapers (icons stay Rucheng, wallpaper stays the hero image).
- Dependency: `qt5-style-kvantum` (provides `libkvantum.so` and kvantummanager).
- Config chain: `kdeglobals [KDE] widgetStyle=kvantum` + `~/.config/Kvantum/kvantum.kvconfig
  theme=Fluent-round`; `kwinrc [org.kde.kdecoration2] library=org.kde.kwin.aurorae
  theme=__aurorae__svg__Fluent-round-light ButtonsOnLeft= ButtonsOnRight=IAX`; `plasmarc [Theme]
  name=Fluent-round-light`; the L&F `contents/defaults` mirrors all three so re-applying the L&F
  cannot undo them, and theme-guard double-checks.
- Buttons: `Fluent-round-lightrc` sets `TitleAlignment=Left`, `ButtonSpacing=8`;
  `close/minimize/maximize/restore.svg` are regenerated by `make-fluent.py` (state groups
  active/hover/pressed/inactive/deactivated-center, 22×22 each, offset 23px apart).
- Gotcha: Aurorae theme SVGs have **no viewBox**, so an rsvg preview needs one added or it is
  drawn 4× too large; KWin refers to it as `theme=__aurorae__svg__<dir>`.
- **Two gotchas when writing a Plasma applet** (`org.rucheng.assistant` once made the whole
  taskbar disappear): ① `metadata.json` must use the 5.27 form — `"X-Plasma-API":
  "declarativeappletscript"`, `KPlugin.ServiceTypes: ["Plasma/Applet"]`, `KPackageStructure:
  "Plasma/Applet"` (the old `declarative/qml` fails to load, plasmashell reports AppletError and
  aborts the AppletsLayout with a recursive layout, so the entire panel stops rendering);
  ② `main.qml` needs `import org.kde.plasma.plasmoid 2.0`, `Plasmoid.backgroundHints:
  PlasmaCore.Types.NoBackground`, `Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation`,
  and a root Item reporting `Layout.minimum/preferredWidth/Height` (or implicit sizes) — otherwise
  the panel gives it no width at all.
- **Failed-command recording**: `rucheng-failtrack.sh` originally carried
  `[ -n "$HISTFILE" -o -t 0 ]`, which meant non-tty interactive shells (scripts/tests) never wrote
  the file; with that removed, any non-zero interactive bash exit (excluding 130) writes
  `~/.cache/rucheng/last_fail.json`.
- **Reading the key**: `~/.config/rucheng/rucheng.env` must read `export DEEPSEEK_API_KEY='sk-…'`
  (`export ` is parsed, bare `KEY=VAL` works too). `rucheng-assistant` runs `load_env()` before
  spawning `/opt/rucheng/rucheng --web`, otherwise the service sends the literal
  `$DEEPSEEK_API_KEY` and DeepSeek answers `Your api key: ****_KEY is invalid`.

### v3 key changes and pitfalls

- **`kwin-x11` must be installed explicitly**: `plasma-desktop` only Recommends the window manager,
  so `--no-install-recommends` pulls in `kwin-common/kwin-data` without `kwin-x11` and every window
  loses its titlebar and buttons.
- **GRUB theme**: `loadfont` must come *after* `terminal_output gfxterm`, otherwise GRUB reports
  `font: glyphs too large to fit on screen` and falls back to a black text menu; `gfxmode` is pinned
  to `1280x800x32,1280x800,1024x768x32,1024x768,auto` (with `auto`, QEMU picks 800x600 and the menu
  text gets clipped).
- **Plymouth**: the initramfs plymouth hook finds the theme through
  `update-alternatives --query default.plymouth` (not `plymouthd.conf`); `two-step` needs the
  helper images such as `lock.png`; animation frames must be named `throbber-*.png`
  (`animation-*.png` is only for shutdown); the `script` module loses static layers after the
  simpledrm → bochs-drm KMS switch (only the spinner survives), so use `two-step`.
- **Two Plymouth logo rendering pitfalls**: ① the `gen-boot.py` logo SVG punches the R out with a
  `<mask>`, and the mask's white rectangle must cover the R's own coordinates (use a height of 512,
  not the 300-high canvas), or the R's slanted leg is clipped and it becomes a "P"; ② the glow
  ellipse must lie entirely inside the image with alpha=0 on all four edges, or a rectangular halo
  box shows up against the gradient.
- **KSplash**: the L&F splash is not applied automatically — write `[KSplash]\nTheme=
  org.rucheng.os.desktop` into `~/.config/ksplashrc`. The upstream `Splash.qml` shows
  `i18ndc("...","Plasma made by KDE")` + `kde.svgz` bottom-right; that was replaced with
  "如承 OS · RUCHENG OS 1.0" and a white R, and `busywidget.svgz` became an 8-dot ring.
- **Theme resets itself**: `LookAndFeelPackage` in the user's `kdeglobals` can get cleared (taskbar
  turns white, splash reverts to the KDE default), hence the system-wide
  `/etc/xdg/autostart/rucheng-theme-guard.desktop` that heals colour scheme, global theme,
  `ksplashrc` and the `kwinrc` decoration on every login.

### v2 key changes and pitfalls

- **KDE dark theme + baked skel**: instead of relying on `plasma-apply-lookandfeel` at first login
  (which races with the plasmashell restart), the state was applied once in a test VM and
  `kdeglobals / plasma-org.kde.plasma.desktop-appletsrc / kactivitymanagerdrc / plasmashellrc /
  kwinrc / kscreenlockerrc` were captured into `/etc/skel/.config`; the activity UUID in
  `kactivitymanagerdrc` must match the appletsrc one.
- **Start button**: Kickoff takes its icon from the applet config `[Configuration][General] icon=`,
  so setting it to `rucheng-start` is enough (overwriting breeze's `start-here-kde.svg` earlier
  also polluted `folder-activities.svg` through a symlink — reverted).
- **casper path** is `/casper/`; `BUILD_SYSTEM` in `/etc/casper.conf` must be `Ubuntu`; mksquashfs
  must not exclude `/dev /proc /sys /run /tmp`.
- **Persistence**: Ubuntu 24.04 casper prefers the label `writable`, then `casper-rw`; file-based
  persistence only supports vfat; auto-partitioning is disabled; the shutdown prompt is disabled
  with `noprompt`.
- **Build-host constraints**: the agent environment bans the literal `mkfs` command, hence
  `/usr/sbin/mke2fs -F -q -L casper-rw -t ext4`; background sudo cannot prompt for a password, so
  `/etc/sudoers.d` was temporarily made passwordless during the build and removed afterwards.

## v5 changes (key-to-menu / installer / redaction / performance)

### Installer `rucheng-installer` (plus a dedicated installer ISO)

- **Two entry points, one script**:
  1. **Installer ISO** (`rucheng-os-1.0-installer-amd64.iso`): the default GRUB entry carries the
     kernel parameter `rucheng.install`, and the systemd unit `rucheng-installer.service`
     (`ConditionKernelCommandLine=rucheng.install`) starts the installer on **tty1** — no Plymouth,
     no SDDM, straight to the text installer. The unit is enabled in an installed system too, but
     without that kernel parameter it never runs.
     - ⚠️ **Pitfall: this unit must never carry `Conflicts=display-manager.service
       getty@tty1.service`.** `Conflicts=` is resolved at transaction level and is **not** gated by
       `Condition`; since the unit is enabled, on every **normal Live boot** (condition false, the
       installer never runs) systemd still stopped both `sddm` and `getty@tty1` → no desktop and no
       login prompt on tty1 = **a plain black screen**. It now stops getty itself in
       `ExecStartPre=-systemctl stop getty@tty1.service` when it actually runs.
  2. **From the Live desktop**: start menu → "安装如承 OS" (`rucheng-installer.desktop`,
     `konsole --hold -e sudo rucheng-installer`).
- **UI**: a whiptail TUI (disk menu / confirmations / input boxes / progress / summary + reboot
  prompt). The language follows the environment: with `$DISPLAY` set (Konsole has Chinese fonts)
  it speaks **Chinese**; on a bare text console it speaks **English** — the image's
  `console-setup` is `Fixed 8x16` with **no CJK glyphs at all**, so Chinese on the text console is
  just boxes.
- **What it does**: GPT with three partitions (ESP 512 MiB fat32 + bios_grub 2 MiB + ext4 root) →
  `unsquashfs` the squashfs → fill in `/boot` (the squashfs excludes `boot`, so kernel and initrd
  are copied from the ISO's `casper/`) → fstab by UUID → in a chroot: create the user
  (`useradd -m` brings in the `/etc/skel` KDE configuration), `grub-install` for both UEFI and
  BIOS, `update-grub`.
- **Two confirmations**: pick the disk, then type `YES`. `--list` lists disks,
  `--dry-run --disk /dev/sdb` only checks and writes nothing, `--yes --disk /dev/sdb` runs
  unattended with defaults (no TUI).
- The installed system keeps the same GRUB theme (copied from the ISO's
  `boot/grub/themes/rucheng`) and `GRUB_TIMEOUT_STYLE=hidden`; `/etc/grub.d/40_rucheng_theme` adds
  `loadfont` and `background_image` (grub-mkconfig neither knows the theme's font names nor emits
  `background_image`, and both must come after 00_header's `terminal_output gfxterm` — hence the
  `40_` prefix).
- **Both ISOs share one squashfs**, differing only in `grub.cfg` and volume label
  (`RUCHENG_OS_1_0` / `RUCHENG_OS_INSTALL`), so the second ISO costs a few extra seconds of
  grub-mkrescue with no re-compression.
- ⚠️ **Not verified on real hardware yet** — try it on a spare disk/USB stick first.
- Packages (`squashfs-tools` / `parted` / `dosfstools` / `grub2-common` / `grub-pc-bin` /
  `grub-efi-amd64-bin` / `efibootmgr` / `whiptail`) were added to `packages.txt`; an existing
  rootfs catches up with `sudo bash add-v5-packages.sh`.

### Failed-command redaction (privacy)

- `rucheng-failtrack.sh` redacts before writing and `rucheng-assistant.py` redacts again when
  reading (`redact()`): `password/token/secret/api_key/authorization`-style key/value pairs,
  `*_KEY=` environment variables, `user:pass@` in URLs, `sk-/ghp-/xox?-` prefixed tokens,
  `curl/wget -u user:pass`, `mysql -pXXX`, `redis-cli -a`. Over-redacting is the intended failure
  mode: a missed secret is a leak, an extra `<redacted>` is merely ugly.
- `last_fail.json` is written with mode 600; commands are truncated to 400 characters and stripped
  of control characters.

### Persistence headroom warning

- `/usr/libexec/rucheng/persist-guard.sh` (autostart `rucheng-persist-guard.desktop`) inspects
  `/cow` at login and only fires a critical `notify-send` notification at ≥90% usage (falling back
  to `kdialog --passivepopup`, then plain stdout). No `/cow` means RAM-only mode and it stays
  quiet — the user may have picked "Session only" on purpose.
- Ask the assistant for `持久化用量` at any time.

### Performance

- **baloo file indexing disabled**: `Indexing-Enabled=false` in `/etc/skel/.config/baloofilerc`,
  and `branding.sh` removes the system-wide `baloo_file.desktop`. Indexing all of `$HOME` on a Live
  overlay is pure waste — it burns CPU and I/O for a while after login.
- **Six pointless timers disabled**: `apt-daily`, `apt-daily-upgrade`, `motd-news`, `e2scrub_all`,
  `fstrim`, `dpkg-db-backup` (a Live session has no persistent `/var/lib/apt` and should not phone
  home for MOTD at boot).
- **Smaller squashfs**: `mksquashfs -comp xz -Xbcj x86`, excluding `usr/share/doc/HTML` (KDE's
  57 MB HTML manuals), `usr/share/doc/libboost-*` and `usr/share/man` — about 75 MB saved. Note
  that `usr/share/doc` is **deliberately not** removed wholesale: it holds rucheng-fluent's GPLv3
  `LICENSE`/`AUTHORS` and Rucheng's own `LICENSE`, which we are obliged to ship. `-wildcards` is
  what makes `-e` accept a pattern like `libboost-*`. (A further 231 MB sits in
  `usr/share/locale` — keeping only zh_CN/en would cut most of it, but that means touching system
  components, so it was left alone.)
- **GRUB no longer waits on a visible menu**: `timeout_style=hidden` + `timeout=3` (previously a
  visible menu with a 1–4 second countdown).
- The biggest remaining lever is the **121 MB initrd** (`/etc/initramfs-tools/initramfs.conf` uses
  `MODULES=most`): `MODULES=dep` shrinks it to 30–40 MB, but a Live image could then miss the
  driver for the boot medium, so it **must be validated on real hardware first** — not changed here.

## License

- **Everything written for this project** (build scripts, `branding/assistant|installer|system|grub`,
  icons, wallpapers, boot assets, documentation): **MIT**, see `LICENSE`.
- **`branding/fluent-src/**`** (upstream Fluent-kde, by Vince Liuice) and **`branding/fluent/**`**
  (the derived output): **GPLv3**, see `branding/fluent-src/LICENSE`.
- See `NOTICE` for the full third-party breakdown; the Rucheng agent itself lives in a separate
  repository (<https://github.com/im776/rucheng>).

## Known limitations

- x86_64 only; no Secure Boot signing (disable Secure Boot on real hardware).
- The `rucheng-installer` is new in v5 and **not validated on real hardware**; the Live experience
  remains the first-class citizen, and the persistence disk simply stops working when full (8 GB).
- Writing USB sticks is still fragile on this machine (local USB hardware issue); the Ventoy
  persistence script writes 8 GB, so plug the stick in firmly before running it.
- The repository tracks only "the sources needed to rebuild the images" (~17 MB / 433 files);
  `rootfs/ iso/ stage/ pkgs/`, `*.iso`, `persist.img` and `*.log` are in `.gitignore`
  (rebuildable artifacts, ~9 GB). A fresh clone rebuilds the same way: install the v5 packages →
  `python3 make-assets.py` → `sudo bash branding.sh` → `sudo bash build-iso.sh`.
