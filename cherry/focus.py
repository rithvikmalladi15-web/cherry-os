"""Focus timer: silence notifications for a while, then put them back."""
import subprocess

import ui

from gi.repository import Gio, GLib


class Focus(ui.Window):
    def __init__(self, app):
        self.left = 0
        self.timer = None
        self.before = True
        self.quiet = Gio.Settings.new("org.cinnamon.desktop.notifications")
        super().__init__(app, "Focus Timer")
        self.connect("destroy", lambda *_: self.stop())

    def fill(self):
        if self.timer:
            self.clock = ui.label(clock(self.left))
            self.clock.get_style_context().add_class("cherry-title")
            self.rows.pack_start(self.clock, False, False, 0)
            self.rows.pack_start(ui.button("Stop", self.finish), False, False, 0)
            return
        self.rows.pack_start(ui.label("Notifications stay quiet until the time is up."),
                             False, False, 0)
        for minutes in (15, 25, 50):
            self.rows.pack_start(ui.button("%d minutes" % minutes,
                                           lambda m=minutes: self.start(m)), False, False, 0)

    def start(self, minutes):
        self.before = self.quiet.get_boolean("display-notifications")
        self.quiet.set_boolean("display-notifications", False)
        self.left = minutes * 60
        self.timer = GLib.timeout_add_seconds(1, self.tick)
        self.refresh()

    def tick(self):
        self.left -= 1
        if self.left > 0:
            self.clock.set_text(clock(self.left))
            return True
        self.finish()
        subprocess.Popen(["notify-send", "-i", "cherry", "Focus time is over", "Take a break."])
        return False

    def stop(self):
        if self.timer:
            if self.left > 0:
                GLib.source_remove(self.timer)
            self.timer = None
            self.quiet.set_boolean("display-notifications", self.before)

    def finish(self):
        self.stop()
        self.refresh()


def clock(seconds):
    return "%d:%02d" % divmod(seconds, 60)


if __name__ == "__main__":
    raise SystemExit(ui.main("Focus", Focus))
