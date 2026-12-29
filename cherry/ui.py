"""Small shared GTK pieces for the Cherry windows."""
import threading

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # noqa: E402


def label(text, dim=False):
    widget = Gtk.Label(label=text, xalign=0, wrap=True, max_width_chars=48)
    if dim:
        widget.get_style_context().add_class("dim-label")
    return widget


def row(title, note, *buttons):
    box = Gtk.Box(spacing=12)
    text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    text.pack_start(label(title), False, False, 0)
    if note:
        text.pack_start(label(note, dim=True), False, False, 0)
    box.pack_start(text, True, True, 0)
    for button in buttons:
        button.set_valign(Gtk.Align.CENTER)
        box.pack_start(button, False, False, 0)
    return box


def button(text, clicked):
    widget = Gtk.Button(label=text)
    widget.connect("clicked", lambda _: clicked())
    return widget


class Window(Gtk.ApplicationWindow):
    """Rows, a status line, and one background task at a time."""

    def __init__(self, app, title):
        super().__init__(application=app)
        self.set_default_size(460, -1)
        self.set_icon_name("cherry")
        self.set_titlebar(Gtk.HeaderBar(title=title, show_close_button=True))
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=16)
        self.rows = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.status = label("", dim=True)
        outer.pack_start(self.rows, False, False, 0)
        outer.pack_start(self.status, False, False, 0)
        self.add(outer)
        self.busy = False
        self.connect("delete-event", lambda *_: self.busy)
        self.refresh()

    def refresh(self):
        for child in self.rows.get_children():
            child.destroy()
        self.fill()
        self.rows.show_all()

    def fill(self):
        raise NotImplementedError

    def task(self, working, done, work):
        self.busy = True
        self.rows.set_sensitive(False)
        self.status.set_text(working)

        def finish(message):
            self.busy = False
            self.rows.set_sensitive(True)
            self.refresh()
            self.status.set_text(message)
            return False

        def run():
            try:
                work()
                message = done
            except Exception as error:  # shown to the user, not swallowed
                message = str(error)
            GLib.idle_add(finish, message)

        threading.Thread(target=run, daemon=True).start()


def main(ident, window):
    app = Gtk.Application(application_id="org.cherryos." + ident)

    def activate(app):
        current = app.get_active_window() or window(app)
        current.show_all()
        current.present()

    app.connect("activate", activate)
    return app.run([])
