#!/usr/bin/env python3
#
# usage: docker_descendants.py <image_id> ...
#
# From https://gist.github.com/altaurog/21ea7afe578a523e3dfe8d8a746f1e7d
# See also https://stackoverflow.com/a/39337542

import sys
from subprocess import check_output


def main(images):
    image_ids = set(images)
    all_images = docker_images("--all", "--quiet")
    all_links = list(parse_links(docker_links(all_images)))
    descendants = desc(image_ids, all_links)
    prefixes = [descendant[:12] for descendant in descendants]
    return [
        line for line in docker_images() if any(prefix in line for prefix in prefixes)
    ]


def parse_links(lines):
    for line in reversed(list(lines)):
        yield [image_id.replace("sha256:", "") for image_id in line.split()]


def desc(image_ids, links):
    if links:
        link, *tail = links
        if len(link) > 1:
            image_id, parent_id = link
            if any(parent_id.startswith(known_id) for known_id in image_ids):
                return desc(image_ids | {image_id}, tail)
        return desc(image_ids, tail)
    return image_ids


def docker_links(images):
    cmd = ["docker", "inspect", "--format={{.Id}} {{.Parent}}"]
    return run(cmd + images)


def docker_images(*args):
    return run(["docker", "images", *args])


def run(cmd):
    return check_output(cmd, universal_newlines=True).splitlines()


if __name__ == "__main__":
    print("\n".join(main(sys.argv[1:])))
