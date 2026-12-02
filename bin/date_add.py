#!/usr/bin/env python3

"""Add days to a date, print the new date.

Can use negative numbers.

Usage: date_add.py 2016-07-01 -27
2016-06-04
"""

import sys
from datetime import datetime, timedelta


def main():
    print(
        datetime.strptime(sys.argv[1], "%Y-%m-%d").date() + timedelta(int(sys.argv[2]))
    )


if __name__ == "__main__":
    main()
