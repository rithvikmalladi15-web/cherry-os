"""Build-time only: set the default options of Cinnamon's panel applets."""
import json
from pathlib import Path

APPLETS = Path("/usr/share/cinnamon/applets")
DEFAULTS = {
    "menu": {"menu-custom": True, "menu-icon": "cherry", "menu-label": "Menu"},
    "calendar": {"use-custom-format": True, "custom-format": "%H:%M%n%a %e %b"},
    "panel-launchers": {"launcherList": [
        "nemo.desktop", "firefox-esr.desktop", "org.gnome.Terminal.desktop",
        "org.gnome.Software.desktop", "cherry-control.desktop"]},
    "workspace-switcher": {"display-type": "buttons"},
    "grouped-window-list": {"pinned-apps": []},
}


def apply(root=APPLETS):
    for name, values in DEFAULTS.items():
        path = root / (name + "@cinnamon.org") / "settings-schema.json"
        schema = json.loads(path.read_text())
        for key, value in values.items():
            if key in schema:
                schema[key]["default"] = value
            else:
                print("cherry: %s has no option %s" % (name, key))
        path.write_text(json.dumps(schema, indent=2))


if __name__ == "__main__":
    apply()
