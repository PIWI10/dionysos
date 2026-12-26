Discord in a Rust window with your own Vencord and a frosted glass theme. Fork of [Dorion](https://github.com/SpikeHD/Dorion) 7.1.0.

## New in this version

- **One place for the look of the app**: the "Dionysos Glass" page comes first in the settings, and opens the community themes.
  Vencord's own "Themes" page left the menu, and Dorion's, which picks CSS files, is now called "CSS files".
- Tabs in Vencord's pages are no longer cut.

[Trailer and presentation page](https://piwi10.github.io/dionysos-glass/) · [Discord server](https://discord.gg/EgvSsVufhC)

New in 2026.12.0: PC sound in screen sharing without the voices of the call (Linux), call shortcuts that work in a game, Omarchy
bar widget, saved themes, detached windows, going back to the previous version in one click.

## Install

**Linux / macOS** (no Rust, Node or ImageMagick needed):

```bash
curl -fsSL https://raw.githubusercontent.com/PIWI10/dionysos-glass/glass/install.sh | bash
```

**Windows** (PowerShell):

```powershell
irm https://raw.githubusercontent.com/PIWI10/dionysos-glass/glass/install.ps1 | iex
```

Or download the file for your system below and check it against `SHA256SUMS`.

| File | System |
|---|---|
| `dionysos-glass-linux-x86_64.tar.gz` | Linux x86_64 (CEF / Chromium 158 bundled) |
| `dionysos-glass-amd64.deb` | Debian, Ubuntu, Mint |
| `dionysos-glass-windows-x64-setup.exe` | Windows 10/11 x64 (WebView2) |
| `dionysos-glass-macos-arm64.dmg` | macOS on Apple Silicon (system WebKit) |

> The Windows build is checked on a fresh Windows machine, the macOS build was tried on a real Mac (M6, macOS 27.3).
> They are not signed: expect a SmartScreen warning on Windows and a Gatekeeper warning on macOS.
