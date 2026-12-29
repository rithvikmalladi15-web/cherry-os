"""Run a program with a memory and CPU cap, in a systemd user scope."""
import argparse
import re
import subprocess
import sys

import userconfig


def properties(memory="", cpu=0):
    found = []
    if memory:
        if not re.fullmatch(r"[1-9]\d*[KMGT]", memory):
            raise ValueError("memory looks like 500M or 2G")
        found += ["-p", "MemoryMax=" + memory, "-p", "MemorySwapMax=0"]
    if cpu:
        if not 0 < cpu <= 6400:
            raise ValueError("cpu is a percent of one core")
        found += ["-p", "CPUQuota=%d%%" % cpu]
    if not found:
        raise ValueError("no limit given (--memory, --cpu, or [limits] in config.toml)")
    return found


def command(program, memory="", cpu=0):
    return ["systemd-run", "--user", "--scope", "--quiet", "--collect"] \
        + properties(memory, cpu) + ["--"] + list(program)


def main(argv=None):
    saved = userconfig.load()["limits"]
    parser = argparse.ArgumentParser(prog="cherry-limit")
    parser.add_argument("--memory", default=saved["memory"], help="e.g. 2G")
    parser.add_argument("--cpu", type=int, default=saved["cpu"], help="percent of one core")
    parser.add_argument("program", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    program = args.program[1:] if args.program[:1] == ["--"] else args.program
    if not program:
        parser.error("say which program to run")
    try:
        check = subprocess.run(command(["true"], args.memory, args.cpu), capture_output=True)
        if check.returncode:
            raise ValueError("this system cannot apply the limit; not starting the program")
        return subprocess.call(command(program, args.memory, args.cpu))
    except (ValueError, OSError) as error:
        print("cherry-limit: %s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
