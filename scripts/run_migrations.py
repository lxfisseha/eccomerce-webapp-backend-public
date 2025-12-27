#!/usr/bin/env python3
"""Run Alembic migrations from a script.

Usage:

# Run default upgrade to head
python scripts/run_migrations.py

# Run a custom alembic command (passed as a single string)
python scripts/run_migrations.py --command "upgrade head"
"""

import argparse
import subprocess
import shlex


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run alembic migrations")
    parser.add_argument("--command", default=None, help="A custom alembic command string, e.g. 'upgrade head' or 'revision --autogenerate -m \"msg\"'")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.command:
        cmd = ["alembic"] + shlex.split(args.command)
    else:
        cmd = ["alembic", "upgrade", "head"]

    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
