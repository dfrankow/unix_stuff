#!/usr/bin/env python3

"""Print the HTML on stdin with every attribute removed."""

import sys

from lxml import etree, html
from lxml_html_clean import Cleaner


def main():
    document_root = html.fromstring(sys.stdin.read())
    cleaner = Cleaner(safe_attrs_only=True, safe_attrs=frozenset())
    cleansed = cleaner.clean_html(document_root)
    print(etree.tostring(cleansed, encoding="unicode", pretty_print=False))


if __name__ == "__main__":
    main()
