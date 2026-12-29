# Cherry OS: Build Plan v3 (Linux From Scratch)

> 2026-12-29: 1.0 is now built on Debian 13 (`iso/`), not from scratch. The Linux From Scratch plan below is paused.

**Calm, private, quiet by default. A Linux desktop that asks before it acts and can always be undone.**

Decided 2026-12-29: Cherry is built from source following Linux From Scratch, not from Debian. Mint code may be reused where its license allows. Keep license notices; never use the Mint name or logo.

## 1. Design rules

1. **Quiet:** no startup sounds, bings, nags or preinstalled bloat.
2. **Undoable:** every system change (update, pack, mode, preset) can be rolled back.
3. **Private:** no telemetry. Nothing leaves the machine unless you turn it on.
4. **Opt-in:** extras are packs, and every pack can be cleanly removed.
5. **Follow the book:** base system as LFS/BLFS build it. Cherry writes recipes, settings and tools, not a kernel.

## 2. Base

| Area | Choice |
|---|---|
| Books | LFS 13.1 and BLFS 13.1, systemd editions |
| Kernel | 7.1.8 as in the book; `cgroups` v2, namespaces, seccomp, an LSM, btrfs, DRM/KMS, nftables, IA32 emulation |
| Packages | `pacman` with our own recipes and binary repo (LFS has no package manager) |
| Desktop | Cinnamon, built by us (not in BLFS) |
| Graphics and audio | Xorg, Mesa + Vulkan, ALSA + PipeWire |
| Apps | Flatpak (not in BLFS; we add it) for browsers, Steam and other large apps |
| Filesystem | Btrfs with snapshots |
| Target | 64-bit Intel/AMD |

Flatpak brings its own 32-bit libraries for Steam, so the multilib variant (MLFS) is not needed.

## 3. Features

### Desktop
- One bottom panel: Cherry menu and pinned apps left; windows and workspaces center; Control Center, tray and clock right.
- Dark slate with cherry accents, light mode, color tokens. Silent alerts. Optional auto-tiling.
- Layout switcher (bar, dock, coder), optional silent mod packs, night light, per-monitor scaling, per-app volume.
- Archives, media, documents and AppImages work out of the box.

### Packs and browser
- Packs chosen at setup or first boot: Gaming, Local AI, Coding, Privacy and Security, Media.
- Browser picker with privacy-friendly settings.
- Ad and tracker blocking with a pause toggle. Email aliases. `gocryptfs` notes.

### Control and customization
- RAM, CPU and bandwidth limits, heavy-app finder, context workspaces.
- `~/.config/cherry/`: `config.toml`, hooks (`on-game-start`, `on-game-exit`, `on-mode-change`), `plugins/`, `presets/`.
- Local AI: `ollama` or `llama.cpp` on `127.0.0.1`, VRAM check, CPU fallback, no weights in the ISO.

### Safety
- Downloads scanned, execute permission removed, flagged files moved to `~/.cherry/quarantine/`. Warning before unverified programs run.
- App permissions view. Snapshot before major updates.

The scan is a warning layer, not full antivirus. Permissions can be enforced for Flatpak apps only.

### Added (needed, not in the list above)
- Installer with disk encryption and dual-boot warning.
- Boot-menu rollback and live USB recovery.
- Personal backups to an external drive.
- Security updates: watch LFS/BLFS advisories, rebuild, publish to the Cherry repo. **Nobody else does this for us.**
- Signed packages and ISO checksums.
- Firewall on, incoming blocked.
- Drivers and firmware, `fwupd`, CPU microcode, Wi-Fi, Bluetooth, printing.
- Laptop power, sleep and touchpad.
- Accessibility and languages.
- zram and an out-of-memory guard.
- `cherry doctor`.

### Rules for Cherry's own code
Plugins and hooks run as your user, never root. Admin actions go through one polkit helper with a fixed list. Imported presets cannot carry code. A broken config falls back to defaults. Quarantined files are never auto-deleted.

## 4. Known limits

- **Secure Boot:** a from-scratch distro has no Microsoft-signed bootloader. Users turn it off or enroll Cherry's key.
- **Updates:** skipping them leaves known holes open.
- **Time:** months of part-time work.

## 5. Build machine

Builds need x86-64 Linux, at least 4 cores, 8 GB RAM and 30 GB disk: GitHub Actions or a spare PC. A full build takes hours, so it runs in stages that save their output and resume.

## 6. Roadmap

| Stage | Build | Exit test |
|---|---|---|
| 1 Toolchain | Sources verified by checksum; cross-toolchain and temporary tools (LFS ch. 5 to 7) | Book's sanity checks pass |
| 2 Base | LFS ch. 8 to 10: system, kernel, bootloader | Boots to a login prompt in a VM |
| 3 Packages | `pacman`, recipes, binary repo; base rebuilt as packages | Install, remove and upgrade a package |
| 4 Graphics | Xorg, Mesa, PipeWire, NetworkManager, GTK | A window, sound and network work |
| 5 Desktop | Cinnamon, LightDM, Cherry theme and panel | Desktop appears on a real PC |
| 6 Install and recover | Installer, encryption, snapshots, updates, backups | Break an update and roll back |
| 7 Cherry features | Welcome, Control Center, packs, modes, guard | Packs remove cleanly |
| 8 Release | Accessibility, hardware testing, signed ISO, docs | A new user installs it unaided |

Package recipes come in at stage 3 so that everything after it can be updated.

## 7. Carried over from the Debian prototype

The theme recolor script, default settings, Welcome app and design boards are reused at stages 5 and 7. The `iso/` live-build folder is retired once stage 2 boots.
