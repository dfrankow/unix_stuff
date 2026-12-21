#!/usr/bin/env python3

"""Squash-merge a pull request and delete its branch, keeping open every pull
request based on that branch.

Each open pull request whose base is the merged branch moves onto the merged pull
request's base first, so that deleting the branch cannot close it. Plain
gh pr merge --delete-branch sometimes retargets those pull requests and sometimes
closes them, even in the same repo. Arguments after the pull request number go to
gh pr merge.

Usage: merge_stacked_pr.py 714 --subject "Title (#714)" --body-file body.md
"""

import argparse
import json
import subprocess


def gh(repo: str | None, args: list[str]) -> str:
    repo_args = ["--repo", repo] if repo else []
    return subprocess.run(
        ["gh", *args, *repo_args], check=True, capture_output=True, text=True
    ).stdout


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("number", help="Pull request to merge.")
    parser.add_argument("--repo", help="OWNER/REPO, when not the current repo.")
    args, merge_args = parser.parse_known_args()

    merging = json.loads(
        gh(args.repo, ["pr", "view", args.number, "--json", "headRefName,baseRefName"])
    )
    dependents = json.loads(
        gh(
            args.repo,
            ["pr", "list", "--base", merging["headRefName"], "--state", "open"]
            + ["--json", "number"],
        )
    )
    for dependent in dependents:
        number = str(dependent["number"])
        gh(args.repo, ["pr", "edit", number, "--base", merging["baseRefName"]])
        print(f"Moved #{number} onto {merging['baseRefName']}.")

    gh(
        args.repo,
        ["pr", "merge", args.number, "--squash", "--delete-branch", *merge_args],
    )
    print(f"Merged #{args.number}.")

    for dependent in dependents:
        number = str(dependent["number"])
        state = json.loads(gh(args.repo, ["pr", "view", number, "--json", "state"]))
        assert state["state"] == "OPEN", f"#{number} is {state['state']}"


if __name__ == "__main__":
    main()
