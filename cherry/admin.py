"""The one privileged helper, started through pkexec. Fixed list of actions only."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import adblock  # noqa: E402
import catalog  # noqa: E402

PAUSE_MINUTES = 15
TIMER = "cherry-adblock-resume-timer"
PACK_STATE = os.path.join(adblock.STATE_DIR, "pack-packages.json")
USAGE = ("usage: cherry-admin pack-install ID | pack-remove ID | browser-install ID | "
         "adblock on|off|pause|resume")


def apt(*arguments):
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    subprocess.run(["apt-get", "-y"] + list(arguments), check=True, env=env)


def stop_timer():
    subprocess.run(["systemctl", "stop", TIMER + ".timer"], capture_output=True)


def pack_install(ident):
    wanted = catalog.load_packs()[ident]["apt"]
    if not wanted:
        return
    state = catalog.read_json(PACK_STATE)
    new = [p for p in wanted if not catalog.apt_installed(p)]
    apt("update")
    state[ident] = sorted(set(state.get(ident, [])) | set(new))
    catalog.write_json(PACK_STATE, state)
    apt("install", *wanted)


def pack_remove(ident):
    """Remove only what this pack added and no other installed pack lists."""
    packs = catalog.load_packs()
    packs[ident]
    state = catalog.read_json(PACK_STATE)
    mine = state.pop(ident, [])
    shared = {p for other in state if other in packs for p in packs[other]["apt"]}
    doomed = [p for p in mine if p in packs[ident]["apt"] and p not in shared
              and catalog.apt_installed(p)]
    if doomed:
        apt("remove", *doomed)
    catalog.write_json(PACK_STATE, state)


def browser_install(ident):
    _, _, source, package, _ = catalog.browser(ident)
    if source != "debian":
        raise ValueError("not a Debian browser")
    apt("update")
    apt("install", package)


def block(action):
    blocker = adblock.Blocker()
    if action == "on":
        stop_timer()
        blocker.on()
    elif action == "off":
        stop_timer()
        blocker.off()
    elif action == "resume":
        blocker.resume()
    elif action == "pause":
        stop_timer()
        # Schedule the resume first: if that fails, blocking simply stays on.
        subprocess.run(["systemd-run", "--unit=" + TIMER,
                        "--on-active=%dm" % PAUSE_MINUTES,
                        "/usr/bin/cherry-admin", "adblock", "resume"], check=True)
        blocker.pause()
    else:
        raise ValueError(USAGE)


ACTIONS = {"pack-install": pack_install, "pack-remove": pack_remove,
           "browser-install": browser_install, "adblock": block}


def main(argv):
    if len(argv) != 2 or argv[0] not in ACTIONS:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        ACTIONS[argv[0]](argv[1])
    except KeyError:
        print("cherry-admin: unknown name: %s" % argv[1], file=sys.stderr)
        return 1
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print("cherry-admin: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
