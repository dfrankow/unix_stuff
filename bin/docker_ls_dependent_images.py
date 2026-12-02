#!/usr/bin/env python3

import sys


def desc(image_ids, links):
    if links:
        (image_id, parent_id), *tail = links
        if any(parent_id.startswith(known_id) for known_id in image_ids):
            return desc(image_ids | {image_id}, tail)
    return image_ids


def gen_links(lines):
    for line in reversed(list(lines)):
        yield [image_id.replace("sha256:", "") for image_id in line.split()]


def main():
    links = list(gen_links(sys.stdin.readlines()))
    print("\n".join(desc({sys.argv[1]}, links)))


if __name__ == "__main__":
    main()
