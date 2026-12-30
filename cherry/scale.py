"""At login in a virtual machine: a fixed sharp resolution at double size.

The screen is not resized with the window (that glitched and crashed Cinnamon);
the VM viewer scales the picture instead.
"""
import re
import subprocess

WIDTH, HEIGHT = 2880, 1800  # 1440x900 at 2x, a 15" MacBook full screen pixel for pixel
MODE = "cherry-%dx%d" % (WIDTH, HEIGHT)


def connected(xrandr):
    found = re.search(r"^(\S+) connected", xrandr, re.M)
    return found.group(1) if found else None


def modeline(cvt):
    """The timing numbers from cvt's Modeline."""
    for line in cvt.splitlines():
        if line.startswith("Modeline"):
            return line.split()[2:]
    return None


def run(*command):
    return subprocess.run(command, capture_output=True, text=True).stdout


def main():
    if subprocess.run(["systemd-detect-virt", "--vm", "--quiet"]).returncode:
        return
    output = connected(run("xrandr", "--current"))
    timing = modeline(run("cvt", str(WIDTH), str(HEIGHT)))
    if not output or not timing:
        return
    run("xrandr", "--newmode", MODE, *timing)  # fails harmlessly if it exists
    run("xrandr", "--addmode", output, MODE)
    if subprocess.run(["xrandr", "--output", output, "--mode", MODE]).returncode == 0:
        run("gsettings", "set", "org.cinnamon.desktop.interface", "scaling-factor", "2")


if __name__ == "__main__":
    main()
