#!/usr/bin/env python3

"""Check that a YAML file, or stdin, parses."""

# from https://stackoverflow.com/a/20420243
import sys

import yaml


def main():
    if len(sys.argv) == 2:
        with open(sys.argv[1], encoding="utf-8") as the_file:
            yaml.safe_load(the_file)
    else:
        yaml.safe_load(sys.stdin)
    print("ok")


if __name__ == "__main__":
    main()
