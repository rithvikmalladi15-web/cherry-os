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


# Mint's neutral greys become Cherry's slate (design/README.md): grey level -> color
SLATE = ((0x00, (0x00, 0x00, 0x00)), (0x22, (0x1b, 0x1e, 0x25)), (0x2e, (0x23, 0x27, 0x30)),
         (0x38, (0x2c, 0x31, 0x3c)), (0x48, (0x3a, 0x40, 0x4d)), (0xa8, (0xa9, 0xb0, 0xbf)),
         (0xde, (0xe6, 0xe8, 0xec)), (0xff, (0xff, 0xff, 0xff)))
GREY = re.compile(r"#[0-9a-fA-F]{6}\b|rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+")


def slate(text):
    def tint(match):
        found = match.group(0)
        if found[0] == "#":
            parts = rgb(found)
        else:
            parts = [int(n) for n in re.findall(r"\d+", found.split("(")[1])]
        if max(parts) - min(parts) > 10:
            return found  # a real color, not a grey
        level = sum(parts) // 3
        for (low, a), (high, b) in zip(SLATE, SLATE[1:]):
            if level <= high:
                t = (level - low) / (high - low)
                new = [round(x + (y - x) * t) for x, y in zip(a, b)]
                break
        if found[0] == "#":
            return "#%02x%02x%02x" % tuple(new)
        return found.split("(")[0] + "(%d, %d, %d" % tuple(new)
    return GREY.sub(tint, text)


# Workspace switcher as drawn on design/project/Desktop.dc.html.
PANEL_CSS = """
.workspace-switcher { spacing: 4px; }
.workspace-button { width: 24px; height: 18px; height: 18px; border: 1px solid rgba(141, 149, 168, 0.45);
  border-radius: 4px; background-color: transparent; font-size: 11px; }
.workspace-button:outlined { background-color: %(accent)s; border-color: %(accent)s; color: #F4F5F7; }
"""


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
            if "Dark" in new_name and name.endswith((".css", "rc", ".xml")):
                out = slate(out)
            if name == "cinnamon.css":
                out += PANEL_CSS % {"accent": new}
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
