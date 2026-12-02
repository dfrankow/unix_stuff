#!/usr/bin/env python3

"""
Print common sequences from space-separated input lines.

Output is (tab-separated):

sequence #-lines-with-sequence
"""

import sys
from collections import defaultdict

# Use one of these
TOPN_THRESHOLD: int | None = None
COUNT_THRESHOLD = 1000


def generate_ngrams(items, n):
    if len(items) < n:
        yield tuple(items)
    else:
        # sliding window
        for idx in range(len(items) - n):
            yield tuple(items[idx : (idx + n)])


def main():
    # common 5-grams
    the_map = defaultdict(int)
    for line in sys.stdin:
        # all N-grams, but only one counted per line
        line_ngrams = set(generate_ngrams(line.strip().split(" "), 5))
        for ngram in line_ngrams:
            the_map[" ".join(ngram)] += 1

    the_threshold = None
    if TOPN_THRESHOLD:
        # get the most common
        top_counts = sorted(the_map.values(), reverse=True)
        if len(top_counts) > TOPN_THRESHOLD:
            top_counts = top_counts[:TOPN_THRESHOLD]
    else:
        the_threshold = COUNT_THRESHOLD

    entries = []
    for entry, count in the_map.items():
        if the_threshold is None or count >= the_threshold:
            entries.append((entry, count))

    for entry, count in sorted(entries, key=lambda x: x[1], reverse=True):
        print("\t".join(map(str, [entry, count])))


if __name__ == "__main__":
    main()
