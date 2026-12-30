const Applet = imports.ui.applet;
const Util = imports.misc.util;

class CherryMenu extends Applet.TextIconApplet {
    constructor(orientation, height, id) {
        super(orientation, height, id);
        this.set_applet_icon_name("cherry");
        this.set_applet_label("Menu");
        this.set_applet_tooltip("Menu (Super key)");
    }

    on_applet_clicked() {
        Util.spawn(["cherry-menu"]);
    }
}

function main(metadata, orientation, height, id) {
    return new CherryMenu(orientation, height, id);
}
