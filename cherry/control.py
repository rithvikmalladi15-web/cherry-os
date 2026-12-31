"""Cherry Control Center: the panel popup on the design board. A control only appears if it can work."""
import shutil
import subprocess
import sys
import threading

import popup
import tile

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402

def has_key(schema, key):
    found = Gio.SettingsSchemaSource.get_default().lookup(schema, True)
    return found is not None and found.has_key(key)


def output(command):
    try:
        return subprocess.run(command, capture_output=True, text=True,
                              check=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


SWITCHES = (
    ("Do Not Disturb", "org.cinnamon.desktop.notifications", "display-notifications", True),
    ("Night light", "org.cinnamon.settings-daemon.plugins.color", "night-light-enabled", False),
    ("Animations", "org.cinnamon", "desktop-effects", False),
)
# power profile, label, the line under the buttons
MODES = (("balanced", "Balanced", "Normal power use and background tasks."),
         ("performance", "Gaming", "Full speed for games."),
         ("power-saver", "Power saver", "Uses less power."))
TOOLS = (("Updates", ["gnome-software", "--mode=updates"]), ("Firewall", ["gufw"]),
         ("Layout", ["cherry-layout"]), ("Browsers", ["cherry-browsers"]),
         ("Packs", ["cherry-packs"]), ("Ad blocking", ["cherry-adblock"]),
         ("App permissions", ["cherry-permissions"]), ("Private notes", ["cherry-vault"]),
         ("Bandwidth limit", ["cherry-netlimit"]), ("Email aliases", ["cherry-alias"]),
         ("Focus timer", ["cherry-focus"]), ("Free up space", ["cherry-cleanup"]),
         ("Cherry Settings", ["cherry-settings-hub"]), ("All settings", ["cinnamon-settings"]))


def active(unit, user=False):
    return output(["systemctl"] + (["--user"] if user else []) + ["is-active", unit]) == "active"


def blocking():
    try:
        with open("/etc/hosts", encoding="utf-8") as handle:
            return "# >>> cherry adblock >>>" in handle.read()
    except OSError:
        return False


def volume():
    """Percent, or None without PipeWire."""
    words = output(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"]).split()
    try:
        return round(float(words[1]) * 100)
    except (IndexError, ValueError):
        return None


SCREEN = ["gdbus", "call", "--session", "--dest", "org.cinnamon.SettingsDaemon.Power",
          "--object-path", "/org/cinnamon/SettingsDaemon/Power", "--method"]


def brightness():
    """Percent, or None on a screen that has no backlight control."""
    return percent(output(SCREEN + ["org.cinnamon.SettingsDaemon.Power.Screen.GetPercentage"]))


def percent(reply):
    digits = reply.strip("(),").split(",")[0].replace("uint32 ", "")
    return int(digits) if digits.isdigit() and int(digits) <= 100 else None


def updates(listing):
    """The footer line, from `apt list --upgradable`."""
    count = sum(1 for line in listing.splitlines() if "[upgradable" in line)
    if not count:
        return "Up to date"
    return "%d update%s ready" % (count, "" if count == 1 else "s")


class Control(popup.Popup):
    def __init__(self, app):
        super().__init__(app, right=True)
        self.set_size_request(344, -1)
        self.stores = []
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER,
                                    propagate_natural_height=True, max_content_height=780)
        self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin_start=16,
                           margin_end=16, margin_bottom=8)
        self.modes()
        self.safety()
        self.display()
        self.tools()
        scroll.add(self.box)
        outer.pack_start(scroll, True, True, 0)
        self.footer(outer)
        self.add(outer)

    def footer(self, outer):
        holder = popup.style(Gtk.Box(), "line")
        label = popup.text("Checking for updates…", "muted", "note")
        for side in ("start", "end", "top", "bottom"):
            getattr(label, "set_margin_" + side)(12)
        holder.pack_start(label, True, True, 0)
        outer.pack_start(holder, False, False, 0)

        def check():
            text = updates(output(["env", "LC_ALL=C", "apt", "list", "--upgradable"]))
            GLib.idle_add(lambda: label.set_text(text) and False)

        threading.Thread(target=check, daemon=True).start()

    def heading(self, title):
        label = popup.text(title, "head")
        label.set_margin_top(16)
        label.set_margin_bottom(4)
        self.box.pack_start(label, False, False, 0)
        self.first = True

    def line(self, title, widget, expand=False):
        holder = Gtk.Box()
        if not self.first:
            popup.style(holder, "line")
        self.first = False
        inner = Gtk.Box(spacing=16, margin_top=8, margin_bottom=8)
        inner.set_size_request(-1, 32)
        name = popup.text(title)
        if expand:
            name.set_size_request(80, -1)
        inner.pack_start(name, not expand, True, 0)
        widget.set_valign(Gtk.Align.CENTER)
        inner.pack_start(widget, expand, True, 0)
        holder.pack_start(inner, True, True, 0)
        self.box.pack_start(holder, False, False, 0)

    def switch(self, title, on, changed):
        widget = Gtk.Switch(active=on)
        widget.connect("notify::active", lambda w, _: changed(w.get_active()))
        self.line(title, widget)

    def modes(self):
        current = output(["powerprofilesctl", "get"]) if shutil.which("powerprofilesctl") else ""
        if not current:
            return
        listed = output(["powerprofilesctl", "list"])
        self.heading("Performance mode")
        group = popup.style(Gtk.Box(spacing=2, homogeneous=True), "seg")
        note = popup.text("", "muted", "note")
        note.set_margin_top(8)
        buttons = {}

        def show(name):
            for key, button in buttons.items():
                context = button.get_style_context()
                context.add_class("on") if key == name else context.remove_class("on")
            note.set_text(next((m[2] for m in MODES if m[0] == name), ""))

        for name, title, _ in MODES:
            if name + ":" in listed:
                buttons[name] = Gtk.Button(label=title)
                buttons[name].connect("clicked", lambda _, n=name: (
                    output(["powerprofilesctl", "set", n]), show(n)))
                group.pack_start(buttons[name], True, True, 0)
        self.box.pack_start(group, False, False, 0)
        self.box.pack_start(note, False, False, 0)
        show(current)

    def safety(self):
        self.heading("Safety and downloads")
        self.switch("Firewall", active("ufw"), lambda on: self.admin(
            ["pkexec", "ufw", "--force", "enable" if on else "disable"]))
        self.switch("Quarantine downloads", active("cherry-guard.path", user=True),
                    lambda on: output(["systemctl", "--user", "start" if on else "stop",
                                       "cherry-guard.path"]))
        self.switch("Block ads and trackers", blocking(),
                    lambda _: self.open(["cherry-adblock"]))

    def display(self):
        self.heading("Display and sound")
        level = volume()
        if level is not None:
            slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
            slider.set_draw_value(False)
            slider.set_value(level)
            slider.connect("value-changed", lambda w: GLib.spawn_async(
                ["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "%d%%" % w.get_value()],
                flags=GLib.SpawnFlags.SEARCH_PATH))
            self.line("Volume", slider, expand=True)
        level = brightness()
        if level is not None:
            light = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 1, 100, 1)
            light.set_draw_value(False)
            light.set_value(level)
            light.connect("value-changed", lambda w: GLib.spawn_async(
                SCREEN + ["org.cinnamon.SettingsDaemon.Power.Screen.SetPercentage", str(int(w.get_value()))],
                flags=GLib.SpawnFlags.SEARCH_PATH))
            self.line("Brightness", light, expand=True)
        for title, schema, key, inverted in SWITCHES:
            if not has_key(schema, key):
                continue
            settings = Gio.Settings.new(schema)
            widget = Gtk.Switch()
            flags = Gio.SettingsBindFlags.DEFAULT
            if inverted:
                flags |= Gio.SettingsBindFlags.INVERT_BOOLEAN
            settings.bind(key, widget, "active", flags)
            self.stores.append(settings)
            self.line(title, widget)
        self.switch("Auto-tile windows", bool(tile.running()), tile.set_auto)

    def tools(self):
        self.heading("Tools")
        grid = Gtk.Grid(column_spacing=8, row_spacing=2, column_homogeneous=True)
        for index, (title, command) in enumerate(TOOLS):
            button = Gtk.Button()
            button.add(popup.text(title))
            button.connect("clicked", lambda _, c=command: self.open(c))
            grid.attach(button, index % 2, index // 2, 1, 1)
        self.box.pack_start(grid, False, False, 0)

    def admin(self, command):
        try:
            subprocess.Popen(command)
        except OSError as error:
            print("cherry-control: %s" % error)

    def open(self, command):
        self.admin(command)
        self.dismiss()


if __name__ == "__main__":
    raise SystemExit(popup.run("ControlCenter", Control, sys.argv))
