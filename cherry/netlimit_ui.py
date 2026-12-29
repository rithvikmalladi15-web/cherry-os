"""Window for the bandwidth limit."""
import subprocess

import ui

from gi.repository import Gtk


def apply(*args):
    done = subprocess.run(["pkexec", "python3", "/usr/lib/cherry/netlimit.py", *args],
                          capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr.strip() or "Not allowed.")


class NetLimit(ui.Window):
    def __init__(self, app):
        super().__init__(app, "Bandwidth Limit")

    def fill(self):
        boxes = []
        for title in ("Download (Mbit/s, 0 = no limit)", "Upload (Mbit/s, 0 = no limit)"):
            spin = Gtk.SpinButton.new_with_range(0, 10000, 1)
            self.rows.pack_start(ui.row(title, "", spin), False, False, 0)
            boxes.append(spin)

        def start():
            values = [str(box.get_value_as_int()) for box in boxes]
            self.task("Applying…", "Limit set until restart.", lambda: apply("set", *values))

        self.rows.pack_start(ui.row(
            "Limit this connection", "Applies to every app.",
            ui.button("Apply", start),
            ui.button("Remove", lambda: self.task("Removing…", "Limit removed.",
                                                  lambda: apply("off")))), False, False, 0)


if __name__ == "__main__":
    raise SystemExit(ui.main("NetLimit", NetLimit))
