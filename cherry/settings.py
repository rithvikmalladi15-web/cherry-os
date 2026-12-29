"""Welcome app logic with no GTK dependency, so it can be tested anywhere."""
import json
import os

ACCENTS = ("Cherry", "Green", "Blue", "Violet", "Amber")


def config_path():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "cherry", "welcome.json")


def show_at_startup(path=None):
    """True unless the user turned it off. A broken file counts as on."""
    try:
        with open(path or config_path(), encoding="utf-8") as f:
            return json.load(f).get("show_at_startup", True) is not False
    except (OSError, ValueError, AttributeError):
        return True


def set_show_at_startup(value, path=None):
    path = path or config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump({"show_at_startup": bool(value)}, f)
    os.replace(path + ".tmp", path)


def theme_name(accent, dark):
    if accent not in ACCENTS:
        raise ValueError("unknown accent: %s" % accent)
    name = "Cherry-Dark" if dark else "Cherry-Light"
    return name if accent == "Cherry" else "%s-%s" % (name, accent)


def parse_theme(name):
    """Return (accent, dark) for a theme name; Cherry dark if unrecognized."""
    for accent in ACCENTS:
        for dark in (True, False):
            if theme_name(accent, dark) == name:
                return accent, dark
    return "Cherry", True


def theme_commands(accent, dark):
    name = theme_name(accent, dark)
    scheme = "prefer-dark" if dark else "default"
    return [["gsettings", "set", schema, key, value] for schema, key, value in (
        ("org.cinnamon.desktop.interface", "gtk-theme", name),
        ("org.cinnamon.theme", "name", name),
        ("org.cinnamon.desktop.wm.preferences", "theme", name),
        ("org.gnome.desktop.interface", "color-scheme", scheme),
    )]
