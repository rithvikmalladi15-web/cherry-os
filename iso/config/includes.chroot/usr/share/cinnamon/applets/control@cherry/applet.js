const Applet = imports.ui.applet;
const Mainloop = imports.mainloop;
const Util = imports.misc.util;

const NAMES = { "balanced": "Balanced", "performance": "Gaming", "power-saver": "Power saver" };

class CherryControl extends Applet.TextIconApplet {
    constructor(orientation, height, id) {
        super(orientation, height, id);
        this.set_applet_icon_symbolic_name("preferences-system");
        this.set_applet_tooltip("Control Center");
        this.set_applet_label("");
        this.refresh();
        this.timer = Mainloop.timeout_add_seconds(10, () => { this.refresh(); return true; });
    }

    refresh() {
        Util.spawnCommandLineAsyncIO("powerprofilesctl get", (out) => {
            this.set_applet_label(NAMES[(out || "").trim()] || "");
        });
    }

    on_applet_clicked() {
        Util.spawn(["cherry-control"]);
    }

    on_applet_removed_from_panel() {
        Mainloop.source_remove(this.timer);
    }
}

function main(metadata, orientation, height, id) {
    return new CherryControl(orientation, height, id);
}
