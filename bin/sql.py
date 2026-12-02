#!/usr/bin/env python3

"""Run a SQL statement on a text file.

The text file is referred to as the 'data' table in the SQL statement.

Examples:

sql.py --file stats.usmen.tsv --sql 'select avg(`q2.rate`) from data'
"""

import argparse
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--file", required=True)
    parser.add_argument("--sql", required=True)
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--log-sqlite-commands", action="store_true")
    args = parser.parse_args()

    if "data" not in args.sql:
        print(
            "WARNING: SELECT statement probably should refer to 'data' table",
            file=sys.stderr,
        )

    # Copy all but the header line into a new file so that sqlite3 can import
    # the data without the header.
    with (
        open(args.file, encoding="utf-8") as infile,
        tempfile.NamedTemporaryFile("w", encoding="utf-8") as datafile,
        tempfile.NamedTemporaryFile("w", encoding="utf-8") as cmdfile,
    ):
        headers = infile.readline().rstrip().split()
        datafile.writelines(infile)
        datafile.flush()
        if args.debug:
            print(datafile.name)
            subprocess.run(["cat", datafile.name], check=True)

        # Create columns with NUMERIC affinity so that if they are numbers,
        # SQL queries will treat them as such.
        create_statement = (
            "CREATE TABLE data ("
            + ",".join(f"`{header}` NUMERIC" for header in headers)
            + ");"
        )
        cmdfile.write(
            "\n".join(
                [
                    create_statement,
                    ".separator '\t'",
                    f".import '{datafile.name}' data",
                    ".header on",
                    args.sql + ";",
                ]
            )
            + "\n"
        )
        cmdfile.flush()
        if args.debug or args.log_sqlite_commands:
            subprocess.run(["cat", cmdfile.name], check=True)
        with open(cmdfile.name, encoding="utf-8") as commands:
            subprocess.run(["sqlite3"], stdin=commands, check=True)


if __name__ == "__main__":
    main()
