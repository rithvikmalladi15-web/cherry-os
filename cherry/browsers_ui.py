"""Browser picker. Nothing is installed until you press Install."""
import catalog
import ui


class Browsers(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Browsers")

    def fill(self):
        for ident, title, source, _, note in catalog.BROWSERS:
            where = "Debian" if source == "debian" else "Flathub"
            install = ui.button("Install", lambda i=ident, t=title, w=where: self.task(
                "Installing %s from %s..." % (t, w), "%s is installed." % t,
                lambda: catalog.install_browser(i)))
            if catalog.browser_installed(ident):
                install.set_label("Installed")
                install.set_sensitive(False)
            self.rows.add(ui.row(title, "%s. From %s." % (note, where), install))


if __name__ == "__main__":
    raise SystemExit(ui.main("Browsers", Browsers))
