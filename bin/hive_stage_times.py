#!/usr/bin/env python3

"""Parse a hive log to get the first and last time a stage was running.
Print the first and last stage times.
"""

import re
import sys
from datetime import datetime

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def main():
    begin_map = {}
    end_map = {}
    reduce_begin_map = {}
    num_mappers_map = {}
    num_reducers_map = {}
    stage_map = {}
    # job_map: map current stage => job.  could change for lots of jobs.
    job_map = {}

    # the order in which the stages were encountered
    for line in sys.stdin:
        match = re.search(
            r"Hadoop job information for (Stage-\d+): number of mappers: (\d+); number of reducers: (\d+)",
            line,
        )
        if match:
            stage, num_mappers, num_reducers = (
                match.group(1),
                match.group(2),
                match.group(3),
            )
            job = job_map[stage]
            num_mappers_map[job] = num_mappers
            num_reducers_map[job] = num_reducers

        match = re.search(r"Starting Job = ([^,]+), Stage = (Stage-\d+)", line)
        if match:
            job, stage = match.group(1), match.group(2)
            job_map[stage] = job
            stage_map[job] = stage

        match = re.search(
            r"((\d\d\d\d-\d\d-\d\d \d\d:\d\d:\d\d),\d\d\d (Stage-\d+) map = (\d+)%,  reduce = (\d+)%)",
            line,
        )
        if match:
            dt, stage, reduce_percent = match.group(2), match.group(3), match.group(5)
            job = job_map[stage]
            if job not in begin_map:
                begin_map[job] = dt
            if int(reduce_percent) > 0 and job not in reduce_begin_map:
                reduce_begin_map[job] = dt
            end_map[job] = dt

    print("stage\tstart\tend\ttime\treduce_time\tmappers\treducers\tjob")

    for job in sorted(begin_map, key=lambda job: begin_map[job]):
        begin_dt = begin_map[job]
        end_dt = end_map[job]
        reduce_begin_dt = reduce_begin_map.get(job)

        begin_time = datetime.strptime(begin_dt, DATETIME_FORMAT)
        end_time = datetime.strptime(end_dt, DATETIME_FORMAT)
        reduce_diff_hours = ""
        if reduce_begin_dt:
            reduce_begin_time = datetime.strptime(reduce_begin_dt, DATETIME_FORMAT)
            reduce_diff = end_time - reduce_begin_time
            reduce_diff_hours = f"{reduce_diff.total_seconds() / 60.0 / 60:.1f} hours"
        tdiff = end_time - begin_time

        print(
            "\t".join(
                [
                    stage_map[job],
                    begin_dt,
                    end_dt,
                    f"{tdiff.total_seconds() / 60.0 / 60:.1f} hours",
                    reduce_diff_hours,
                    num_mappers_map[job],
                    num_reducers_map[job],
                    job,
                ]
            )
        )


if __name__ == "__main__":
    main()
