"""Context workspaces: jump to a workspace and open the apps that belong there.

    [context.school]
    workspace = 2
    apps = ["firefox-esr", "gnome-text-editor"]
    preset = "focus"
"""
import shlex
import shutil
import subprocess
import sys

import userconfig


def plan(config, name):
    """Return (workspace index or None, [argv], preset or None). Raises ValueError."""
    contexts = config.get("context")
    entry = contexts.get(name) if isinstance(contexts, dict) else None
    if not isinstance(entry, dict):
        raise ValueError("no context called %s in config.toml" % name)
    number, apps, preset = entry.get("workspace"), entry.get("apps", []), entry.get("preset")
    if number is not None and (type(number) is not int or number < 1):
        raise ValueError("workspace is a number, starting at 1")
    if not isinstance(apps, list) or not all(isinstance(a, str) and a.strip() for a in apps):
        raise ValueError("apps is a list of commands")
    if preset is not None and not isinstance(preset, str):
        raise ValueError("preset is a name")
    return (None if number is None else number - 1), [shlex.split(a) for a in apps], preset


def open_context(name):
    workspace, apps, preset = plan(userconfig.load(), name)
    if workspace is not None:
        if not shutil.which("wmctrl") or subprocess.run(["wmctrl", "-s", str(workspace)]).returncode:
            print("cherry-context: could not switch workspace", file=sys.stderr)
    if preset:
        userconfig.apply_preset(preset)
    for argv in apps:
        try:
            subprocess.Popen(argv, start_new_session=True)
        except OSError as error:
            print("cherry-context: %s: %s" % (argv[0], error), file=sys.stderr)


def main(argv):
    if len(argv) != 1:
        names = userconfig.load().get("context")
        print("usage: cherry-context NAME\nyours: %s" % ", ".join(names if isinstance(names, dict) else []))
        return 2
    try:
        open_context(argv[0])
    except (OSError, ValueError) as error:
        print("cherry-context: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
