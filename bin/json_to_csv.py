#!/usr/bin/env python3

"""Read json and make a csv from it.

Takes the union of all columns encountered.
Reads it all into memory first.
"""

import csv
import json
import sys


def main():
    # Grab the fields, in the order first seen
    fields = {}
    infos = []
    for line in sys.stdin:
        info = json.loads(line)
        assert isinstance(info, dict), "json.loads should make a dict"
        fields.update(dict.fromkeys(info))
        infos.append(info)

    writer = csv.writer(sys.stdout)
    writer.writerow(fields)
    for info in infos:
        writer.writerow([info[field] for field in fields])


if __name__ == "__main__":
    main()
