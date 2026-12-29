"""Find your heavy programs and ask before closing any. Only ever asks them to
quit (SIGTERM); never force-kills."""
import os
import shutil
import signal
import subprocess
import sys
import time

import userconfig

# Closing these would break the session.
KEEP = ("cinnamon", "Xorg", "systemd", "lightdm", "dbus", "pipewire", "wireplumber",
        "nemo-desktop", "csd-", "python3", "gnome-keyring", "at-spi")


def stat_of(pid, proc="/proc"):
    """(name, cpu ticks, start time, rss pages)"""
    with open("%s/%d/stat" % (proc, pid)) as f:
        text = f.read()
    name = text[text.index("(") + 1:text.rindex(")")]
    fields = text[text.rindex(")") + 2:].split()
    return name, int(fields[11]) + int(fields[12]), int(fields[19]), int(fields[21])


def snapshot(proc="/proc"):
    found = {}
    for entry in os.listdir(proc):
        if entry.isdigit() and int(entry) != os.getpid():
            try:
                if os.stat("%s/%s" % (proc, entry)).st_uid == os.getuid():
                    found[int(entry)] = stat_of(int(entry), proc)
            except (OSError, ValueError):
                pass
    return found


def heavy(before, after, seconds, memory_mb, cpu, page=4096, hertz=100):
    """Group by program name; return [(name, mb, cpu%, [(pid, start)])]."""
    groups = {}
    for pid, (name, ticks, start, rss) in after.items():
        if name.startswith(KEEP):
            continue
        old = before.get(pid)
        used = ticks - old[1] if old and old[2] == start else 0
        group = groups.setdefault(name, [0, 0.0, []])
        group[0] += rss * page / 1048576
        group[1] += 100.0 * used / hertz / seconds
        group[2].append((pid, start))
    found = [(n, int(g[0]), int(g[1]), g[2]) for n, g in groups.items()
             if g[0] >= memory_mb or g[1] >= cpu]
    return sorted(found, key=lambda item: -item[1])


def close(processes, proc="/proc", kill=os.kill):
    for pid, start in processes:
        try:
            if stat_of(pid, proc)[2] == start:  # same process, not a reused number
                kill(pid, signal.SIGTERM)
        except (OSError, ValueError):
            pass


def ask(text):
    if shutil.which("zenity") and os.environ.get("DISPLAY"):
        return subprocess.run(["zenity", "--question", "--no-markup", "--default-cancel",
                               "--title=Cherry", "--text=" + text]).returncode == 0
    try:
        return input(text + " [y/N] ").strip().lower() == "y"
    except EOFError:
        return False


def main():
    limits = userconfig.load()["heavy"]
    before = snapshot()
    time.sleep(1)
    found = heavy(before, snapshot(), 1, limits["memory_mb"], limits["cpu"],
                  os.sysconf("SC_PAGE_SIZE"), os.sysconf("SC_CLK_TCK"))
    if not found:
        print("Nothing heavy is running.")
    for name, mb, cpu, processes in found:
        if ask("%s is using about %d MB of memory and %d%% CPU. Close it? "
               "Unsaved work may be lost." % (name, mb, cpu)):
            close(processes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
