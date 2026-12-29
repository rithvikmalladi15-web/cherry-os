# Cherry OS

Debian 13 and Cinnamon. Calm, private, quiet by default. Plan: [docs/PLAN.md](docs/PLAN.md).

Cherry 1.0 beta is built on Debian 13; see `iso/`. A from-source build (`lfs/`) is paused.

## Prototype build

    sudo apt install live-build git python3 pysassc
    sudo sh scripts/build.sh      # Debian 13 x86-64; ISO lands in build/iso/

Tests: `python3 -m unittest discover -s tests`
