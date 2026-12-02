#!/usr/bin/env python3

"""run a command on a periodic basis and time it"""

import argparse
import shlex
import subprocess
import sys
import time
from datetime import datetime


def run_the_command(cmd):
    before_command_time = time.time()
    ret = subprocess.call(shlex.split(cmd))
    status = "ok" if ret == 0 else f"return code {ret}"

    curtime = time.time()
    curtimestamp = datetime.fromtimestamp(curtime).strftime("%c")
    runtime = curtime - before_command_time

    print(
        "\t".join(map(str, ["STATUS:", curtime, curtimestamp, runtime, cmd, status])),
        file=sys.stderr,
    )


def parse_every(text):
    """Return a period such as '20m' or '1s' in seconds.

    >>> parse_every("20m")
    1200
    >>> parse_every("1s")
    1
    """
    if text.endswith("m"):
        return int(text[:-1]) * 60
    if text.endswith("s"):
        return int(text[:-1])
    raise argparse.ArgumentTypeError(
        "must be a number of minutes, e.g. '20m', or number of seconds, e.g., '1s'"
    )


def main():
    parser = argparse.ArgumentParser(description="Run a command on a periodic basis")
    parser.add_argument("command")
    parser.add_argument("--every", dest="every_seconds", type=parse_every)
    args = parser.parse_args()

    if not args.every_seconds:
        run_the_command(args.command)
    else:
        every_seconds = args.every_seconds
        last_time = time.time()
        while True:
            run_the_command(args.command)
            while (time.time() - last_time) < every_seconds:
                # sleep until we're back on the every_seconds schedule
                time.sleep((last_time + every_seconds) - time.time())
            last_time += every_seconds


if __name__ == "__main__":
    main()
