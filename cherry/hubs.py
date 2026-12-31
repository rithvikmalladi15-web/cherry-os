"""Cherry Settings: the Security, Privacy, Gaming and Local AI pages on the design board.
A row only appears if it can work."""
import os
import shutil
import socket
import subprocess
import sys

import control
import ui
import userconfig

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402

PAGES = (("security", "Security"), ("privacy", "Privacy"), ("gaming", "Gaming"), ("ai", "Local AI"))


def launch(command):
    try:
        subprocess.Popen(command, start_new_session=True)
    except OSError as error:
        print("cherry-settings: %s" % error, file=sys.stderr)


def flatpak(ident):
    return bool(shutil.which("flatpak")) and bool(control.output(["flatpak", "info", "--show-ref", ident]))


def listening(port):
    with socket.socket() as probe:
        probe.settimeout(0.3)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def graphics(lspci):
    """The graphics card's name from `lspci`, or an empty string."""
    for line in lspci.splitlines():
        for kind in ("VGA compatible controller: ", "3D controller: ", "Display controller: "):
            if kind in line:
                return line.split(kind, 1)[1].split(" (rev")[0]
    return ""


def memory(meminfo):
    for line in meminfo.splitlines():
        if line.startswith("MemTotal:"):
            return "%.0f GB" % (int(line.split()[1]) / 1024 / 1024)
    return ""


class Hubs(Gtk.ApplicationWindow):
    def __init__(self, app, page):
        super().__init__(application=app)
        self.set_default_size(760, 560)
        self.set_icon_name("cherry")
        self.set_titlebar(Gtk.HeaderBar(title="Cherry Settings", show_close_button=True))
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, transition_duration=150)
        for name, title in PAGES:
            scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
            self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, margin=24)
            getattr(self, name)()
            scroll.add(self.box)
            self.stack.add_titled(scroll, name, title)
        side = Gtk.StackSidebar(stack=self.stack)
        side.set_size_request(176, -1)
        body = Gtk.Box()
        body.pack_start(side, False, False, 0)
        body.pack_start(self.stack, True, True, 0)
        self.add(body)
        self.show_all()
        self.stack.set_visible_child_name(page)

    def head(self, title, note=""):
        text = ui.label("")
        text.set_markup("<b>%s</b>" % GLib.markup_escape_text(title))
        self.box.pack_start(text, False, False, 0)
        if note:
            self.box.pack_start(ui.label(note, dim=True), False, False, 0)

    def add_row(self, title, note, *widgets):
        self.box.pack_start(ui.row(title, note, *widgets), False, False, 0)

    def run(self, title, note, command, verb="Open"):
        if shutil.which(command[0]):
            self.add_row(title, note, ui.button(verb, lambda: launch(command)))

    def toggle(self, title, note, schema, key, inverted=False):
        if not control.has_key(schema, key):
            return
        settings = Gio.Settings.new(schema)
        switch = Gtk.Switch()
        flags = Gio.SettingsBindFlags.DEFAULT
        if inverted:
            flags |= Gio.SettingsBindFlags.INVERT_BOOLEAN
        settings.bind(key, switch, "active", flags)
        switch.settings = settings  # keep the binding alive
        self.add_row(title, note, switch)

    def security(self):
        self.head("Security", "Firewall is %s." % ("on" if control.active("ufw") else "off"))
        self.run("Firewall", "Blocks incoming connections.", ["gufw"])
        self.run("Updates", "See what is ready to install.", ["gnome-software", "--mode=updates"])
        if shutil.which("clamscan"):
            self.add_row("Scan Downloads", "Checks your Downloads folder for known threats.",
                         ui.button("Scan now", self.scan))
        self.run("Snapshots", "Roll back a bad change.", ["timeshift-launcher"])
        self.run("Health check", "Looks at disk, memory, firewall and services.",
                 ["x-terminal-emulator", "-e", "sh", "-c", "cherry-doctor; echo; read -p 'Press Enter' _"], "Run")

    def scan(self):
        folder = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
        launch(["x-terminal-emulator", "-e", "sh", "-c",
                'clamscan -r -i -- "$1"; echo; read -p "Press Enter" _', "scan",
                folder or os.path.expanduser("~/Downloads")])

    def privacy(self):
        self.head("Privacy", "Cherry sends no telemetry.")
        self.toggle("Recent files history", "Off keeps no list of opened files.",
                    "org.cinnamon.desktop.privacy", "remember-recent-files")
        self.toggle("Location access", "Off unless you allow it.", "org.gnome.system.location", "enabled")
        self.run("Ad and tracker blocking", "Pause any time.", ["cherry-adblock"])
        self.run("App permissions", "What sandboxed apps can reach.", ["cherry-permissions"], "Change")
        self.run("Private notes", "Encrypted vault.", ["cherry-vault"])
        self.run("Email aliases", "A different address for each site.", ["cherry-alias"])

    def gaming(self):
        self.head("Gaming", "Game mode quiets background tasks while you play.")
        for title, note, ident in (("Steam", "Plays many Windows games through Proton.", "com.valvesoftware.Steam"),
                                   ("Heroic", "Epic and GOG games.", "com.heroicgameslauncher.hgl")):
            if flatpak(ident):
                self.add_row(title, note, ui.button("Open", lambda i=ident: launch(["flatpak", "run", i])))
        self.run("Lutris", "Games from other stores.", ["lutris"])
        self.run("Gaming pack", "Steam, Lutris, Heroic, GameMode and MangoHud.", ["cherry-packs"], "Get")
        self.toggle("Do Not Disturb", "Silences notifications.",
                    "org.cinnamon.desktop.notifications", "display-notifications", True)
        self.add_row("Start and exit hooks", "Your own scripts, run by: cherry-game %command%",
                     ui.button("Open folder", self.hooks))

    def hooks(self):
        folder = os.path.join(userconfig.HOME, "hooks")
        os.makedirs(folder, mode=0o755, exist_ok=True)
        launch(["xdg-open", folder])

    def ai(self):
        self.head("Local AI", "Models run on this PC and listen on 127.0.0.1 only.")
        card = graphics(control.output(["lspci"]))
        if card:
            self.add_row("Graphics", card)
        try:
            with open("/proc/meminfo", encoding="utf-8") as handle:
                self.add_row("Memory", memory(handle.read()))
        except OSError:
            pass
        self.add_row("Runtime", "Running" if listening(11434) else "Stopped")
        if flatpak("com.jeffser.Alpaca"):
            self.add_row("Alpaca", "Download models and chat.",
                         ui.button("Open", lambda: launch(["flatpak", "run", "com.jeffser.Alpaca"])))
        else:
            self.run("Local AI pack", "Alpaca with Ollama. No models are included.", ["cherry-packs"], "Get")


def main(argv):
    page = argv[1] if len(argv) > 1 and argv[1] in dict(PAGES) else "security"
    app = Gtk.Application(application_id="org.cherryos.Settings",
                          flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)

    def command(app, line):
        args = line.get_arguments()
        wanted = args[1] if len(args) > 1 and args[1] in dict(PAGES) else None
        window = app.get_active_window()
        if window is None:
            window = Hubs(app, wanted or page)
        elif wanted:
            window.stack.set_visible_child_name(wanted)
        window.present()
        return 0

    app.connect("command-line", command)
    return app.run(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
