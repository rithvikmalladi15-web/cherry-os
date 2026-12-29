"""What each Flatpak app may reach, and switches to take it away."""
import configparser
import subprocess

# title, section key, value that grants it, override flag that removes it
CHECKS = (
    ("Internet", "shared", "network", "--unshare=network"),
    ("Home folder", "filesystems", "home", "--nofilesystem=home"),
    ("All files", "filesystems", "host", "--nofilesystem=host"),
    ("All devices", "devices", "all", "--nodevice=all"),
)


def flatpak(*args):
    return subprocess.run(["flatpak", *args], capture_output=True, text=True,
                          check=True, timeout=30).stdout


def apps():
    found = []
    for line in flatpak("list", "--app", "--columns=application,name").splitlines():
        ident, _, name = line.partition("\t")
        if ident:
            found.append((ident, name or ident))
    return found


def granted(text):
    """Parse `flatpak info --show-permissions` into [(title, flag)]."""
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    parser.read_string(text)
    result = []
    for title, key, value, flag in CHECKS:
        listed = parser.get("Context", key, fallback="").split(";")
        if any(item.split(":")[0] == value for item in listed):
            result.append((title, flag))
    return result


def permissions(ident):
    return granted(flatpak("info", "--show-permissions", ident))


def remove(ident, flag):
    flatpak("override", "--user", flag, ident)


def reset(ident):
    flatpak("override", "--user", "--reset", ident)
