#!/usr/bin/env python3

"""Parse a hive log to get the first and last time a stage was running.
Print the first and last stage times.
"""

import re
import sys
from collections import defaultdict
from datetime import datetime

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
MAPPERS_RE = re.compile(
    r"Hadoop job information for (Stage-\d+): "
    r"number of mappers: (\d+); number of reducers: (\d+)"
)
START_RE = re.compile(r"Starting Job = ([^,]+), Stage = (Stage-\d+)")
PROGRESS_RE = re.compile(
    r"(\d\d\d\d-\d\d-\d\d \d\d:\d\d:\d\d),\d\d\d (Stage-\d+) "
    r"map = \d+%,  reduce = (\d+)%"
)


def parse_log(lines):
    """Return a dict of job name => that job's stage, counts and times."""
    jobs = defaultdict(dict)
    # The current job for each stage.  It could change with lots of jobs.
    job_by_stage = {}
    for line in lines:
        match = MAPPERS_RE.search(line)
        if match:
            jobs[job_by_stage[match[1]]].update(mappers=match[2], reducers=match[3])

        match = START_RE.search(line)
        if match:
            job_by_stage[match[2]] = match[1]
            jobs[match[1]]["stage"] = match[2]

        match = PROGRESS_RE.search(line)
        if match:
            job = jobs[job_by_stage[match[2]]]
            job.setdefault("begin", match[1])
            if int(match[3]) > 0:
                job.setdefault("reduce_begin", match[1])
            job["end"] = match[1]
    return jobs


def hours_between(begin, end):
    elapsed = datetime.strptime(end, DATETIME_FORMAT) - datetime.strptime(
        begin, DATETIME_FORMAT
    )
    return f"{elapsed.total_seconds() / 60.0 / 60:.1f} hours"


def main():
    jobs = parse_log(sys.stdin)
    print("stage\tstart\tend\ttime\treduce_time\tmappers\treducers\tjob")
    started = [(name, job) for name, job in jobs.items() if "begin" in job]
    for name, job in sorted(started, key=lambda item: item[1]["begin"]):
        reduce_hours = (
            hours_between(job["reduce_begin"], job["end"])
            if "reduce_begin" in job
            else ""
        )
        print(
            "\t".join(
                [
                    job["stage"],
                    job["begin"],
                    job["end"],
                    hours_between(job["begin"], job["end"]),
                    reduce_hours,
                    job["mappers"],
                    job["reducers"],
                    name,
                ]
            )
        )


if __name__ == "__main__":
    main()
