"""Bandwidth limit with tc. Run as root: netlimit.py set DOWN UP (Mbit, 0 = no limit) | off."""
import subprocess
import sys


def interface(routes):
    words = routes.split()
    return words[words.index("dev") + 1] if "dev" in words else None


def commands(dev, down, up):
    """(command, may_fail) pairs: clear first, then add what was asked for."""
    tc = "tc qdisc"
    found = [("%s del dev %s root" % (tc, dev), True),
             ("%s del dev %s ingress" % (tc, dev), True)]
    if up:
        found.append(("%s add dev %s root tbf rate %dmbit burst 64kb latency 400ms"
                      % (tc, dev, up), False))
    if down:
        found.append(("%s add dev %s handle ffff: ingress" % (tc, dev), False))
        found.append(("tc filter add dev %s parent ffff: protocol all u32 match u32 0 0 "
                      "police rate %dmbit burst 128k drop" % (dev, down), False))
    return [(command.split(), may_fail) for command, may_fail in found]


def main(args):
    if args[:1] == ["off"]:
        down = up = 0
    elif len(args) == 3 and args[0] == "set" and args[1].isdigit() and args[2].isdigit():
        down, up = int(args[1]), int(args[2])
        if max(down, up) > 100000:
            raise SystemExit("That limit is too high.")
    else:
        raise SystemExit("usage: netlimit set DOWN UP | off")
    dev = interface(subprocess.run(["ip", "route", "show", "default"],
                                   capture_output=True, text=True).stdout)
    if not dev:
        raise SystemExit("No network connection found.")
    for command, may_fail in commands(dev, down, up):
        done = subprocess.run(command, capture_output=True, text=True)
        if done.returncode and not may_fail:
            raise SystemExit(done.stderr.strip())


if __name__ == "__main__":
    main(sys.argv[1:])
