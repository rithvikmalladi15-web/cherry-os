"""Ad blocking switch."""
import adblock
import admin
import catalog
import ui

NOTES = {"on": "Blocking is on.", "off": "Blocking is off.",
         "paused": "Paused. It comes back on by itself in %d minutes." % admin.PAUSE_MINUTES}


class Blocking(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Ad Blocking")

    def act(self, action, done):
        self.task("Working...", done, lambda: catalog.run(
            ["pkexec", "/usr/bin/cherry-admin", "adblock", action]))

    def fill(self):
        state = adblock.Blocker().state()
        if state == "on":
            buttons = [ui.button("Pause", lambda: self.act("pause", "Paused.")),
                       ui.button("Update list", lambda: self.act("on", "Done.")),
                       ui.button("Turn off", lambda: self.act("off", "Turned off."))]
        else:
            buttons = [ui.button("Turn on", lambda: self.act("on", "Turned on."))]
            if state == "paused":
                buttons.append(ui.button("Turn off", lambda: self.act("off", "Turned off.")))
        self.rows.add(ui.row("Ads and trackers", NOTES[state], *buttons))
        self.rows.add(ui.label(
            "Turning it on downloads the StevenBlack hosts list from GitHub. "
            "Apps that use their own secure DNS can get past it.", dim=True))


if __name__ == "__main__":
    raise SystemExit(ui.main("AdBlocking", Blocking))
