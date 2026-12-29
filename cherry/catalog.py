"""Packs and browsers: the data, and the exact commands they turn into. No GTK."""
import json
import os
import platform
import re
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FLATHUB_REPO = "https://dl.flathub.org/repo/flathub.flatpakrepo"
APT_NAME = re.compile(r"^[a-z0-9][a-z0-9+.-]+$")
APP_ID = re.compile(r"^[A-Za-z][\w-]*(\.[\w-]+){2,}$")

# id, name, source ("debian" or "flathub"), package or app id, note
BROWSERS = (
    ("firefox-esr", "Firefox ESR", "debian", "firefox-esr", "Long-term release"),
    ("chromium", "Chromium", "debian", "chromium", "Open base of Chrome"),
    ("epiphany", "Web (Epiphany)", "debian", "epiphany-browser", "Small and simple"),
    ("falkon", "Falkon", "debian", "falkon", "Light"),
    ("firefox", "Firefox", "flathub", "org.mozilla.firefox", "Latest release"),
    ("librewolf", "LibreWolf", "flathub", "io.gitlab.librewolf-community", "Firefox, stricter privacy"),
    ("brave", "Brave", "flathub", "com.brave.Browser", "Blocks ads itself"),
)


def browser(ident):
    for entry in BROWSERS:
        if entry[0] == ident:
            return entry
    raise ValueError("unknown browser: %s" % ident)


def arch():
    return {"x86_64": "amd64", "aarch64": "arm64"}.get(platform.machine(), platform.machine())


def pack_dir():
    for path in (os.path.join(HERE, "packs"), os.path.join(HERE, os.pardir, "packs")):
        if os.path.isdir(path):
            return path
    return os.path.join(HERE, "packs")


def load_packs(directory=None, machine=None):
    """Return {id: pack} for this architecture. Invalid files are skipped."""
    directory = directory or pack_dir()
    machine = machine or arch()
    packs = {}
    try:
        names = sorted(os.listdir(directory))
    except OSError:
        return packs
    for name in names:
        if not name.endswith(".json"):
            continue
        try:
            with open(os.path.join(directory, name), encoding="utf-8") as handle:
                data = json.load(handle)
            apt = [p for p in data["apt"]]
            flatpak = [f for f in data["flatpak"] if machine in f.get("arch", [machine])]
            if not all(APT_NAME.match(p) for p in apt):
                raise ValueError("bad package name")
            if not all(APP_ID.match(f["id"]) for f in flatpak):
                raise ValueError("bad app id")
            packs[name[:-5]] = {"name": data["name"], "summary": data["summary"],
                                "apt": apt, "flatpak": flatpak}
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return packs


def apt_installed(package):
    try:
        result = subprocess.run(["dpkg-query", "-W", "-f=${db:Status-Status}", package],
                                capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.stdout.strip() == "installed"


def flatpak_installed(app):
    if not shutil.which("flatpak"):
        return False
    try:
        return subprocess.run(["flatpak", "info", app], capture_output=True,
                              timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def flatpak_install_commands(apps):
    """Per-user install, so no administrator rights are needed."""
    if not apps:
        return []
    commands = [["flatpak", "remote-add", "--user", "--if-not-exists", "flathub", FLATHUB_REPO]]
    for app in apps:
        commands.append(["flatpak", "install", "--user", "--noninteractive", "flathub", app["id"]])
        for key, value in sorted(app.get("env", {}).items()):
            commands.append(["flatpak", "override", "--user",
                             "--env=%s=%s" % (key, value), app["id"]])
    return commands


def state_file():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "cherry", "pack-apps.json")


def read_json(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=1)
    os.replace(path + ".tmp", path)


def run(command):
    """Run one command; raise RuntimeError with a short reason if it fails."""
    try:
        result = subprocess.run(command, capture_output=True, text=True)
    except OSError as error:
        raise RuntimeError("%s: %s" % (command[0], error))
    if result.returncode:
        if command[0] == "pkexec" and result.returncode in (126, 127):
            raise RuntimeError("Permission was not given.")
        lines = (result.stderr or result.stdout).strip().splitlines()
        raise RuntimeError("\n".join(lines[-4:]) or "%s failed" % command[0])


def install_pack(ident):
    pack = load_packs()[ident]
    state = read_json(state_file())
    new = [f for f in pack["flatpak"] if not flatpak_installed(f["id"])]
    if pack["apt"]:
        run(["pkexec", "/usr/bin/cherry-admin", "pack-install", ident])
    # Record before installing, so a half-finished install can still be removed.
    state[ident] = sorted(set(state.get(ident, [])) | {f["id"] for f in new})
    write_json(state_file(), state)
    for command in flatpak_install_commands(pack["flatpak"]):
        run(command)


def remove_pack(ident):
    state = read_json(state_file())
    if load_packs()[ident]["apt"]:
        run(["pkexec", "/usr/bin/cherry-admin", "pack-remove", ident])
    for app in state.get(ident, []):
        if APP_ID.match(app) and flatpak_installed(app):
            run(["flatpak", "uninstall", "--user", "--noninteractive", app])
    state.pop(ident, None)
    write_json(state_file(), state)


def pack_installed(pack):
    return (all(apt_installed(p) for p in pack["apt"])
            and all(flatpak_installed(f["id"]) for f in pack["flatpak"]))


def install_browser(ident):
    _, _, source, target, _ = browser(ident)
    if source == "debian":
        run(["pkexec", "/usr/bin/cherry-admin", "browser-install", ident])
    else:
        for command in flatpak_install_commands([{"id": target}]):
            run(command)


def browser_installed(ident):
    _, _, source, target, _ = browser(ident)
    return apt_installed(target) if source == "debian" else flatpak_installed(target)
