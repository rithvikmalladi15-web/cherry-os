#!/usr/bin/env python3
"""Writes the Cherry icon theme from the drawings on the design boards."""
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "iso/config/includes.chroot/usr/share/icons/Cherry")

FOLDER = ('<path d="M4 11a4 4 0 014-4h10l5 5h17a4 4 0 014 4v4H4z" fill="#3A404D"/>'
          '<rect x="4" y="16" width="40" height="25" rx="4" fill="#A9B0BF"/>')
LINES = {
    "drive": '<rect x="3" y="7" width="18" height="10" rx="2"/><path d="M7 12h.01M11 12h6"/>',
    "files": '<path d="M3 6.5A1.5 1.5 0 014.5 5H9l2 2.5h8.5A1.5 1.5 0 0121 9v9a1.5 1.5 0 01-1.5 1.5h-15A1.5 1.5 0 013 18z"/>',
    "web": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
    "terminal": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 10l3 2.5L7 15M12.5 15H17"/>',
    "software": '<path d="M5 8h14l-1 12H6zM9 8a3 3 0 016 0"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    "sliders": '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.2 7.8-8 9-4.8-1.2-8-4.5-8-9V6z"/>',
    "eye": '<path d="M3 12s3.5-6 9-6 9 6 9 6-3.5 6-9 6-9-6-9-6z"/><circle cx="12" cy="12" r="2.5"/>',
    "back": '<path d="M9 7L4 12l5 5M4 12h10a6 6 0 016 6"/>',
    "warning": '<path d="M12 4l9 16H3zM12 10v4M12 17h.01"/>',
    "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>',
}
# drawing -> (folder in the theme, icon names it replaces)
ICONS = {
    "folder": ("places", "folder folder-documents folder-download folder-music folder-pictures "
               "folder-videos folder-publicshare folder-templates user-home user-desktop inode-directory"),
    "drive": ("places", "computer"),
    "files": ("apps", "system-file-manager nemo org.Nemo file-manager"),
    "web": ("apps", "web-browser firefox-esr firefox"),
    "terminal": ("apps", "utilities-terminal org.gnome.Terminal gnome-terminal"),
    "software": ("apps", "org.gnome.Software gnome-software system-software-install cherry-step-system-software-install"),
    "settings": ("apps", "preferences-system cinnamon-settings cherry-step-preferences-system"),
    "sliders": ("apps", "preferences-desktop"),
    "shield": ("apps", "security-high gufw cherry-step-security-high"),
    "eye": ("apps", "cherry-privacy"),
    "back": ("apps", "document-revert timeshift cherry-step-document-revert"),
    "warning": ("apps", "software-update-available cherry-step-software-update-available"),
    "lock": ("apps", "cherry-lock"),
}


def svg(drawing):
    if drawing == "folder":
        return '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">%s</svg>\n' % FOLDER
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" '
            'stroke="#8D95A8" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">%s</svg>\n'
            % LINES[drawing])


def main(out=OUT):
    folders = sorted({folder for folder, _ in ICONS.values()})
    for folder in folders:
        os.makedirs(os.path.join(out, "scalable", folder), exist_ok=True)
    for drawing, (folder, names) in ICONS.items():
        for name in names.split():
            with open(os.path.join(out, "scalable", folder, name + ".svg"), "w") as handle:
                handle.write(svg(drawing))
    with open(os.path.join(out, "index.theme"), "w") as handle:
        handle.write("[Icon Theme]\nName=Cherry\nComment=The icons on the Cherry design boards\n"
                     "Inherits=Mint-Y-Grey,Adwaita,hicolor\nDirectories=%s\n"
                     % ",".join("scalable/" + f for f in folders))
        for folder in folders:
            handle.write("\n[scalable/%s]\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\n" % folder)


if __name__ == "__main__":
    main()
