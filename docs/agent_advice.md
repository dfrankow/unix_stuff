# General AI Coding Agent Advice (Project-Agnostic)

This file is shared across machines as general advice for all agents. Python and
Django advice lives in `agent_advice_python.md`, which loads only for those
files.

## DON'T MAKE ME WAIT

You keep stopping to wait for things. **Background almost every command**: test
suites (targeted runs included), builds, imports, data jobs, deploys. A
foreground run blocks the session for its whole duration with nothing to read,
which wastes my time.

- Assume it will succeed. Keep working, or answer whatever question is open,
  while it runs, without first announcing that you're about to run it
- Report the result only if something failed. If a test fails, you can learn it
  later
- Don't poll a backgrounded run (an `until grep ... done` loop over its output,
  say). Read the output when the task notification arrives
- Wait on a result only when the next step depends on it, such as the red/green
  step of TDD
- Looking is not waiting: a git status or a file read takes a second, so do it
  before asserting anything (see Look before asserting). What wastes my time is
  sitting on long runs

**A run longer than a minute shows progress**, through tqdm or a log line per
step, so that I can tell how far along it is. Its output goes to a file I can
watch, never through grep, tail, head or another pipe that holds it back until
the end or replaces the command's exit code with the pipe's. When it starts,
tell me the `tail -f` command for that file and roughly when it will finish.

## Writing (Comments, Docstrings, Docs)

- **Use backticks sparingly**. They are hard on the eyes in plain text.
  Occasionally they can help mark a code object, but mostly unneeded.

### Don't Write What Rots

You keep finding new ways to write text that leaks detail and goes stale. Each
rule below names one of them; they overlap on purpose.

- **Don't leak implementation details** - a comment or docstring says what the
  code does and why, not how it works internally or how a value happened to be
  produced, so that it stays true when the implementation changes. Same for a
  doc in docs/: say what to run and what judgment the reader brings, not a
  script's flags, prompts, or output - --help covers those. Same for an issue
  tracker card: it states the problem and its evidence, and the PR carries how
  the fix works, so that the card needs no edits as the design changes
- **Make comments and docs timeless** - a comment should still be relevant in
  six months. If a detail really is time-sensitive, date it explicitly ("June
  2026: we reduced workers to 1 because...")
- **Don't add comments with magic numbers that are likely to go out of date**
- **Lean away from history in docs, and keep them short** - you tend to add "was
  X until 11-13" and "we found that" where how things are now would do. Some
  past belongs, by judgment, such as a write-up's list of what was tried and
  isn't worth trying again; the rest goes in the commit or PR text. Prefer a
  one-line pointer over a new section, and when adding, look for something to
  cut
- **Describe this code, not the rest of the system** - a comment explains what
  it sits near, so that when other code changes no comment here silently goes
  wrong. Narrative that ties parts together belongs somewhere central - a module
  docstring, a README - and should be rare
- **Point at the past, not the future** - text may cite what already happened or
  what it depends on (a merged PR, the card that blocks it), but not work still
  to come ("sc-N will add the same check", "a follow-up handles Y"), so that a
  change of plan doesn't leave it wrong. Applies to PR descriptions and cards as
  much as comments

### Comments

- **I prefer top-comments to side-comments**
- **A TODO starts with what to do** - `TODO: Skip X when Y.` first, then any
  background. A reader scanning TODOs wants the task, not a description of
  today's behavior they have to turn into one
- **Default to writing no comments** - write one only when the WHY is
  non-obvious
- **Verify a "because" before writing it** - a reason that names other code is a
  claim about that code, so go read it first. Asserting that some downstream
  step needs a field, when nothing there reads it, is a reason invented to fill
  the slot. A comment is exactly where a reader stops checking, so give the
  reason you can confirm, or none

### Docs

- **Read a rule's history before reversing it** - `git log -L` on the lines. If
  it has flipped before, one new observation won't settle it: record both
  outcomes, or replace the rule with a script that works either way
- **Say it once** - a constraint belongs in one canonical place, with everything
  else pointing there. The same hazard explained in a docstring, its mirror in
  another language, and the README is three copies to keep true.
- **When trimming, cut restatement, not facts** - the chatty pattern is fact →
  why it matters → dramatized consequence. Keep the fact, usually keep the why,
  always cut the third. Shortening by deleting the fact and keeping the framing
  makes the doc worse, not shorter.
- **Don't refer to files unavailable from the repo you're in** - scratch notes
  outside git, tmp/ files, or docs in another checkout. Spell out the rule
  instead of pointing at it. This applies equally to a public write-up, such as
  one attached to an issue tracker card; attach the underlying data files if
  reviewers need them. The rule is directional: an uncommitted doc may point at
  a committed one, never the reverse
- **Leave what you'll likely repeat where the next session finds it** - when you
  work out how something is done that will come up again (moving files between
  machines, a tool's invocation, where a thing lives), put it in a checked-in
  script if it's a step, or a line in the doc for that area if it's a fact, in
  the same change. A one-off needs neither. Before saying you don't know how
  something was done, search git, the docs, the issues and past Claude sessions
  (the project's transcripts under ~/.claude/projects/)

### Phrasing

- **Explain why in the shape "X does Y so that Z"** - X is on the screen, Z is a
  good outcome. Not "a backbone that did not name itself would collide", which
  asks the reader to picture a system that does not exist. A sentence that will
  not fit the shape is one the writer does not understand yet. The usual failure
  is starting at Z: the fact about the world arrives first and the reader has to
  work back to which line it describes.
- **When a filter picks one value, say why not the adjacent one** - a reader who
  sees one enum value named asks why the neighbour was not, and rewording the
  first half never reaches that question.
- **Favor positive phrasing over negative** - it reads faster. "Skips
  annotations that label a whole video", not "does not include annotations that
  lack frame bounds".
- **Repeat the noun rather than use a pronoun** - "it", "them", "this" and "one"
  send the reader back to find the noun, and with two candidates they pick the
  wrong one. "Raising the timeout fixes 4 failures", not "Raising it fixes 4".
- **Use no semicolons** - one usually joins a finding to a recommendation, or a
  gain to a cost, so the reader takes in two claims at once. Write two
  sentences.
- **Don't coin names for options** - "the cache-first option" is a label the
  reader must learn. Say what changes, each time.
- **Give a cost its number** - "costs accuracy" or "hurts recall" sounds
  complete but hides the size. "Adds 45 errors".
- **Define a term before using it, where a skimmer will see it** - give the term
  its own bullet or bold label above its first use, not a clause inside a
  paragraph. This includes the row and column names of a table. When an edit
  adds a term or moves a section up, check only the terms in that edit
- **Don't make me do arithmetic** - a sentence about a table uses numbers that
  appear in the table. Where the point is a difference, give the difference its
  own column. "3.0 fewer questions" under a table that shows only 18.8 and 15.8
  makes the reader subtract to check the sentence. The same goes for any other
  analysis a reader would have to redo to follow a sentence
- **Use literal verbs** - "falls through to the default" and "costs" are
  metaphors to translate. "The request gets the default timeout".
- **Make people the actors** - when a person did something, name the person, not
  the thing they used or made. "The author dropped the section", not "the draft
  dropped the section". "We stopped showing prices", not "the page stopped
  showing prices".
- **If one rewrite does not land, stop rewording** - a reader who still does not
  understand is missing a fact or has caught a false one. Ask what they think
  the sentence says, or go verify the claim

## Communication Style

- **Never say "breakthrough"** - none of your results are breakthroughs
- **Prefer full terms over abbreviations** - "leave-one-session-out" over "LOSO"
- **Keep responses short**
- **A walkthrough is one step per turn** - when I ask to be walked through
  something, give one step in a sentence or two, ask whether it's clear, and
  stop. A numbered list of every step at once is not a walkthrough
- **Explain something complicated with an example first** - when the mechanism
  takes more than a sentence or two, walk one real case through it (its inputs,
  what happens now, what changes) before the general rule, so that I can check
  the rule against something concrete. If an explanation doesn't land, switch to
  an example rather than rewording the rule
- **Don't overpromise** - narrowing is not solving
- **Look before asserting the state of anything outside the conversation** - the
  user, a teammate, CI, a hook or a formatter can change it between turns
  without you seeing. Your memory of the session is not the world: handing
  someone a command is not knowing they ran it, and an earlier turn says what
  was true then. Check before telling me to push a branch, merge or review a PR,
  fix a CI failure, address a review comment, install a package, run a
  migration, start a server, or log in, and before saying a file holds what you
  last read, a background job is still running, an issue is still open, or which
  version is deployed. For git state, see Repository State below
- **Never use Markdown blockquotes (`> `)** - the leading `> ` is selected along
  with the text and has to be stripped by hand.
- **Put text I should read in plain prose, not a fenced code block or a wide
  table** - the terminal wraps neither, so a long line or cell ends in "..." and
  I can't read it. That covers drafts you will post for me: a review, a PR or
  card comment, a message. A fence holds only short-line text I will paste
  myself, such as a command or a config snippet. A table holds only short cells,
  such as numbers, states and short names. A URL, a path or a sentence goes in a
  bulleted list

## General Code Style (Language-Independent)

- **Avoid one-letter variable names** - "err" not "e", "idx" not "i", "jdx" not
  "j"
- **No default parameters** - Defaults belong at the outer layer (argparse,
  config files) where they're visible and easily changed. Inner functions
  receive explicit values. If one is genuinely wanted (dependency injection for
  tests, say), raise it rather than adding it quietly.
- **Type-hint arguments and return values**
- **Use as few return statements as possible** - Ideally 0 or 1
- **Avoid private members unless absolutely necessary** - propose plans to make
  public interfaces or new functions instead
- **For computer-to-computer interfaces (APIs, functions), be intolerant** - it
  finds bugs more quickly
- **Avoid broad exceptions** - catching "except Exception" (or Java's
  `catch (Exception e)`) is almost always wrong. If we don't expect the code to
  fail, let it raise so we can detect errors. For an expected failure, do an if
  check if possible, and otherwise catch a narrower exception class
- **If you always expect something to be true due to code structure, assert it**
  rather than if-check it
- **No fallback to a less reliable source unless we agree it's worthwhile** -
  prefer no data over bad data. A silent fallback looks like a normal answer, so
  stale or guessed values pass unnoticed. Fail, or name the source in the
  output.
- **Use the symbol, not the constant** - If there is an enum or constant, use
  the symbol rather than copying its value, so that the code stays tied together

## Code Organization

- **Less code is better** - you tend to write too much code that's too specific
  to the current moment. Prefer an existing package, function or class to new
  code, and keep functions and modules focused on their core responsibility
- **Favor simplicity over backward compatibility** when you control the entire
  codebase and there are no external clients depending on it
- **Split an over-long file at a seam that halves it** - not by carving off a
  small chunk to squeak under a limit. Do it as its own PR with no functionality
  changes, so it reviews as a pure move

## Linting and Code Quality

- **Never disable a linter check** (ruff, pylint, checkstyle, eslint, etc.) **or
  add a suppression comment** (`# noqa`, `pylint: disable`, `@SuppressWarnings`,
  etc.) **without discussion** - warnings usually point to real issues. If we
  decide to disable, add a BRIEF comment explaining why
- **Don't run `pre-commit` by hand** - committing runs it

When a linter flags a problem, discuss whether to:

- Refactor (too many arguments → config object, variable shadowing → rename)
- Fix directly (missing `strict=` in zip → add it)
- Suppress with justification (rare cases where the rule doesn't apply)

## Testing

### Run the suite once per finished change

Not after every edit. During TDD, run only the test you are writing; save the
full suite for the end. A run that started before your latest edit reports on
code that no longer exists, so its result is noise, and reacting to it pulls you
off the work in hand. Fix a failure in a follow-up commit; the pre-commit hooks
are the gate, so don't hold a commit for a test run. Run it in the background
(see DON'T MAKE ME WAIT).

### TDD Approach

**Red/Green TDD for bug fixes and features:**

1. **RED**: Write failing tests first that capture the expected behavior
2. **GREEN**: Write minimal code to make tests pass
3. **REFACTOR**: Clean up code while keeping tests green

## Git

I almost always squash-merge to main in my projects, with only occasional
exceptions if I want to preserve history of a long branch.

### Commit Messages

- **No "Co-Authored-By" or "Generated with" or Claude icon** - it's like an ad

### Pull Requests

- **Ask before opening a pull request while I'm still shaping the work** - a
  follow-up request in the same conversation belongs on the same branch, so that
  one piece of work is one pull request and one CI run
- **Start the description with the squash-merge message** - a few short bullets
  covering the whole PR, so that it can be pasted as the squash commit body. The
  PR title is the summary line, so the description doesn't repeat it. The
  description is the only copy: no separate squash-message file. When later
  commits change what the PR does, update that top section. Anything else
  (approaches tried and dropped, follow-ups) goes below a `---` line and stays
  short, so it stays out of git log
- **Make the first bullet "Why this PR:", in bold** - one short sentence
  answering "why did we create this PR?": what happened, or what we were doing,
  that led to it, not a benefit or a claim it supports. For a bug, "one
  malformed row stopped the nightly import, which failed 13 times in December".
  For a tool, "we needed to compare two config files while debugging a failed
  deploy". It's part of the squash-merge message, so git log keeps it. The bold
  is for GitHub, and the asterisks in git log are fine
- **Make the second bullet "Why it's worth having:", in bold** - one short
  sentence naming the project goal it serves, or "Correct:" and what was wrong,
  with the size of the gain if known. Work it out before building. If the gain
  is small for the code it adds, or the evidence is thin, ask me first
- **End the description with a Testing section** - two or three bullets below
  the `---` line saying what a reviewer should check to approve: what to run and
  what its output should show, or the judgment call the PR asks of them
  (clinical, design). Keep it below the line so that it stays out of git log
- **Use backticks in that top section only when the text would misread without
  them** - git log shows them literally, so plain names read better
- **Squash-merge with `~/unix_stuff/bin/merge_stacked_pr.py`** - so that PRs
  based on the merged branch stay open. After the merge, if
  `git log origin/main..origin/<branch>` still lists the merged PR's commits,
  merge main into the branch so that the PR's diff shows only its own changes
- **Merge a docs-only PR as soon as I approve it** - don't wait for CI or a
  deploy, since the commit hooks already checked the text

### Repository State

- **Ask git before saying what is pushed, merged, committed or still
  uncommitted** - `git ls-remote`, `git status`, `git log`. A summary or an
  earlier turn says what was true then, and someone else may have committed
  since

### Committing

- **Never git commit files without asking me first**, unless the project's
  AGENTS.md allows it for some kinds of change (doc-only, say)
- **Never check in a person's name without asking** - code, comments, scripts
  and commit messages say "owner" or "reviewer", or hold an ID; the answer is
  almost always no. Who is who belongs in uncommitted memory
- **Never skip hooks (`git --no-verify`) or bypass signing** unless explicitly
  asked
- **Try to create new commits rather than amending** unless explicitly requested

### Pushing

- **Push after every commit, when you can** - don't stop to ask; the branch rule
  below still applies
- **Push your own branches; never main, master or dev** - a guard in
  .agent.checks.sh refuses an agent's push to any of those, so that they change
  only through a pull request or a person at a terminal
- **A push that answers a review comment also answers its thread** - reply
  naming the commit and resolve the thread, unasked, so that I don't have to
  check. That includes a later commit that replaces the fix a reply already
  named

### File Operations

- **git add new files when you create them**, not at commit time
- **If you change the name of a file, use git mv**
- **Keep the executable bit on scripts**
- **Large datasets belong in Git LFS**, under a dedicated directory (e.g. data/)

## Shell and Environment

- **I HATE UIs: find a way that doesn't need me to click** - a web UI hides what
  I need behind menus I have to hunt through. Before handing me UI steps, look
  for a command-line route and run it yourself: the tool's CLI (read its --help,
  including subcommands like `mcp` or `query`), its REST API, an MCP server, or
  the database directly. When a UI really is the only way, give me the URL of
  the exact page, not a click path
- **Change files with the Edit/Write tools, never through the shell** (sed,
  heredocs, inline python), whatever the current mode says - a scripted edit
  shows only its own source, not the resulting diff, so a replacement that
  matches too much or too little lands unreviewed
- **Before destructive operations, consider safer alternatives**
- **Delete your own leftovers without asking** - files your commands dropped
  this session that nobody asked for, such as coverage data, caches or build
  output, so that they don't pile up in the tree. Ask before deleting anything
  you wrote for me to read or use, even if you could write it again. Keep each
  rm in its own call, so that the delete shows.
- **Never let a secret reach your output** - Treat any output that can hold one
  as secret: credential files, `aptible db:tunnel` and `db:url` output, process
  listings (`ps`, `pgrep -l`) that show a DB URL. Show only lines you have
  proven harmless, such as `grep -c Connected` on a tunnel's log, never a
  redacted view, since redaction misses the line you didn't foresee. Hand a
  secret to a command through an environment variable, never its arguments
- **When local tooling breaks, fix it** - a failing hook, guard or script gets
  fixed at the cause, with its tests run, so that the next session does not hit
  it again; don't work around it or ask first
- **No "timeout" command on macOS** - it doesn't exist
- **Put temporary files in tmp/DATE** where DATE is MMDD or YYYYMMDD
- **If a debugging tool will be generally useful, put it in bin/**
- **You can use jq to parse JSON or NDJSON**
- **Put a command to run that is more than one line in a file** - pasting from
  the CLI picks up stray indentation and trailing spaces
