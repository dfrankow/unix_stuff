#!/usr/bin/env python3

"""Read a .csv file as a pandas dataframe, and print the records as json"""

import sys

import pandas as pd


def main():
    df = pd.read_csv(sys.stdin)
    for _, row in df.iterrows():
        print(row.to_json())


if __name__ == "__main__":
    main()
