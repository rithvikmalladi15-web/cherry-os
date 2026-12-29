#!/bin/sh
# Run by Calamares from the live system; $1 is the mounted target.
set -e
target=$1
[ -n "$target" ] && [ "$target" != / ] && [ -f "$target/etc/default/grub" ] || exit 1

if [ "$(findmnt -no SOURCE --target "$target" | cut -c1-16)" = /dev/mapper/luks ]; then
    mkdir -p "$target/etc/initramfs-tools/conf.d"
    echo "UMASK=0077" > "$target/etc/initramfs-tools/conf.d/initramfs-permissions"
fi

# Dual boot: let GRUB list other systems.
echo "GRUB_DISABLE_OS_PROBER=false" >> "$target/etc/default/grub"

cat > "$target/etc/apt/sources.list" <<'LIST'
deb http://deb.debian.org/debian trixie main contrib non-free non-free-firmware
deb http://deb.debian.org/debian trixie-updates main contrib non-free non-free-firmware
deb http://security.debian.org/debian-security trixie-security main contrib non-free non-free-firmware
LIST
rm -f "$target/usr/share/applications/cherry-install.desktop"
