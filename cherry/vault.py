"""Encrypted notes: a gocryptfs folder that is only readable while unlocked."""
import subprocess
from pathlib import Path

HOME = Path.home()
STORE = HOME / ".cherry" / "vault"      # encrypted files
NOTES = HOME / "Private Notes"          # readable view while unlocked
MINIMUM = 8


def exists():
    return (STORE / "gocryptfs.conf").exists()


def is_open(mounts="/proc/mounts"):
    wanted = str(NOTES).replace(" ", "\\040")
    with open(mounts) as f:
        return any(line.split()[1] == wanted for line in f)


def run(command, password=None):
    done = subprocess.run(command, input=None if password is None else password + "\n",
                          capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise RuntimeError(done.stderr.strip() or "%s failed" % command[0])


def create(password):
    if len(password) < MINIMUM:
        raise ValueError("Use at least %d characters." % MINIMUM)
    STORE.mkdir(parents=True, exist_ok=True, mode=0o700)
    run(["gocryptfs", "-q", "-init", str(STORE)], password)


def unlock(password):
    NOTES.mkdir(exist_ok=True, mode=0o700)
    run(["gocryptfs", "-q", str(STORE), str(NOTES)], password)


def lock():
    run(["fusermount3", "-u", str(NOTES)])
