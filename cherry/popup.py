"""The panel popups (menu, Control Center): shared window, icons and styles."""
import time

import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GdkX11", "3.0")
from gi.repository import Gdk, GdkPixbuf, GdkX11, Gio, Gtk  # noqa: E402

# Colours and sizes are the ones on the design boards.
CSS = b"""
.cp { background: #232730; border: 1px solid #3A404D; border-radius: 6px; color: #E6E8EC;
      font-family: Ubuntu; font-size: 14px; }
.cp label { color: #E6E8EC; }
.cp .muted, .cp .muted label { color: #A9B0BF; }
.cp .small { font-size: 12px; }
.cp .note { font-size: 13px; }
.cp .head { font-weight: bold; }
.cp .side { background: #1B1E25; }
.cp .rail { border-right: 1px solid #3A404D; border-radius: 6px 0 0 6px; }
.cp .cats { border-right: 1px solid #3A404D; }
.cp .searchbar { border-bottom: 1px solid #3A404D; }
.cp .searchbar entry { background: none; border: none; box-shadow: none; color: #E6E8EC; }
.cp .chip { border: 1px solid #3A404D; border-radius: 3px; padding: 0 6px; font-size: 12px; }
.cp list, .cp row, .cp viewport, .cp scrolledwindow { background: none; }
.cp button { background: none; border: 1px solid transparent; border-radius: 3px;
             box-shadow: none; text-shadow: none; min-height: 30px; padding: 0 10px; }
.cp button:hover, .cp button.on { background: #2C313C; }
.cp button.on label { font-weight: bold; }
.cp .rail button { min-width: 34px; min-height: 34px; padding: 0; }
.cp .seg { background: #1B1E25; border: 1px solid #3A404D; border-radius: 3px; padding: 2px; }
.cp .line { border-top: 1px solid #3A404D; }
.cp switch { background: #2C313C; border: 1px solid #3A404D; border-radius: 11px; box-shadow: none; }
.cp switch:checked { background: #D2042D; border-color: #D2042D; }
.cp switch slider { background: #E6E8EC; border: none; border-radius: 8px; min-width: 16px;
                    min-height: 16px; margin: 2px; box-shadow: none; }
.cp switch image { color: transparent; -gtk-icon-source: none; }
.cp scale trough { background: #3A404D; border: none; min-height: 4px; }
.cp scale highlight { background: #A9B0BF; border: none; }
.cp scale slider { background: #E6E8EC; border: none; border-radius: 7px; min-width: 14px;
                   min-height: 14px; margin: -5px; box-shadow: none; }
"""
SHAPES = {
    "web": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
    "files": '<path d="M3 6.5A1.5 1.5 0 014.5 5H9l2 2.5h8.5A1.5 1.5 0 0121 9v9a1.5 1.5 0 01-1.5 1.5h-15A1.5 1.5 0 013 18z"/>',
    "terminal": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 10l3 2.5L7 15M12.5 15H17"/>',
    "software": '<path d="M5 8h14l-1 12H6zM9 8a3 3 0 016 0"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>',
    "power": '<path d="M12 3v8M7 6.5a8 8 0 1010 0"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
}


def icon(name, size=20):
    """One of the design's line icons, rendered sharp on scaled screens."""
    scale = Gdk.Display.get_default().get_monitor(0).get_scale_factor()
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 24 24" fill="none" '
           'stroke="#E6E8EC" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
           % (size * scale, size * scale, SHAPES[name]))
    loader = GdkPixbuf.PixbufLoader()
    loader.write(svg.encode())
    loader.close()
    surface = Gdk.cairo_surface_create_from_pixbuf(loader.get_pixbuf(), scale, None)
    return Gtk.Image.new_from_surface(surface)


def style(widget, *names):
    for name in names:
        widget.get_style_context().add_class(name)
    return widget


def text(content, *names):
    return style(Gtk.Label(label=content, xalign=0), *names)


class Popup(Gtk.ApplicationWindow):
    """A borderless window above the panel that closes on Escape or a click elsewhere."""

    def __init__(self, app, right=False):
        super().__init__(application=app)
        self.right = right
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        style(self, "cp")
        self.focused = False
        self.connect("focus-in-event", lambda *_: setattr(self, "focused", True))
        self.connect("focus-out-event", lambda *_: self.focused and self.dismiss())
        self.connect("key-press-event", self.key)
        self.connect("size-allocate", lambda *_: self.place())

    def key(self, _, event):
        if event.keyval == Gdk.KEY_Escape:
            self.dismiss()
            return True
        return False

    def dismiss(self):
        self.get_application().closed = time.monotonic()
        self.destroy()

    def place(self):
        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor() or display.get_monitor(0)
        area = monitor.get_workarea()
        width, height = self.get_size()
        x = area.x + area.width - width - 8 if self.right else area.x + 8
        self.move(x, area.y + area.height - height - 8)


def run(ident, window, argv):
    """One resident process per popup: running the command again opens or closes it."""
    app = Gtk.Application(application_id="org.cherryos." + ident,
                          flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    app.closed = 0.0

    def startup(app):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
        app.hold()

    def command(app, line):
        if "--daemon" in line.get_arguments():
            return 0
        open_windows = app.get_windows()
        if open_windows:
            open_windows[0].dismiss()
        elif time.monotonic() - app.closed > 0.4:  # the click that closed it must not reopen it
            current = window(app)
            current.show_all()
            surface = current.get_window()
            if isinstance(surface, GdkX11.X11Window):  # without a real time it may not get focus
                current.present_with_time(GdkX11.x11_get_server_time(surface))
            else:
                current.present()
        return 0

    app.connect("startup", startup)
    app.connect("command-line", command)
    return app.run(argv)
