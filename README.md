# Cherry OS

**A calm, private, quiet Linux desktop.** Built on Debian 13 and Cinnamon.

![The Cherry desktop: a red C on slate, with one bottom panel](docs/images/desktop.jpg)

## What makes Cherry different

Most desktops make you turn things off after installing. Cherry starts quiet and lets you turn things on.

| | Cherry OS |
|---|---|
| **Quiet by default** | One panel, soft sounds, Do Not Disturb and a focus timer. No ads and no account to sign in to. |
| **Safety switches in one place** | Firewall on from the first boot. New downloads are held back from running. Ad and tracker blocking is one switch. |
| **Install only what you want** | Gaming, Dev, Media, Privacy, Local AI and Mods are optional packs, not preinstalled. |
| **AI stays on your computer** | The Local AI pack listens on this machine only. No models are bundled; you pick them. |
| **Private tools built in** | Encrypted notes, email aliases that show who leaked your address, and an app permissions viewer. |
| **You stay in control** | Heavy-app finder that asks before closing anything, memory, CPU and bandwidth limits, and a space cleaner. |

### A menu you can read

Search, favorites and categories for Gaming, Security, Privacy, Office and Local AI.

![The Cherry menu](docs/images/menu.jpg)

### Control Center

Performance mode, firewall, download quarantine, ad blocking, volume, night light, auto-tiling and every Cherry tool, one click from the panel.

![Control Center](docs/images/control.jpg)

### A friendly first boot

![The Welcome window](docs/images/welcome.jpg)

## Also included

- Three panel layouts: Bar, Dock and Coder
- Firefox ESR, plus a browser picker for others
- LibreOffice, a video player, document and image viewers, archive tools
- Flatpak apps through the Software store
- Btrfs snapshots before major updates, on Btrfs installs
- Your own `config.toml`, hooks, presets and plugins in `~/.config/cherry`
- `cherry doctor` health check

## Try it

This is an **early beta**. It has had little testing, so keep backups and expect bugs.

Get it from [Releases](https://github.com/rithvikmalladi15-web/cherry-os/releases). The screenshots above are from the current source, which can be newer than the latest release.

**Apple Silicon Mac:** install UTM, download `Cherry-mac.zip`, unzip it, double-click `Cherry OS.utm`, press play.

**PC (64-bit Intel or AMD):** write `Cherry-pc-amd64.iso` to a USB stick with Rufus or balenaEtcher and boot from it. Not yet tested on real PC hardware.

Both start as a live system: changes are lost on shutdown unless you install it.

## Build it yourself

    sudo apt install live-build git python3 pysassc
    sudo sh scripts/build.sh      # Debian 13 x86-64; ISO lands in build/iso/

Tests: `python3 -m unittest discover -s tests`. Plan: [docs/PLAN.md](docs/PLAN.md).

Built on Debian 13 and Cinnamon. Each package keeps its own license.
