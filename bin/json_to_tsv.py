#!/usr/bin/env python3

"""Read json and make a tsv from it.

Takes the union of all columns encountered.
Reads it all into memory first.

Could use jq instead.  See https://github.com/jqlang/jq.
"""

import json
import sys

SEPARATOR = "\t"


def main():
    # Grab the fields, in the order first seen
    fields = {}
    infos = []
    for line in sys.stdin:
        info = json.loads(line)
        assert isinstance(info, dict), (
            f"json.loads should make a dict, but it's a {type(info)}"
        )
        fields.update(dict.fromkeys(info))
        infos.append(info)

    print(SEPARATOR.join(fields))
    for info in infos:
        vals = [str(info[field]) for field in fields]
        assert not any(SEPARATOR in val for val in vals), (
            "value cannot contain separator"
        )
        print(SEPARATOR.join(vals))


if __name__ == "__main__":
    main()
