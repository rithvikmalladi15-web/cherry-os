"""Cherry Welcome: header bar, sidebar, pages and Launch rows."""
import subprocess
import sys

import settings

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402

VERSION = "1.0 beta"

# (icon, title, text, command)
STEPS = [
    ("document-revert", "System Snapshots",
     "Set up snapshots now. If an update breaks something, you can roll back.",
     ["timeshift-launcher"]),
    ("software-update-available", "Updates", "See what is ready to install.",
     ["gnome-software", "--mode=updates"]),
    ("preferences-system", "System Settings",
     "Set up your screens, mouse, keyboard and panel.", ["cinnamon-settings"]),
    ("system-software-install", "Software Manager",
     "Get games, tools and anything else.", ["gnome-software"]),
    ("security-high", "Firewall", "Check that the firewall is on.", ["gufw"]),
    ("preferences-system", "Cherry Settings",
     "Security, privacy, gaming and local AI in one place.", ["cherry-settings-hub"]),
    ("security-high", "Cherry Doctor", "Checks your system and shows a report.",
     ["x-terminal-emulator", "-e", "sh", "-c", "cherry-doctor; echo; read -p 'Press Enter' _"]),
]


# Sizes from design/project/Welcome.dc.html; colors come from the theme.
CSS = b"""
.cherry-welcome stacksidebar row label { padding: 7px 12px; }
.cherry-welcome stacksidebar list { padding: 6px; }
.cherry-welcome stacksidebar row { border-radius: 4px; }
.cherry-welcome stacksidebar row:selected {
    background: alpha(@theme_fg_color, 0.09); }
.cherry-welcome stacksidebar row:selected label { color: @theme_fg_color; font-weight: bold; }
.cherry-welcome .cherry-title { font-size: 28px; font-weight: 300; }
.cherry-welcome .cherry-go { padding: 4px 18px; }
"""

# the design board's colors, in settings.ACCENTS order
SWATCHES = ("#D2042D", "#257A43", "#1F6FD0", "#7C4DBE", "#A8530F")
SWATCH = """button.swatch { background: %s; color: #FFFFFF; min-width: 30px; min-height: 30px;
    padding: 0; border-radius: 4px; border: none; box-shadow: none; text-shadow: none; }"""

PAGES = [
    ("docs", "Documentation", "How to use Cherry, and what each tool does.",
     "https://github.com/rithvikmalladi15-web/cherry-os#readme"),
    ("help", "Help", "Found a bug or stuck? Report it.",
     "https://github.com/rithvikmalladi15-web/cherry-os/issues"),
    ("contribute", "Contribute", "Cherry is open source. Ideas and fixes are welcome.",
     "https://github.com/rithvikmalladi15-web/cherry-os"),
]


def label(text, bold=False, center=False):
    w = Gtk.Label(label=text, wrap=True, xalign=0.5 if center else 0)
    if bold:
        w.set_markup("<b>%s</b>" % GLib.markup_escape_text(text))
    return w


class Welcome(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_default_size(800, 600)
        self.get_style_context().add_class("cherry-welcome")
        css = Gtk.CssProvider()
        css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_icon_name("cherry")
        self.set_titlebar(Gtk.HeaderBar(title="Welcome", show_close_button=True))

        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_UP_DOWN,
                               transition_duration=220)
        self.stack.add_titled(self.home(), "home", "Welcome")
        self.stack.add_titled(self.steps(), "steps", "First Steps")
        for name, title, text, url in PAGES:
            self.stack.add_titled(self.page(title, text, url), name, title)
        side = Gtk.StackSidebar(stack=self.stack)
        side.set_size_request(176, -1)

        body = Gtk.Box()
        body.pack_start(side, False, False, 0)
        body.pack_start(self.stack, True, True, 0)

        startup = Gtk.CheckButton(label="Show this dialog at startup")
        startup.set_active(settings.show_at_startup())
        startup.connect("toggled", self.on_startup)
        bar = Gtk.ActionBar()
        bar.pack_end(startup)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        root.pack_start(body, True, True, 0)
        root.pack_start(bar, False, False, 0)
        self.add(root)

    def home(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4,
                      valign=Gtk.Align.CENTER, margin=32)
        logo = Gtk.Image.new_from_icon_name("cherry", Gtk.IconSize.DIALOG)
        logo.set_pixel_size(112)
        go = Gtk.Button(label="Let’s go", halign=Gtk.Align.CENTER)
        go.get_style_context().add_class("suggested-action")
        go.get_style_context().add_class("cherry-go")
        go.set_margin_top(20)
        go.connect("clicked", lambda _: self.stack.set_visible_child_name("steps"))
        title = label("Welcome to Cherry", center=True)
        title.get_style_context().add_class("cherry-title")
        title.set_margin_top(14)
        version = label("Version %s, based on Debian 13" % VERSION, center=True)
        version.get_style_context().add_class("dim-label")
        for w in (logo, title, version, go):
            box.pack_start(w, False, False, 0)
        return box

    def page(self, title, text, url):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                      valign=Gtk.Align.CENTER, margin=32)
        link = Gtk.Button(label="Open", halign=Gtk.Align.CENTER)
        link.connect("clicked", lambda _: self.launch(["xdg-open", url]))
        for w in (label(title, bold=True, center=True), label(text, center=True), link):
            box.pack_start(w, False, False, 0)
        return box

    def steps(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22, margin=24)
        box.pack_start(self.colors(), False, False, 0)
        for icon, title, text, command in STEPS:
            box.pack_start(self.row(icon, title, text, command), False, False, 0)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.add(box)
        return scroll

    def row(self, icon, title, text, command):
        row = Gtk.Box(spacing=18)
        image = Gtk.Image.new_from_icon_name("cherry-step-" + icon, Gtk.IconSize.DIALOG)
        image.set_pixel_size(40)
        image.set_valign(Gtk.Align.START)
        column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        button = Gtk.Button(label="Launch", halign=Gtk.Align.CENTER)
        button.get_style_context().add_class("suggested-action")
        button.connect("clicked", lambda _: self.launch(command))
        for w in (label(title, bold=True), label(text), button):
            column.pack_start(w, False, False, 0)
        row.pack_start(image, False, False, 0)
        row.pack_start(column, True, True, 0)
        return row

    def colors(self):
        current = Gio.Settings.new("org.cinnamon.desktop.interface").get_string("gtk-theme")
        self.accent, dark = settings.parse_theme(current)
        self.dark = Gtk.Switch(active=dark, valign=Gtk.Align.CENTER)
        self.dark.connect("notify::active", self.apply_theme)
        box = Gtk.Box(spacing=10)
        box.pack_start(label("Desktop color", bold=True), False, False, 0)
        self.swatches = {}
        for name, color in zip(settings.ACCENTS, SWATCHES):
            button = Gtk.Button(valign=Gtk.Align.CENTER, tooltip_text=name)
            button.get_accessible().set_name(name)
            css = Gtk.CssProvider()
            css.load_from_data((SWATCH % color).encode())
            button.get_style_context().add_provider(css, Gtk.STYLE_PROVIDER_PRIORITY_USER)
            button.get_style_context().add_class("swatch")
            button.connect("clicked", self.pick, name)
            self.swatches[name] = button
            box.pack_start(button, False, False, 0)
        self.mark()
        box.pack_start(label("Dark mode"), False, False, 8)
        box.pack_start(self.dark, False, False, 0)
        return box

    def mark(self):
        for name, button in self.swatches.items():
            button.set_label("✓" if name == self.accent else " ")

    def pick(self, _, name):
        self.accent = name
        self.mark()
        self.apply_theme()

    def apply_theme(self, *_):
        for command in settings.theme_commands(self.accent, self.dark.get_active()):
            self.launch(command)

    def launch(self, command):
        try:
            Gio.Subprocess.new(command, Gio.SubprocessFlags.NONE)
        except GLib.Error as error:
            dialog = Gtk.MessageDialog(
                transient_for=self, modal=True, message_type=Gtk.MessageType.ERROR,
                buttons=Gtk.ButtonsType.CLOSE, text="Could not open %s" % command[0])
            dialog.format_secondary_text(error.message)
            dialog.run()
            dialog.destroy()

    def on_startup(self, button):
        try:
            settings.set_show_at_startup(button.get_active())
        except OSError as error:
            print("cherry-welcome: could not save: %s" % error, file=sys.stderr)


def main():
    if "--autostart" in sys.argv and not settings.show_at_startup():
        return 0
    app = Gtk.Application(application_id="org.cherryos.Welcome")

    def activate(app):
        window = app.get_active_window() or Welcome(app)
        window.show_all()
        window.present()

    app.connect("activate", activate)
    return app.run([])


if __name__ == "__main__":
    sys.exit(main())
