"""Btrfs snapshots before major updates, and rollback. Needs root.

Only the root subvolume (@) is covered; /home is never touched. Snapshots live
in a top-level @cherry-snapshots subvolume. Anything unexpected means "no
snapshot" with a reason, never a guess."""
import argparse
import contextlib
import os
import re
import subprocess
import sys
import tempfile
import time

STORE = "@cherry-snapshots"
KEEP = 5
RECENT = 600
MAJOR = re.compile(r"^(linux-image-|systemd$|libc6$|grub-|cinnamon|initramfs-tools|"
                   r"libgl1-mesa-dri$|xserver-xorg-core$|cryptsetup|btrfs-progs$)")
NAME = re.compile(r"^\d{8}-\d{6}$")


class Unsupported(Exception):
    pass


def sh(*command):
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()


def is_major(debs):
    names = [os.path.basename(d).split("_")[0] for d in debs if d.endswith(".deb")]
    return len(names) >= 30 or any(MAJOR.match(n) for n in names)


def check_root(fstype, options):
    if fstype != "btrfs":
        raise Unsupported("the system disk is %s, not Btrfs" % (fstype or "unknown"))
    if "subvol=/@" not in options.split(","):
        raise Unsupported("the Btrfs layout is not Cherry's (root is not the @ subvolume)")


def root_device(run=sh):
    try:
        check_root(run("findmnt", "-no", "FSTYPE", "/"), run("findmnt", "-no", "OPTIONS", "/"))
        return run("findmnt", "-nvo", "SOURCE", "/")
    except (OSError, subprocess.CalledProcessError) as error:
        raise Unsupported("could not read the disk layout: %s" % error)


@contextlib.contextmanager
def top_level(device):
    path = tempfile.mkdtemp(prefix="cherry-btrfs-")
    try:
        sh("mount", "-o", "subvolid=5", device, path)
        try:
            yield path
        finally:
            sh("umount", path)
    finally:
        os.rmdir(path)


def names(top):
    store = os.path.join(top, STORE)
    return sorted(n for n in os.listdir(store) if NAME.match(n)) if os.path.isdir(store) else []


def create(top, now=None, run=sh):
    store = os.path.join(top, STORE)
    if not os.path.isdir(store):
        run("btrfs", "subvolume", "create", store)
    name = time.strftime("%Y%m%d-%H%M%S", time.localtime(now))
    run("btrfs", "subvolume", "snapshot", "-r", os.path.join(top, "@"), os.path.join(store, name))
    for old in names(top)[:-KEEP]:
        run("btrfs", "subvolume", "delete", os.path.join(store, old))
    return name


def recent(existing, now):
    if not existing:
        return False
    return now - time.mktime(time.strptime(existing[-1], "%Y%m%d-%H%M%S")) < RECENT


def rollback(top, name, now=None, run=sh):
    """Swap @ for a writable copy of the snapshot. The old @ is kept."""
    source = os.path.join(top, STORE, name)
    if not NAME.match(name) or not os.path.isdir(source):
        raise Unsupported("no snapshot named %s" % name)
    root = os.path.join(top, "@")
    old = os.path.join(top, "@before-rollback-" + time.strftime("%Y%m%d-%H%M%S", time.localtime(now)))
    os.rename(root, old)
    try:
        run("btrfs", "subvolume", "snapshot", source, root)
    except BaseException:
        os.rename(old, root)
        raise
    return old


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cherry-snapshot")
    parser.add_argument("action", choices=("create", "list", "rollback", "apt-hook"))
    parser.add_argument("name", nargs="?")
    parser.add_argument("--device", help="Btrfs device, for rollback from a live USB")
    args = parser.parse_args(argv)
    if args.action == "apt-hook" and not is_major(sys.stdin.read().split()):
        return 0
    try:
        if os.geteuid() != 0:
            raise Unsupported("run this with sudo")
        with top_level(args.device or root_device()) as top:
            if args.action == "list":
                print("\n".join(names(top)) or "No snapshots yet.")
            elif args.action == "rollback":
                if not args.name:
                    raise Unsupported("say which snapshot (see: cherry-snapshot list)")
                if input("Restore system to %s? /home is not changed. [y/N] " % args.name).lower() != "y":
                    return 1
                old = rollback(top, args.name)
                print("Done. Restart now. The previous system is kept as %s." % os.path.basename(old))
            elif args.action == "apt-hook" and recent(names(top), time.time()):
                pass
            else:
                print("cherry-snapshot: made snapshot %s" % create(top))
    except (Unsupported, OSError, subprocess.CalledProcessError) as error:
        print("cherry-snapshot: no snapshot or rollback was made: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
