"""At login in a virtual machine: a fixed sharp resolution at double size.

The screen is not resized with the window (that glitched and crashed Cinnamon);
the VM viewer scales the picture instead.
"""
import re
import subprocess

WIDTH, HEIGHT = 2560, 1600  # 1280x800 at 2x, the size of the design boards


def pick(xrandr):
    """The connected output, if it offers the wanted mode."""
    output = None
    for line in xrandr.splitlines():
        if not line.startswith(" "):
            found = re.match(r"(\S+) connected", line)
            output = found.group(1) if found else None
        elif output and line.split()[0] == "%dx%d" % (WIDTH, HEIGHT):
            return output
    return None


def main():
    if subprocess.run(["systemd-detect-virt", "--vm", "--quiet"]).returncode:
        return
    screen = subprocess.run(["xrandr", "--current"], capture_output=True, text=True).stdout
    output = pick(screen)
    if output:
        subprocess.run(["xrandr", "--output", output, "--mode", "%dx%d" % (WIDTH, HEIGHT)],
                       check=True)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface",
                        "scaling-factor", "2"])


if __name__ == "__main__":
    main()
