#!/usr/bin/env python3

"""Use Python's csv package to translate CSV files to tab-separated newline-delimited.

Removes tabs and newlines.
"""

import csv
import re
import sys


def main():
    # This encoding is more tolerant than utf-8:
    # sys.stdin.reconfigure(encoding='cp1252')

    # See also https://stackoverflow.com/a/15063941
    csv.field_size_limit(sys.maxsize)

    for row in csv.reader(sys.stdin, delimiter=","):
        print("\t".join(re.sub(r"[\t\r\n]", " ", field) for field in row))


if __name__ == "__main__":
    main()
