"""Window for freeing space."""
from pathlib import Path

import cleanup
import ui

from gi.repository import Gtk


class Cleanup(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Free Up Space")

    def fill(self):
        for title, place in cleanup.PLACES:
            folder = Path.home() / place
            self.rows.pack_start(ui.row(
                title, cleanup.human(cleanup.size(folder)),
                ui.button("Clear", lambda t=title, f=folder: self.ask(t, f))), False, False, 0)

    def ask(self, title, folder):
        box = Gtk.MessageDialog(transient_for=self, modal=True,
                                message_type=Gtk.MessageType.QUESTION,
                                buttons=Gtk.ButtonsType.OK_CANCEL,
                                text="Clear %s? This cannot be undone." % title.lower())
        answer = box.run()
        box.destroy()
        if answer == Gtk.ResponseType.OK:
            self.task("Clearing…", "Cleared.", lambda: cleanup.clear(folder))


if __name__ == "__main__":
    raise SystemExit(ui.main("Cleanup", Cleanup))
