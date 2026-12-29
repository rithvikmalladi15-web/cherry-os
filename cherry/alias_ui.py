"""Window for email aliases."""
import alias
import ui

from gi.repository import Gdk, Gtk


def copy(text):
    Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(text, -1)


class Alias(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Email Aliases")

    def fill(self):
        items = alias.load()
        self.rows.pack_start(ui.label(
            "Give each site its own address. Mail still reaches you (works with Gmail, "
            "Outlook, iCloud, Fastmail and Proton)."), False, False, 0)
        email = Gtk.Entry(placeholder_text="Your email", text=items[0]["email"] if items else "")
        site = Gtk.Entry(placeholder_text="Site name", activates_default=True)

        def create():
            try:
                address = alias.make(email.get_text(), site.get_text())
                alias.save([{"email": email.get_text().strip(), "address": address}] + items)
            except (ValueError, OSError) as error:
                self.status.set_text(str(error))
                return
            copy(address)
            self.refresh()
            self.status.set_text("Copied " + address)

        for widget in (email, site, ui.button("Create and copy", create)):
            self.rows.pack_start(widget, False, False, 0)
        for item in items[:8]:
            self.rows.pack_start(ui.row(
                item["address"], "", ui.button("Copy", lambda a=item["address"]: copy(a))),
                False, False, 0)


if __name__ == "__main__":
    raise SystemExit(ui.main("Alias", Alias))
