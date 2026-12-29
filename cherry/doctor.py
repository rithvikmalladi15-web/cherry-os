"""cherry doctor: read-only health checks. The report holds no names or paths."""
import os
import shutil
import subprocess
import sys


def disk(free, total):
    ok = free / total > 0.10
    return ok, "Disk: %.0f GB free of %.0f GB" % (free / 1e9, total / 1e9)


def memory(meminfo):
    values = dict(l.split(":", 1) for l in meminfo.splitlines() if ":" in l)
    total, free = (int(values[k].split()[0]) for k in ("MemTotal", "MemAvailable"))
    return free / total > 0.10, "Memory: %.1f GB available of %.1f GB" % (free / 1e6, total / 1e6)


def firewall(conf):
    ok = any(l.strip().lower() == "enabled=yes" for l in conf.splitlines())
    return ok, "Firewall: on" if ok else "Firewall: off"


def services(failed):
    names = [l.split()[0] for l in failed.splitlines() if l.strip()]
    return not names, "Failed services: " + (", ".join(names) or "none")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def checks():
    def failed():
        return services(subprocess.run(
            ["systemctl", "--failed", "--plain", "--no-legend"],
            capture_output=True, text=True, check=True, timeout=20).stdout)

    def space():
        usage = shutil.disk_usage(os.path.expanduser("~"))
        return disk(usage.free, usage.total)

    for name, check in (("Disk", space),
                        ("Memory", lambda: memory(read("/proc/meminfo"))),
                        ("Firewall", lambda: firewall(read("/etc/ufw/ufw.conf"))),
                        ("Services", failed)):
        try:
            yield check()
        except (OSError, ValueError, KeyError, ZeroDivisionError, subprocess.SubprocessError):
            yield False, "%s: could not check" % name


def report():
    return "\n".join("%s  %s" % ("ok  " if ok else "WARN", text) for ok, text in checks())


if __name__ == "__main__":
    print(report())
    sys.exit(0)
