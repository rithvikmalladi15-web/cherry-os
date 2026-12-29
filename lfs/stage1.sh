#!/bin/bash
# LFS chapters 2-7: cross-toolchain and temporary tools. Run as root on a
# throwaway x86-64 Linux machine; it changes /bin/sh and creates an lfs user.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
export LFS=/mnt/lfs
URL=https://www.linuxfromscratch.org/lfs/view/13.1-systemd

[ "$(id -u)" = 0 ] && [ "$(uname -m)" = x86_64 ] || { echo "needs root on x86-64" >&2; exit 1; }
ln -sf bash /bin/sh

# Chapter 3: sources, checked against the book's checksums
mkdir -p "$LFS/sources"
chmod a+wt "$LFS/sources"
cd "$LFS/sources"
wget -nv "$URL/wget-list-systemd" "$URL/md5sums"
wget -nv --tries=5 --input-file=wget-list-systemd --continue
md5sum -c md5sums

# Chapter 4: layout and build user
mkdir -p "$LFS"/{etc,var,lib64,tools} "$LFS"/usr/{bin,lib,sbin}
for i in bin lib sbin; do ln -s "usr/$i" "$LFS/$i"; done
id lfs >/dev/null 2>&1 || useradd -s /bin/bash -m lfs
chown -R lfs "$LFS"/{usr,var,etc,lib64,tools,sources}

python3 "$HERE/book.py" /tmp/cherry "$LFS/sources"
chmod -R a+rX /tmp/cherry
[ ! -e /etc/bash.bashrc ] || mv /etc/bash.bashrc /etc/bash.bashrc.cherry-off

# Chapters 5 and 6, with the book's clean environment
su lfs -s /bin/bash -c "env -i HOME=/home/lfs TERM=dumb LFS=$LFS LC_ALL=POSIX \
    LFS_TGT=x86_64-lfs-linux-gnu PATH=$LFS/tools/bin:/usr/bin CONFIG_SITE=$LFS/usr/share/config.site \
    MAKEFLAGS=-j$(nproc) bash -c 'set +h; umask 022; bash /tmp/cherry/ch5-6.sh'"

# Chapter 7: hand the tree to root, mount virtual filesystems, chroot
chown --from lfs -R root:root "$LFS"/{usr,var,etc,tools,lib64,sources}
mkdir -p "$LFS"/{dev,proc,sys,run}
cleanup() { umount -R "$LFS"/dev "$LFS"/proc "$LFS"/sys "$LFS"/run 2>/dev/null || true; }
trap cleanup EXIT
mount --bind /dev "$LFS/dev"
mount -t devpts devpts -o gid=5,mode=0620 "$LFS/dev/pts"
mount -t proc proc "$LFS/proc"
mount -t sysfs sysfs "$LFS/sys"
mount -t tmpfs tmpfs "$LFS/run"
[ ! -h "$LFS/dev/shm" ] || install -d -m 1777 "$LFS$(realpath /dev/shm)"
[ -h "$LFS/dev/shm" ] || mount -t tmpfs -o nosuid,nodev tmpfs "$LFS/dev/shm"

cp /tmp/cherry/ch7.sh "$LFS/sources/ch7.sh"
chroot "$LFS" /usr/bin/env -i HOME=/root TERM=dumb PATH=/usr/bin:/usr/sbin \
    MAKEFLAGS="-j$(nproc)" TESTSUITEFLAGS="-j$(nproc)" /bin/bash /sources/ch7.sh

rm -rf "$LFS"/usr/share/{info,man,doc}/* "$LFS"/tools
find "$LFS"/usr/{lib,libexec} -name '*.la' -delete
cleanup
tar -C "$LFS" --exclude=./sources -cf - . | zstd -T0 -10 -o "$HERE/stage1.tar.zst"
echo "stage 1 done"
