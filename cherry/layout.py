"""Panel layouts, set with gsettings. Your previous settings are saved first. No GTK."""
import ast
import os
import subprocess

import catalog

PANEL = "org.cinnamon"
KEYS = (
    (PANEL, "panels-enabled"),
    (PANEL, "panels-height"),
    (PANEL, "panels-autohide"),
    (PANEL, "enabled-applets"),
    (PANEL, "next-applet-id"),
    ("org.cinnamon.desktop.wm.preferences", "num-workspaces"),
)
LAYOUTS = (
    ("bar", "Bar", "Full-width panel at the bottom, menu on the left."),
    ("dock", "Dock", "Taller bottom panel with centred apps that hides behind windows."),
    ("coder", "Coder", "Thin top panel with four workspaces and a switcher."),
)
MAIN = ("menu@cherry", "menu@cinnamon.org", "separator@cinnamon.org", "grouped-window-list@cinnamon.org")
SWITCHER = "workspace-switcher@cinnamon.org"


def parse_list(text):
    text = text.strip()
    if text.startswith("@as "):
        text = text[4:]
    return [str(item) for item in ast.literal_eval(text)]


def arrange(applets, zone, next_id, switcher):
    """Put the menu and window list in `zone`; add or drop our workspace switcher."""
    items = [a.split(":") for a in applets]
    items = [a for a in items if len(a) >= 4]
    main = [a for a in items if a[0] == "panel1" and a[3] in MAIN]
    main.sort(key=lambda a: MAIN.index(a[3]))
    others = [a for a in items if a not in main]
    for order, item in enumerate(main):
        item[1], item[2] = zone, str(order)
    have = any(a[3] == SWITCHER for a in others)
    if switcher and not have:
        entry = ["panel1", zone, str(len(main)), SWITCHER]
        entry.append(str(next_id))
        main.append(entry)
        next_id += 1
    return [":".join(a) for a in main + others], next_id


def settings_for(name, current):
    """current and the result map (schema, key) to gsettings value text."""
    if name not in [entry[0] for entry in LAYOUTS]:
        raise ValueError("unknown layout: %s" % name)
    position, height, hide, zone, spaces = {
        "bar": ("bottom", 40, "false", "left", None),
        "dock": ("bottom", 52, "intel", "center", None),
        "coder": ("top", 28, "false", "left", 4),
    }[name]
    applets, next_id = arrange(parse_list(current[(PANEL, "enabled-applets")]), zone,
                               int(current[(PANEL, "next-applet-id")]), name == "coder")
    result = {
        (PANEL, "panels-enabled"): str(["1:0:%s" % position]),
        (PANEL, "panels-height"): str(["1:%d" % height]),
        (PANEL, "panels-autohide"): str(["1:%s" % hide]),
        (PANEL, "enabled-applets"): str(applets),
        (PANEL, "next-applet-id"): str(next_id),
    }
    if spaces:
        key = ("org.cinnamon.desktop.wm.preferences", "num-workspaces")
        result[key] = str(spaces)
    return result


def gsettings(*arguments):
    try:
        return subprocess.run(["gsettings"] + list(arguments), capture_output=True,
                              text=True, check=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError) as error:
        raise RuntimeError("Could not change the panel settings: %s" % error)


def backup_file():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "cherry", "layout-backup.json")


def has_backup():
    return bool(catalog.read_json(backup_file()))


def apply(name, call=gsettings):
    current = {key: call("get", *key) for key in KEYS}
    saved = catalog.read_json(backup_file())
    if not saved:
        saved = {" ".join(key): value for key, value in current.items()}
        catalog.write_json(backup_file(), saved)
    original = {key: saved.get(" ".join(key), current[key]) for key in KEYS}
    # Anything this layout does not set goes back to the saved original.
    wanted = dict(original)
    wanted.update(settings_for(name, current))
    applets = (PANEL, "enabled-applets")
    if name != "coder" and SWITCHER not in original[applets]:
        wanted[applets] = str([a for a in parse_list(wanted[applets]) if SWITCHER not in a])
    for key in KEYS:
        if wanted[key] != current[key]:
            call("set", key[0], key[1], wanted[key])


def restore(call=gsettings):
    saved = catalog.read_json(backup_file())
    for key in KEYS:
        if " ".join(key) in saved:
            call("set", key[0], key[1], saved[" ".join(key)])
    if saved:
        os.remove(backup_file())
