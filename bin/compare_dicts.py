#!/usr/bin/env python

"""Compare a java map to a python dict.

Example usage:

$ bin/compare_dicts.py file1 file2

This is pretty hacky.
It doesn't deal with some punctuation, especially quotes and commas.
"""

import argparse
from collections import defaultdict

from parse_dict import _match_largest_dict

FLOAT_COMPARE = True


def print_key_differences(the_dict1, the_dict2):
    print(f"{len(the_dict1)} entries in dict1")
    print(f"{len(the_dict2)} entries in dict2")
    if the_dict1.keys() == the_dict2.keys():
        print("same keys")
    else:
        set1 = set(the_dict1.keys()) - set(the_dict2.keys())
        print(f"{len(set1)} keys in dict1 not in dict2: {set1}")
        set2 = set(the_dict2.keys()) - set(the_dict1.keys())
        print(f"{len(set2)} keys in dict2 not in dict1: {set2}")
    print()


def compare_value(val1, val2):
    """Return how two values compare: same, close, diff or different.

    >>> compare_value("1.0", "1")
    'same'
    >>> compare_value("1.0", "1.0001")
    'close'
    """
    the_same = "different"
    if FLOAT_COMPARE:
        float1 = float(val1)
        float2 = float(val2)
        if float1 == float2:
            the_same = "same"
        elif abs(float1 - float2) < 0.001:
            the_same = "close"
        else:
            the_same = "diff"
    elif val1 == val2:
        the_same = "same"
    return the_same


def main():
    parser = argparse.ArgumentParser(description="Compare dicts")

    parser.add_argument("file1", help="File 1")
    parser.add_argument("file2", help="File 2")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    with open(args.file1, encoding="utf-8") as file1:
        the_dict1 = _match_largest_dict(file1)
    with open(args.file2, encoding="utf-8") as file2:
        the_dict2 = _match_largest_dict(file2)

    print_key_differences(the_dict1, the_dict2)

    same_dict = defaultdict(int)
    output = defaultdict(str)
    keys_in_common = set(the_dict1.keys()).intersection(set(the_dict2.keys()))
    for key in keys_in_common:
        the_same = compare_value(the_dict1[key], the_dict2[key])
        same_dict[the_same] += 1
        output[the_same] += (
            f"{key} = {the_dict1[key]} = {the_dict2[key]}  ({the_same})\n"
        )

    for key in sorted(same_dict.keys()):
        print(f"{same_dict[key]} values {key}")
    print()

    for key in sorted(same_dict.keys()):
        if args.verbose or (key not in ("same", "close")):
            print(f"** {same_dict[key]} {key} values:\n\n{output[key]}")


if __name__ == "__main__":
    main()
