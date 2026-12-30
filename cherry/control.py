"""Cherry Control Center: quick switches. A switch only appears if it can work."""
import shutil
import subprocess

import doctor
import tile

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, Gtk  # noqa: E402

SWITCHES = (
    ("Do not disturb", "org.cinnamon.desktop.notifications", "display-notifications", True),
    ("Night light", "org.cinnamon.settings-daemon.plugins.color", "night-light-enabled", False),
    ("Animations", "org.cinnamon", "desktop-effects", False),
)


def has_key(schema, key):
    found = Gio.SettingsSchemaSource.get_default().lookup(schema, True)
    return found is not None and found.has_key(key)


def output(command):
    try:
        return subprocess.run(command, capture_output=True, text=True,
                              check=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def line(text, widget):
    box = Gtk.Box(spacing=12)
    box.pack_start(Gtk.Label(label=text, xalign=0), True, True, 0)
    box.pack_start(widget, False, False, 0)
    return box


class Control(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_default_size(340, -1)
        self.set_icon_name("cherry")
        self.set_titlebar(Gtk.HeaderBar(title="Control Center", show_close_button=True))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=16)

        self.stores = []
        for text, schema, key, inverted in SWITCHES:
            if not has_key(schema, key):
                continue
            settings = Gio.Settings.new(schema)
            switch = Gtk.Switch()
            flags = Gio.SettingsBindFlags.DEFAULT
            if inverted:
                flags |= Gio.SettingsBindFlags.INVERT_BOOLEAN
            settings.bind(key, switch, "active", flags)
            self.stores.append(settings)
            box.pack_start(line(text, switch), False, False, 0)

        auto = Gtk.Switch(active=bool(tile.running()))
        auto.connect("notify::active", lambda w, _: tile.set_auto(w.get_active()))
        box.pack_start(line("Auto-tile windows", auto), False, False, 0)

        current = output(["powerprofilesctl", "get"]) if shutil.which("powerprofilesctl") else ""
        if current:
            listed = output(["powerprofilesctl", "list"])
            mode = Gtk.ComboBoxText()
            for name, title in (("power-saver", "Power saver"), ("balanced", "Balanced"),
                                ("performance", "Gaming")):
                if name + ":" in listed:
                    mode.append(name, title)
            mode.set_active_id(current)
            mode.connect("changed", lambda w: output(["powerprofilesctl", "set", w.get_active_id()]))
            box.pack_start(line("Mode", mode), False, False, 0)

        box.pack_start(Gtk.Separator(), False, False, 0)
        report = Gtk.Label(label=doctor.report(), xalign=0, selectable=True, wrap=True)
        box.pack_start(report, False, False, 0)
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        for index, (text, command) in enumerate((("Updates", ["gnome-software", "--mode=updates"]),
                              ("Firewall", ["gufw"]),
                              ("Layout", ["cherry-layout"]),
                              ("Browsers", ["cherry-browsers"]),
                              ("Packs", ["cherry-packs"]),
                              ("Ad blocking", ["cherry-adblock"]),
                              ("App permissions", ["cherry-permissions"]),
                              ("Private notes", ["cherry-vault"]),
                              ("Bandwidth limit", ["cherry-netlimit"]),
                              ("Email aliases", ["cherry-alias"]),
                              ("Focus timer", ["cherry-focus"]),
                              ("Free up space", ["cherry-cleanup"]),
                              ("All settings", ["cinnamon-settings"]))):
            button = Gtk.Button(label=text)
            button.connect("clicked", self.launch, command)
            grid.attach(button, index % 2, index // 2, 1, 1)
        box.pack_start(grid, False, False, 0)
        self.add(box)

    def launch(self, _, command):
        try:
            subprocess.Popen(command)
        except OSError as error:
            print("cherry-control: %s" % error)


def main():
    app = Gtk.Application(application_id="org.cherryos.ControlCenter")

    def activate(app):
        window = app.get_active_window() or Control(app)
        window.show_all()
        window.present()

    app.connect("activate", activate)
    return app.run([])


if __name__ == "__main__":
    raise SystemExit(main())
