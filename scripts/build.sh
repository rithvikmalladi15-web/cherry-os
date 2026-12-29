#!/bin/sh
# Build the ISO. Needs Debian 13 on x86-64, run as root:
#   apt install live-build git python3 pysassc
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT="$ROOT/build"
MINT_TAG=2.4.9

[ "$(id -u)" = 0 ] || { echo "run as root" >&2; exit 1; }
for tool in lb git python3 pysassc; do
    command -v "$tool" >/dev/null || { echo "missing tool: $tool" >&2; exit 1; }
done

rm -rf "$OUT"
mkdir -p "$OUT"
cp -R "$ROOT/iso/." "$OUT/iso"
inc="$OUT/iso/config/includes.chroot"

git clone --depth 1 --branch "$MINT_TAG" https://github.com/linuxmint/mint-themes "$OUT/mint-themes"
(cd "$OUT/mint-themes" && python3 generate-themes.py)
mkdir -p "$inc/usr/share/themes" "$inc/usr/share/doc/cherry-theme"
python3 "$ROOT/scripts/build_theme.py" "$OUT/mint-themes" "$inc/usr/share/themes"
cp "$OUT/mint-themes/debian/copyright" "$ROOT/LICENSE" "$inc/usr/share/doc/cherry-theme/"

mkdir -p "$inc/usr/lib/cherry"
install -m 644 "$ROOT"/cherry/*.py "$inc/usr/lib/cherry/"
rm -rf "$inc/usr/lib/cherry/packs"
cp -R "$ROOT/packs" "$inc/usr/lib/cherry/packs"
chmod 755 "$OUT/iso/auto/config" "$inc"/usr/bin/cherry* "$OUT"/iso/config/hooks/normal/*.hook.chroot

cd "$OUT/iso"
lb config
lb build
ls -lh ./*.iso
sha256sum ./*.iso > SHA256SUMS
