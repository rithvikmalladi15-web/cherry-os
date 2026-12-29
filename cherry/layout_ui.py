"""Layout switcher window."""
import layout
import ui


class Layouts(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Layout")

    def fill(self):
        for ident, title, note in layout.LAYOUTS:
            use = ui.button("Use", lambda i=ident, t=title: self.task(
                "Changing layout...", "%s layout applied." % t, lambda: layout.apply(i)))
            self.rows.add(ui.row(title, note, use))
        undo = ui.button("Restore", lambda: self.task(
            "Restoring...", "Your previous layout is back.", layout.restore))
        undo.set_sensitive(layout.has_backup())
        self.rows.add(ui.row("Previous layout", "The panel as it was before you changed it.", undo))


if __name__ == "__main__":
    raise SystemExit(ui.main("Layout", Layouts))
