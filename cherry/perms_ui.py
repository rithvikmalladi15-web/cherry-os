"""Window listing app permissions."""
import shutil

import perms
import ui

from gi.repository import Gtk


class Permissions(ui.Window):
    def __init__(self, app):
        super().__init__(app, "App permissions")
        self.set_default_size(520, 420)

    def fill(self):
        try:
            found = perms.apps() if shutil.which("flatpak") else []
            listed = [(ident, name, perms.permissions(ident)) for ident, name in found]
        except Exception as error:
            self.rows.pack_start(ui.label(str(error)), False, False, 0)
            return
        if not listed:
            self.rows.pack_start(ui.label(
                "No Flatpak apps yet. Apps installed from Flathub show up here. "
                "Apps installed as system packages are not sandboxed."), False, False, 0)
        for ident, name, allowed in listed:
            buttons = [ui.button("Block " + title.lower(), lambda i=ident, f=flag: self.change(
                perms.remove, i, f)) for title, flag in allowed]
            buttons.append(ui.button("Reset", lambda i=ident: self.change(perms.reset, i)))
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            can = ", ".join(title.lower() for title, _ in allowed) or "nothing extra"
            box.pack_start(ui.row(name, "Can use: " + can), False, False, 0)
            actions = Gtk.Box(spacing=6)
            for button in buttons:
                actions.pack_start(button, False, False, 0)
            box.pack_start(actions, False, False, 0)
            self.rows.pack_start(box, False, False, 0)

    def change(self, function, *args):
        self.task("Saving…", "Saved. Restart the app to apply.", lambda: function(*args))


if __name__ == "__main__":
    raise SystemExit(ui.main("Permissions", Permissions))
