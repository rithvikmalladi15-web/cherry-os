"""Window for encrypted notes."""
import subprocess

import ui
import vault

from gi.repository import Gtk


class Vault(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Private Notes")

    def entry(self, hint):
        widget = Gtk.Entry(visibility=False, placeholder_text=hint, activates_default=True)
        self.rows.pack_start(widget, False, False, 0)
        return widget

    def action(self, text, clicked):
        widget = ui.button(text, clicked)
        widget.get_style_context().add_class("suggested-action")
        widget.set_can_default(True)
        self.rows.pack_start(widget, False, False, 0)
        widget.grab_default()

    def fill(self):
        if vault.is_open():
            self.rows.pack_start(ui.row(
                "Unlocked", "Files are in the Private Notes folder.",
                ui.button("Open folder", lambda: subprocess.Popen(["xdg-open", str(vault.NOTES)])),
                ui.button("Lock", lambda: self.task("Locking…", "Locked.", vault.lock))),
                False, False, 0)
        elif vault.exists():
            password = self.entry("Password")
            self.action("Unlock", lambda: self.submit(password, "Unlocked.", vault.unlock))
        else:
            self.rows.pack_start(ui.label(
                "Choose a password for your encrypted notes. If you forget it, "
                "the notes cannot be recovered."), False, False, 0)
            first, second = self.entry("Password"), self.entry("Same password again")

            def make():
                if first.get_text() != second.get_text():
                    self.status.set_text("The passwords do not match.")
                    return
                self.submit(first, "Created and unlocked.",
                            lambda p: (vault.create(p), vault.unlock(p)))

            self.action("Create", make)

    def submit(self, entry, done, work):
        password = entry.get_text()
        self.task("Working…", done, lambda: work(password))


if __name__ == "__main__":
    raise SystemExit(ui.main("Vault", Vault))
