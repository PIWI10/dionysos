Discord in a Rust window with your own Vencord and a frosted glass theme. Fork of [Dorion](https://github.com/SpikeHD/Dorion) 7.1.0.

## New in this version

- **The app is now simply called Dionysos** (it was Dionysos Glass). Your settings, your session and your shortcuts are kept.
  - The command is `dionysos`. On Linux, `dionysos-glass` keeps working if you already bound it to a key.
  - Installs of Dionysos Glass update to this version by themselves, as usual.
  - Arch: the package is now [`dionysos-bin`](https://aur.archlinux.org/packages/dionysos-bin).

[Trailer and presentation page](https://piwi10.github.io/dionysos/) · [Discord server](https://discord.gg/EgvSsVufhC)

New in 2026.12: one place for the look of the app, PC sound in screen sharing without the voices of the call (Linux), call shortcuts
that work in a game, Omarchy bar widget, saved themes, detached windows, going back to the previous version in one click.

## Install

**Linux / macOS** (no Rust, Node or ImageMagick needed):

```bash
curl -fsSL https://raw.githubusercontent.com/PIWI10/dionysos/glass/install.sh | bash
```

**Windows** (PowerShell):

```powershell
irm https://raw.githubusercontent.com/PIWI10/dionysos/glass/install.ps1 | iex
```

Or download the file for your system below and check it against `SHA256SUMS`.

| File | System |
|---|---|
| `dionysos-linux-x86_64.tar.gz` | Linux x86_64 (CEF / Chromium 158 bundled) |
| `dionysos-amd64.deb` | Debian, Ubuntu, Mint |
| `dionysos-windows-x64-setup.exe` | Windows 10/11 x64 (WebView2) |
| `dionysos-macos-arm64.dmg` | macOS on Apple Silicon (system WebKit) |
| `dionysos-glass-…` | the same files under the former name, only for the updates of older versions |

> The Windows build is checked on a fresh Windows machine, the macOS build was tried on a real Mac (M6, macOS 27.3).
> They are not signed: expect a SmartScreen warning on Windows and a Gatekeeper warning on macOS.
