"""Download guard: remove execute permission from new downloads and, if ClamAV
has definitions, move flagged files to ~/.cherry/quarantine. A warning layer,
not full antivirus. Nothing is deleted."""
import os
import shutil
import stat
import subprocess

PARTIAL = (".part", ".crdownload", ".tmp", ".partial")


def candidates(folder):
    with os.scandir(folder) as entries:
        return [e.path for e in entries
                if e.is_file(follow_symlinks=False)
                and not e.name.startswith(".") and not e.name.endswith(PARTIAL)]


def strip_exec(path):
    """Return True if the file had execute permission and lost it."""
    mode = stat.S_IMODE(os.lstat(path).st_mode)
    if not mode & 0o111:
        return False
    os.chmod(path, mode & ~0o111)
    return True


def quarantine(path, folder):
    os.makedirs(folder, mode=0o700, exist_ok=True)
    target, n = os.path.join(folder, os.path.basename(path)), 1
    while os.path.exists(target):
        target = os.path.join(folder, "%d-%s" % (n, os.path.basename(path)))
        n += 1
    shutil.move(path, target)
    os.chmod(target, 0o400)
    return target


def flagged(path):
    """True only on a ClamAV detection (exit 1); errors are not detections."""
    if not shutil.which("clamscan"):
        return False
    return subprocess.run(["clamscan", "--no-summary", "--", path],
                          capture_output=True).returncode == 1


def notify(title, body):
    if shutil.which("notify-send"):
        subprocess.run(["notify-send", "-a", "Cherry", title, body])


def run(downloads, store, is_flagged=flagged, tell=notify):
    for path in candidates(downloads):
        name = os.path.basename(path)
        try:
            if strip_exec(path):
                tell("Download not allowed to run yet",
                     "%s came from Downloads. Allow it in its Properties if you trust it." % name)
            seen = path + "\0" + str(os.stat(path).st_mtime_ns)
            if seen not in _scanned(store):
                if is_flagged(path):
                    quarantine(path, os.path.join(store, "quarantine"))
                    tell("A file was quarantined", "%s was moved aside. Nothing was deleted." % name)
                else:
                    _remember(store, seen)
        except OSError as error:
            print("cherry-guard: %s: %s" % (name, error))


def _scanned(store):
    try:
        with open(os.path.join(store, "scanned"), "rb") as f:
            return set(f.read().decode("utf-8", "surrogateescape").split("\n"))
    except OSError:
        return set()


def _remember(store, entry):
    os.makedirs(store, mode=0o700, exist_ok=True)
    with open(os.path.join(store, "scanned"), "ab") as f:
        f.write(entry.encode("utf-8", "surrogateescape") + b"\n")


def main():
    downloads = os.path.expanduser("~/Downloads")
    if os.path.isdir(downloads):
        run(downloads, os.path.expanduser("~/.cherry"))


if __name__ == "__main__":
    main()
