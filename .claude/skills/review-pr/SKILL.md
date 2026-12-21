---
name: review-pr
description: Review someone else's pull request - gather its current state, read the diff against the user's correctness and style criteria, and report findings in their preferred shape. Use when asked to review a PR by number, URL, or branch.
---

# Reviewing someone else's pull request

Reviewing another person's PR, not your own uncommitted work. The author owns
the fix; you own naming the problem clearly and being right about it.

## 1. Get the current state before saying anything about it

Never report a PR's review state from memory or from earlier in the session —
the user approves, comments and merges between turns.

```bash
gh pr view <n> --json number,title,state,isDraft,author,baseRefName,headRefName,reviewDecision,reviews,mergeable,additions,deletions,changedFiles,updatedAt,body
gh api 'repos/{owner}/{repo}/pulls/<n>/comments'   # inline threads
```

`reviewDecision` only ever reads APPROVED, CHANGES_REQUESTED or REVIEW_REQUIRED.
A comment-only review leaves it at REVIEW_REQUIRED, so it never means "nobody
has reviewed this" — read the `reviews` array and the inline comments to answer
that.

Read existing review threads before writing your own points, so you don't repeat
a point someone already made or one the author already answered.

## 2. Read the diff, and check the description against it

```bash
gh pr diff <n>
gh pr view <n> --json commits
```

The PR body is a claim, not evidence. Where it says a change is safe because of
something elsewhere in the system, go read that code. An unverified "because" in
a PR body is the same defect as one in a comment: it is exactly where a reviewer
stops checking.

For a stacked branch, review only what this PR adds — diff against its actual
base, not main.

Do not run the test suite to review. CI runs on push and covers it. If you do
want a local run, background it and carry on.

Judge a wrong description by whether someone will act on it. A runbook that
tells an operator to run the wrong thing is blocking; a stale sentence about a
test is not, since whoever merges edits the squash box and the body never
reaches main's history. Say when a body is too long for a person to read, and
propose the 3-8 line squash message.

## 3. What to look for, in priority order

**Correctness first.** Everything below is secondary to whether the code does
what it says.

- Does the change actually produce the described behavior, on the paths the
  author names *and* the ones they don't? Migrations and data backfills: is it
  idempotent, reversible, and safe to run while the old image is still writing?
- Silent wrong answers beat loud failures for damage: a fallback to a less
  reliable data source, a swallowed exception, a default that hides a missing
  value.
- Concurrency and ordering: what runs between the migration and the deploy,
  between two tasks, between a read and its write.
- Tests: does a bug fix have a regression test that fails without the change?
  Are the new tests pinning the invariant the change rests on, or just restating
  the implementation? Tests mirror source structure — `bar/foo.py` →
  `tests/bar/test_foo.py`.

**Then the house style** (from `agent_advice.md`, `agent_advice_python.md` and
the project `CLAUDE.md`) — these are real findings, not nits, because they are
settled decisions:

- `except Exception` and other broad catches. Let it raise, or use an `if`, or
  catch narrowly.
- New `# noqa` / `pylint: disable` without discussion.
- Default parameters on inner functions; defaults belong at the argparse/config
  layer.
- A literal value copied where an enum or constant symbol exists.
- One-letter variable names; `sys.path` edits; imports inside functions.
- `hasattr` — usually a parent class depending on its children.
- Comments that describe today's task, leak implementation details, or carry a
  magic number that will go stale. Docstrings that will not read correctly in
  six months.
- New JavaScript where server-side rendering or htmx would do.
- More code than the change needs, or a new helper where an existing one fits.

**Then everything else** — naming, ordering, readability — only where it
genuinely impairs understanding.

## 4. Score the risk

Open the terminal report with one line: "Risk N/5 (label, definition): reason",
the definition copied from the scale below and the reason in a few words, such
as "Risk 2/5 (low, visible but contained): internal tool shows a wrong action".
It tells the user and the author how hard to look, so it is the first line of
the posted review too. Higher is riskier. Score the whole PR by what happens if
its riskiest change is wrong:

- 5 severe: exposes PHI or other personal data, loses money or data, or opens a
  security hole, and is hard to undo (auth, billing, destructive migrations,
  writes to systems of record, production secrets)
- 4 high: breaks a core flow or is hard to roll back (shared plumbing, schema
  changes, deploy and infra config)
- 3 moderate: breaks one feature, easy to roll back
- 2 low: visible but contained (UI copy, internal tooling)
- 1 trivial: near harmless (docs, tests, comments)

Judge the change, not the file path: a comment edit in auth code is a 1. Raise
by one if no test would catch the riskiest change failing, or if it must deploy
in step with a migration or another service. Lower by one if it sits behind a
flag that is off by default. Findings don't move the score; they go under
Blocking.

## 5. How to write the findings

- Every point opens with **one sentence naming the problem**. Suggest a fix
  after that if you have a good one; never lead with the action or bold it as
  the ask. Solving it is the author's problem, and leading with a prescribed fix
  skips past whether they agree the problem is real.
- Make the problem sentence say why the author should care: what goes wrong, and
  for whom. Then give a proposed fix in one short, plain sentence. Add a detail
  only when the author would otherwise ask "is this real?" or "how?"
- Say plainly which points are blocking and which are not. Do not inflate a nit
  into a blocker; do not soften a real defect into a question.
- Anchor each point to `file:line`.
- Don't claim more than you checked. A point resting on something you could not
  confirm says so in that point.
- A check you ran is not a finding. Digging up a gap tempts you to report it so
  that the work shows. Keep a point only if you can name the input or state that
  makes it go wrong and who that hurts. A point that ends by explaining why it
  does no harm has argued itself out of the review, so cut it.
- Note what is genuinely good, briefly, where it is worth noting — not as
  padding.
- If you found nothing blocking, say so in a line rather than manufacturing
  findings.

**Under 10 lines, always.** The whole review, not each point. If you cannot fit
a point in a line it is usually two points, or one you have not finished
thinking through. Detail goes in the diff, which the author is already reading.

Shape: a Blocking header and a Non-blocking header. Drop a header that has
nothing under it. No closing line about what you read, verified or did not run:
the author skips disclaimers, so that line only makes the review longer.

Number the findings, in one sequence that runs across both headers — blocking 1,
non-blocking 2 and 3, not two lists that each restart at 1. The number is how
the author refers to a point in their reply, so it has to be unique in the
review.

**Formatting of review prose:**

- No inline backticks in the prose. Nearly every noun is code, and a paragraph
  of backticks is unreadable. Fenced blocks are fine, and are where a suggestion
  belongs.
- No line-prefix markers (`> `, `| `) on text the user may want to copy — the
  prefix comes along with the selection.
- Don't wrap lines; GitHub reflows.

## 6. Posting

Print the review in the terminal first, opening with the risk line. Show the
exact text before posting anything to GitHub, and post only when the user says
to — a review is outward-facing and there is no clean undo.

Post it as one review whose type follows the findings, so that the PR's review
state matches what the text says: request changes when anything is under
Blocking, approve when nothing is. GitHub can't change a posted review's type,
so pick it before posting.

Keep the terminal summary to a few lines, not a categorized breakdown.
