"""Optional packs. Nothing is installed until you press Install."""
import catalog
import ui


class Packs(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Packs")

    def fill(self):
        state = catalog.read_json(catalog.state_file())
        for ident, pack in catalog.load_packs().items():
            name = pack["name"]
            installed = catalog.pack_installed(pack)
            buttons = []
            if not installed:
                buttons.append(ui.button("Install", lambda i=ident, n=name: self.task(
                    "Installing %s. This can take a while..." % n, "%s is installed." % n,
                    lambda: catalog.install_pack(i))))
            if installed or ident in state:
                buttons.append(ui.button("Remove", lambda i=ident, n=name: self.task(
                    "Removing %s..." % n, "%s: what this pack added was removed." % n,
                    lambda: catalog.remove_pack(i))))
            sources = [s for s, items in (("Debian", pack["apt"]), ("Flathub", pack["flatpak"]))
                       if items]
            note = "%s From %s." % (pack["summary"], " and ".join(sources))
            self.rows.add(ui.row(name, note, *buttons))


if __name__ == "__main__":
    raise SystemExit(ui.main("Packs", Packs))
