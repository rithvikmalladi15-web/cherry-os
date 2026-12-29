#!/usr/bin/env python3
"""Turn a built mint-themes tree into the Cherry themes.

usage: build_theme.py MINT_THEMES_DIR DEST_THEMES_DIR
Run generate-themes.py in MINT_THEMES_DIR first.
"""
import os
import re
import shutil
import sys

# Cherry accent -> (Mint-Y variant, new color)
ACCENTS = {
    "Cherry": ("Red", "#d2042d"),
    "Green": ("Teal", "#257a43"),
    "Blue": ("Blue", "#1f6fd0"),
    "Violet": ("Purple", "#7c4dbe"),
    "Amber": ("Orange", "#a8530f"),
}


def rgb(color):
    return [int(color[i:i + 2], 16) for i in (1, 3, 5)]


def recolor(text, old, new):
    text = re.sub(re.escape(old), new, text, flags=re.IGNORECASE)
    pattern = r"(rgba?\(\s*)%d\s*,\s*%d\s*,\s*%d(?=\s*[,)])" % tuple(rgb(old))
    return re.sub(pattern, lambda m: m.group(1) + "%d, %d, %d" % tuple(rgb(new)), text)


# Mint keeps "suggested" buttons green in every variant; Cherry uses the accent.
SUGGESTED = "#6DB442"


def make_theme(source, target, old, new):
    """Copy a theme, recolor its text files and rename it. Returns files recolored."""
    shutil.copytree(source, target)
    changed = 0
    old_name, new_name = os.path.basename(source), os.path.basename(target)
    for root, _, files in os.walk(target):
        for name in files:
            path = os.path.join(root, name)
            with open(path, "rb") as f:
                data = f.read()
            if b"\0" in data:
                continue
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                continue
            out = recolor(text, old, new)
            changed += out != text
            out = recolor(out, SUGGESTED, new)
            if name == "index.theme":
                out = out.replace(old_name, new_name)
            if out != text:
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(out)
    return changed


def build(mint_dir, dest, colors):
    """colors maps a Mint-Y variant name to the hex color upstream uses for it."""
    themes = os.path.join(mint_dir, "usr", "share", "themes")
    for accent, (variant, new) in ACCENTS.items():
        for mode, prefix in (("Dark", "Mint-Y-Dark"), ("Light", "Mint-Y")):
            name = "Cherry-%s" % mode
            if accent != "Cherry":
                name += "-" + accent
            source = os.path.join(themes, "%s-%s" % (prefix, variant))
            if not os.path.isdir(source):
                raise SystemExit("missing upstream theme: " + source)
            if not make_theme(source, os.path.join(dest, name), colors[variant], new):
                raise SystemExit("nothing recolored in %s; upstream colors changed" % name)
            print("built", name)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    mint_dir, dest = sys.argv[1:]
    sys.path.insert(0, os.path.abspath(mint_dir))
    import constants  # from mint-themes
    build(mint_dir, dest, constants.y_hex_colors1)


if __name__ == "__main__":
    main()
