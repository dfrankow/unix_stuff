---
name: review-reminder
description: Build a Slack-pasteable reminder of the user's open PRs that wait on requested reviewers, grouped by reviewer and prioritized, with a one-sentence reason per PR. Use when asked to remind people to review the user's PRs, or for /review-reminder.
---

# Review reminder

Lists the user's open PRs in one GitHub organization that still have a pending
review request, as plain text grouped by reviewer, which pastes into Slack with
its numbers and links intact.

## Usage

- `/review-reminder <org>` - the GitHub organization to search
- `/review-reminder` - the owner of the current repo's `origin`

## Process

1. Run the script, with `gh` authenticated for the organization (in a repo that
   loads its token through direnv, prefix with `direnv exec .`):
   `.claude/skills/review-reminder/pending_reviews.py <org>` (the path is
   relative to this skill's directory).
2. If it names logins with no Slack name, ask the user for each Slack display
   name, add them to the map file it names, and run it again.
3. Rewrite each reviewer's list in priority order: first a PR that another PR is
   stacked on or blocked by, or whose card has already moved on, then the
   longest waiting. Keep each URL and replace the title with one sentence on why
   it matters, such as what it unblocks. Combine PRs that make the same change
   in several repos into one item.
4. Show the result as plain prose, and copy the same text to the clipboard with
   pbcopy so that the user pastes it without picking it out of the terminal.
   Names are plain text, so the user types @ before a name to mention the
   person.

## What counts

- Only reviewers whose request is still pending. A reviewer who has reviewed
  drops off GitHub's request list until re-requested, so an approved PR or one
  with changes requested is left out.
- Requests to bots (Copilot) neither count as a reviewer nor set the age.
