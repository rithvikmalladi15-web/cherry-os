"""Auto-tiling: one main window on the left, the rest stacked on the right."""
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

GAP = 8
PID = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "cherry-tile.pid"


def layout(count, x, y, width, height):
    if count < 2:
        return [(x + GAP, y + GAP, width - 2 * GAP, height - 2 * GAP)] * count
    half = width // 2
    each = (height - GAP) // (count - 1)
    found = [(x + GAP, y + GAP, half - GAP * 3 // 2, height - 2 * GAP)]
    for i in range(count - 1):
        found.append((x + half + GAP // 2, y + GAP + i * each,
                      width - half - GAP * 3 // 2, each - GAP))
    return found


def run(*args):
    return subprocess.run(args, capture_output=True, text=True).stdout


def windows():
    """(window ids on this workspace, its work area)."""
    for line in run("wmctrl", "-d").splitlines():
        if line.split()[1] == "*":
            desk = line.split()[0]
            area = [int(n) for n in re.search(r"WA: (\d+),(\d+) (\d+)x(\d+)", line).groups()]
            break
    else:
        return [], None
    ids = []
    for line in run("wmctrl", "-l").splitlines():
        wid, where = line.split()[:2]
        if where == desk and "_NET_WM_WINDOW_TYPE_NORMAL" in run("xprop", "-id", wid,
                                                              "_NET_WM_WINDOW_TYPE"):
            ids.append(wid)
    return ids, area


def tile():
    ids, area = windows()
    for wid, (x, y, width, height) in zip(ids, layout(len(ids), *area) if area else []):
        run("wmctrl", "-i", "-r", wid, "-b", "remove,maximized_vert,maximized_horz")
        run("wmctrl", "-i", "-r", wid, "-e", "0,%d,%d,%d,%d" % (x, y, width, height))


def running():
    try:
        pid = int(PID.read_text())
        if b"tile.py" in Path("/proc/%d/cmdline" % pid).read_bytes():
            return pid
    except (OSError, ValueError):
        pass
    return None


def watch():
    PID.write_text(str(os.getpid()))
    before = None
    while True:
        ids, _ = windows()
        if ids != before:
            tile()
            before = ids
        time.sleep(1)


def set_auto(on):
    pid = running()
    if on and not pid:
        subprocess.Popen([sys.executable, __file__, "watch"], start_new_session=True)
    elif not on and pid:
        os.kill(pid, signal.SIGTERM)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "once"
    if what == "watch":
        watch()
    elif what in ("on", "off"):
        set_auto(what == "on")
    else:
        tile()
