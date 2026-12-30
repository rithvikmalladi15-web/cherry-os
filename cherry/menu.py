"""Cherry menu: favourites rail, search, categories and apps, as on the design board."""
import os
import subprocess
import sys

import popup

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gio, Gtk  # noqa: E402

CATEGORIES = (("all", "All applications"), ("fav", "Favorites"), ("ai", "Local AI"),
              ("game", "Gaming"), ("sec", "Security"), ("priv", "Privacy"),
              ("office", "Office"), ("acc", "Accessories"), ("net", "Internet"),
              ("sys", "Administration"))
FREEDESKTOP = {"game": ("Game",), "sec": ("Security",), "office": ("Office",),
               "acc": ("Utility",), "net": ("Network",), "sys": ("System", "Settings")}
FAVORITES = ("cherry-pin-web", "cherry-pin-files", "cherry-pin-terminal",
             "cherry-pin-software", "cherry-control", "libreoffice-writer")
PRIVACY = ("cherry-vault", "cherry-alias", "cherry-adblock", "cherry-permissions")
RAIL = (("web", "Web Browser", ["xdg-open", "https:"]), ("files", "Files", ["nemo"]),
        ("terminal", "Terminal", ["x-terminal-emulator"]),
        ("software", "Software Manager", ["gnome-software"]),
        ("settings", "Settings", ["cinnamon-settings"]))
ENDING = (("lock", "Lock", ["cinnamon-screensaver-command", "--lock"]),
          ("power", "Shut down", ["cinnamon-session-quit", "--power-off"]))
FOLDERS = ("Documents", "Downloads", "Desktop", "Pictures", "Music", "Videos")


def categories_of(ident, categories):
    """Which menu categories an app belongs to. ident has no .desktop suffix."""
    found = {"all"}
    listed = set((categories or "").split(";"))
    found.update(key for key, names in FREEDESKTOP.items() if listed.intersection(names))
    if ident in FAVORITES:
        found.add("fav")
    if ident in PRIVACY:
        found.add("priv")
    if ident in ("cherry-permissions", "gufw"):
        found.add("sec")
    if "ollama" in ident or "llama" in ident:
        found.add("ai")
    return found


def files(query, home, limit=8):
    found = []
    for folder in FOLDERS:
        try:
            names = sorted(os.listdir(os.path.join(home, folder)))
        except OSError:
            continue
        found += [os.path.join(home, folder, n) for n in names
                  if query in n.lower() and not n.startswith(".")]
    return found[:limit]


def start(command):
    try:
        subprocess.Popen(command, start_new_session=True)
    except OSError as error:
        print("cherry-menu: %s" % error)


class Menu(popup.Popup):
    def __init__(self, app):
        super().__init__(app)
        self.set_size_request(592, 520)
        self.category = "all"
        self.apps = sorted((a for a in Gio.AppInfo.get_all() if a.should_show()),
                           key=lambda a: a.get_display_name().lower())
        body = Gtk.Box()
        body.pack_start(self.rail(), False, False, 0)
        main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        main.pack_start(self.searchbar(), False, False, 0)
        lower = Gtk.Box()
        side = popup.style(Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2), "side", "cats")
        side.set_size_request(180, -1)
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, margin=8)
        self.tabs = {}
        for key, title in CATEGORIES:
            button = Gtk.Button()
            button.add(popup.text(title))
            button.connect("clicked", lambda _, k=key: self.pick(k))
            inner.pack_start(button, False, False, 0)
            self.tabs[key] = button
        side.pack_start(inner, False, False, 0)
        lower.pack_start(side, False, False, 0)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        self.list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, margin=8)
        scroll.add(self.list)
        lower.pack_start(scroll, True, True, 0)
        main.pack_start(lower, True, True, 0)
        body.pack_start(main, True, True, 0)
        self.add(body)
        self.pick("all")
        self.entry.grab_focus()

    def key(self, widget, event):
        if event.keyval == Gdk.KEY_k and event.state & Gdk.ModifierType.CONTROL_MASK:
            self.entry.grab_focus()
            return True
        return super().key(widget, event)

    def rail(self):
        rail = popup.style(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), "side", "rail")
        rail.set_size_request(52, -1)
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, margin=8)
        for group, pack in ((RAIL, inner.pack_start), (tuple(reversed(ENDING)), inner.pack_end)):
            for name, title, command in group:
                button = Gtk.Button(tooltip_text=title)
                button.add(popup.icon(name))
                button.connect("clicked", lambda _, c=command: (start(c), self.dismiss()))
                pack(button, False, False, 0)
        rail.pack_start(inner, True, True, 0)
        return rail

    def searchbar(self):
        bar = popup.style(Gtk.Box(), "searchbar")
        inner = Gtk.Box(spacing=8, margin=10)
        inner.pack_start(popup.icon("search", 18), False, False, 0)
        self.entry = Gtk.Entry(placeholder_text="Search apps, files and settings", has_frame=False)
        self.entry.connect("changed", lambda _: self.fill())
        self.entry.connect("activate", lambda _: self.open_first())
        inner.pack_start(self.entry, True, True, 0)
        chip = popup.text("Ctrl K", "chip", "muted")
        chip.set_valign(Gtk.Align.CENTER)
        inner.pack_start(chip, False, False, 0)
        bar.pack_start(inner, True, True, 0)
        return bar

    def pick(self, key):
        self.category = key
        for name, button in self.tabs.items():
            context = button.get_style_context()
            context.add_class("on") if name == key else context.remove_class("on")
        if self.entry.get_text():
            self.entry.set_text("")
        else:
            self.fill()

    def row(self, title, note, gicon, action):
        box = Gtk.Box(spacing=12)
        image = (Gtk.Image.new_from_gicon(gicon, Gtk.IconSize.LARGE_TOOLBAR) if gicon
                 else popup.icon("files", 18))
        image.set_pixel_size(20)
        box.pack_start(image, False, False, 0)
        words = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER)
        for content, names in ((title, ()), (note, ("muted", "small"))):
            if content:
                label = popup.text(content, *names)
                label.set_ellipsize(3)  # at the end
                label.set_max_width_chars(36)
                words.pack_start(label, False, False, 0)
        box.pack_start(words, True, True, 0)
        button = Gtk.Button()
        button.add(box)
        button.set_size_request(-1, 40)
        button.connect("clicked", lambda _: (action(), self.dismiss()))
        self.list.pack_start(button, False, False, 0)

    def fill(self):
        for child in self.list.get_children():
            child.destroy()
        query = self.entry.get_text().strip().lower()
        for app in self.apps:
            ident = (app.get_id() or "").replace(".desktop", "")
            name, note = app.get_display_name(), app.get_description() or ""
            categories = app.get_categories() if hasattr(app, "get_categories") else ""
            wanted = (query in (name + " " + note).lower() if query
                      else self.category in categories_of(ident, categories))
            if wanted:
                self.row(name, note, app.get_icon(), lambda a=app: a.launch([], None))
        if query:
            for path in files(query, os.path.expanduser("~")):
                self.row(os.path.basename(path), os.path.dirname(path), None,
                         lambda p=path: start(["xdg-open", p]))
        if not self.list.get_children():
            empty = "Nothing found." if query else "Nothing here yet. Add it from Packs."
            self.list.pack_start(popup.text(empty, "muted"), False, False, 8)
        self.list.show_all()

    def open_first(self):
        first = self.list.get_children()[:1]
        if first and isinstance(first[0], Gtk.Button):
            first[0].clicked()


if __name__ == "__main__":
    raise SystemExit(popup.run("Menu", Menu, sys.argv))
