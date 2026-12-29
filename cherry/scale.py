"""At login in a virtual machine: double the interface size on a high-resolution screen."""
import re
import subprocess


def wanted(xrandr):
    found = re.search(r"current (\d+) x (\d+)", xrandr)
    return 2 if found and int(found.group(1)) >= 2400 else 0  # 0 = automatic


def main():
    if subprocess.run(["systemd-detect-virt", "--vm", "--quiet"]).returncode:
        return
    screen = subprocess.run(["xrandr", "--current"], capture_output=True, text=True).stdout
    if wanted(screen) == 2:
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface",
                        "scaling-factor", "2"])


if __name__ == "__main__":
    main()
