"""Ad and tracker blocking through a marked section of /etc/hosts. No GTK.

DNS settings are never touched. Only "block" lines generated here are written,
so a bad list can block names but never redirect them.
"""
import json
import os
import re
import urllib.request

LIST_URL = "https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts"
HOSTS = "/etc/hosts"
STATE_DIR = "/var/lib/cherry"
BEGIN = "# >>> cherry adblock >>>"
END = "# <<< cherry adblock <<<"
MAX_BYTES = 20 * 1024 * 1024
MIN_DOMAINS = 1000
NAME = re.compile(r"^(?=.{4,253}$)([a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?\.)+[a-z][a-z0-9-]*[a-z0-9]$")


def parse_list(text):
    """Domains from a hosts-format list."""
    domains = set()
    for line in text.splitlines():
        parts = line.split("#", 1)[0].split()
        if len(parts) < 2 or parts[0] not in ("0.0.0.0", "127.0.0.1"):
            continue
        for name in parts[1:]:
            name = name.lower()
            if NAME.match(name) and not name.endswith((".local", ".localdomain", ".localhost")):
                domains.add(name)
    return sorted(domains)


def strip_block(hosts):
    """The hosts file without our section. An unfinished section is left alone."""
    lines = hosts.splitlines(True)
    marks = [line.rstrip("\r\n") for line in lines]
    while BEGIN in marks and END in marks[marks.index(BEGIN):]:
        start = marks.index(BEGIN)
        stop = marks.index(END, start)
        del lines[start:stop + 1]
        del marks[start:stop + 1]
    return "".join(lines)


def add_block(hosts, domains):
    base = strip_block(hosts)
    if base and not base.endswith("\n"):
        base += "\n"
    body = "".join("0.0.0.0 %s\n:: %s\n" % (d, d) for d in domains)
    return "%s%s\n%s%s\n" % (base, BEGIN, body, END)


def write_file(path, text):
    temp = path + ".cherry-tmp"
    with open(temp, "w", encoding="utf-8", errors="surrogateescape") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(temp, 0o644)
    os.replace(temp, path)


def read_text(path):
    with open(path, encoding="utf-8", errors="surrogateescape") as handle:
        return handle.read()


def download():
    with urllib.request.urlopen(LIST_URL, timeout=60) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise RuntimeError("The block list is larger than expected.")
    return data.decode("utf-8", "replace")


class Blocker:
    def __init__(self, hosts=HOSTS, state_dir=STATE_DIR, fetch=download):
        self.hosts = hosts
        self.state_file = os.path.join(state_dir, "adblock.json")
        self.cache = os.path.join(state_dir, "adblock.list")
        self.fetch = fetch

    def state(self):
        try:
            value = json.loads(read_text(self.state_file))["state"]
        except (OSError, ValueError, KeyError, TypeError):
            return "off"
        return value if value in ("on", "off", "paused") else "off"

    def _set_state(self, value):
        os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
        write_file(self.state_file, json.dumps({"state": value}))

    def _cached(self):
        try:
            return parse_list(read_text(self.cache))
        except OSError:
            return []

    def update(self):
        """Download a new list. A failed or short download keeps the old one."""
        text = self.fetch()
        if len(parse_list(text)) < MIN_DOMAINS:
            raise RuntimeError("The downloaded block list looks wrong. Nothing was changed.")
        os.makedirs(os.path.dirname(self.cache), exist_ok=True)
        write_file(self.cache, text)

    def _apply(self):
        domains = self._cached()
        if not domains:
            raise RuntimeError("No block list is available. Nothing was changed.")
        write_file(self.hosts, add_block(read_text(self.hosts), domains))
        self._set_state("on")

    def on(self):
        try:
            self.update()
        except (OSError, RuntimeError) as error:
            if not self._cached():
                raise RuntimeError("Could not get the block list: %s" % error)
        self._apply()

    def resume(self):
        """Put blocking back after a pause. Does nothing if not paused."""
        if self.state() == "paused" and self._cached():
            self._apply()

    def _remove(self, state):
        text = read_text(self.hosts)
        clean = strip_block(text)
        if clean != text:
            write_file(self.hosts, clean)
        self._set_state(state)

    def pause(self):
        if self.state() == "on":
            self._remove("paused")

    def off(self):
        self._remove("off")
