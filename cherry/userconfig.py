"""~/.config/cherry: config.toml, hooks, presets and plugins.

Anything that runs, or that names commands, must be a regular file owned by you
and not writable by others. A broken config falls back to defaults."""
import os
import re
import shutil
import stat
import subprocess
import sys
import time

HOME = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cherry")
SHIPPED = "/usr/share/cherry/presets"
HOOKS = ("on-game-start", "on-game-exit", "on-mode-change")
DEFAULTS = {"limits": {"memory": "", "cpu": 0}, "heavy": {"memory_mb": 800, "cpu": 60}}
PRESET_KEYS = {"do-not-disturb": ("org.cinnamon.desktop.notifications", "display-notifications", True),
               "night-light": ("org.cinnamon.settings-daemon.plugins.color", "night-light-enabled", False),
               "animations": ("org.cinnamon", "desktop-effects", False)}
MODES = ("power-saver", "balanced", "performance")


def trusted(path):
    try:
        info = os.lstat(path)
        parent = os.stat(os.path.dirname(os.path.abspath(path)))
    except OSError:
        return False
    return (stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and not info.st_mode & 0o022
            and parent.st_uid in (0, os.getuid()) and not parent.st_mode & 0o022)


def _value(text):
    text = text.strip()
    if text in ("true", "false"):
        return text == "true"
    if len(text) > 1 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    if text.startswith("[") and text.endswith("]"):
        items = re.findall(r"\"[^\"]*\"|'[^']*'|[^,\s][^,]*", text[1:-1])
        return [_value(i) for i in items]
    return float(text) if "." in text else int(text)


def _simple_toml(text):
    """Enough TOML for our files on Pythons without tomllib. Raises ValueError."""
    result = table = {}
    for line in text.splitlines():
        line = re.sub(r"""("[^"]*"|'[^']*')|#.*""", lambda m: m.group(1) or "", line).strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            table = result
            for part in line[1:-1].split("."):
                table = table.setdefault(part.strip().strip('"'), {})
        elif "=" in line:
            key, value = line.split("=", 1)
            table[key.strip().strip('"')] = _value(value)
        else:
            raise ValueError("cannot read line: " + line)
    return result


def parse(text):
    try:
        import tomllib
    except ImportError:
        return _simple_toml(text)
    return tomllib.loads(text)


def read(path):
    with open(path, encoding="utf-8") as f:
        return parse(f.read())


def load(home=HOME):
    config = {k: dict(v) for k, v in DEFAULTS.items()}
    path = os.path.join(home, "config.toml")
    if not os.path.lexists(path):
        return config
    if not trusted(path):
        print("cherry: ignoring %s (not yours, or others can write it)" % path, file=sys.stderr)
        return config
    try:
        for key, value in read(path).items():
            if key in DEFAULTS:
                if isinstance(value, dict):
                    config[key].update({k: v for k, v in value.items()
                                        if k in DEFAULTS[key] and type(v) is type(DEFAULTS[key][k])})
            else:
                config[key] = value
    except (OSError, ValueError, AttributeError) as error:
        print("cherry: config.toml ignored: %s" % error, file=sys.stderr)
    return config


def run_file(folder, name, args=(), home=HOME, wait=10):
    if os.path.basename(name) != name:
        return False
    path = os.path.join(home, folder, name)
    if not trusted(path) or not os.access(path, os.X_OK):
        if os.path.lexists(path):
            print("cherry: not running %s (must be yours, executable, not writable by others)" % path,
                  file=sys.stderr)
        return False
    try:
        subprocess.run([path] + list(args), timeout=wait)
    except (OSError, subprocess.SubprocessError) as error:
        print("cherry: %s failed: %s" % (name, error), file=sys.stderr)
        return False
    return True


def hook(name, *args, **kwargs):
    return name in HOOKS and run_file("hooks", name, args, **kwargs)


def preset_commands(data):
    """Turn preset data into fixed commands; unknown keys and values are dropped."""
    commands = []
    for key, value in data.items():
        if key == "mode" and value in MODES:
            commands.append(["powerprofilesctl", "set", value])
        elif key in PRESET_KEYS and isinstance(value, bool):
            schema, setting, inverted = PRESET_KEYS[key]
            commands.append(["gsettings", "set", schema, setting, str(value != inverted).lower()])
    return commands


def apply_preset(name, home=HOME):
    if os.path.basename(name) != name:
        raise ValueError("bad preset name")
    path = os.path.join(home, "presets", name + ".toml")
    if not os.path.isfile(path):
        path = os.path.join(SHIPPED, name + ".toml")
    for command in preset_commands(read(path)):
        if shutil.which(command[0]):
            subprocess.run(command)


def game(command):
    hook("on-game-start", *command[:1])
    try:
        return subprocess.call(command)
    finally:
        hook("on-game-exit", *command[:1])


def watch(interval=5):
    last = None
    while shutil.which("powerprofilesctl"):
        mode = subprocess.run(["powerprofilesctl", "get"], capture_output=True, text=True).stdout.strip()
        if mode and last and mode != last:
            hook("on-mode-change", mode, last)
        last = mode or last
        time.sleep(interval)


def main(argv):
    action, rest = (argv[0], argv[1:]) if argv else ("", [])
    if action == "game" and rest:
        return game(rest)
    if action == "watch":
        watch()
    elif action == "preset" and len(rest) == 1:
        try:
            apply_preset(rest[0])
        except (OSError, ValueError) as error:
            print("cherry: %s" % error, file=sys.stderr)
            return 1
    elif action == "plugin" and rest:
        return 0 if run_file("plugins", rest[0], rest[1:], wait=None) else 1
    else:
        print("usage: cherry-hooks preset NAME | plugin NAME [ARGS] | watch", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
