# Cherry OS

Debian 13 and Cinnamon. Calm, private, quiet by default. Plan: [docs/PLAN.md](docs/PLAN.md).

Cherry is moving to a from-source (Linux From Scratch) build; see the plan.
The `iso/` folder is an earlier Debian prototype.

## Prototype build

    sudo apt install live-build git python3 pysassc
    sudo sh scripts/build.sh      # Debian 13 x86-64; ISO lands in build/iso/

Tests: `python3 -m unittest discover -s tests`
