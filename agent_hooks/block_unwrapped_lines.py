#!/usr/bin/env python3
"""Send a reply back for a rewrite when a fence or table in it is too wide.

The terminal wraps prose but cuts a long code-fence line or a wide table
row with "...", so the reader never sees the rest. This Stop hook measures
the fences and tables in the assistant text since the user's last message
against the terminal's width, and blocks the stop with a reason to rewrite
when one does not fit.

Reads the Stop payload on stdin and prints a block decision, or nothing.
It does nothing outside a terminal. A rewrite is checked on its own, apart
from the reply it replaces, and after MAX_REWRITES the hook lets the turn
end and tells the user it gave up, so that a rewrite that keeps failing
cannot loop.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# Columns the reply loses to its left margin.
MARGIN = 4

MAX_REWRITES = 3

STATE_DIR = Path(tempfile.gettempdir()) / "block_unwrapped_lines"

SEPARATOR_ROW = re.compile(r"^[\s|:-]+$")


def terminal_width() -> int | None:
    """Return the width of the terminal an ancestor process runs in.

    The hook has no terminal of its own, so walk up to the first ancestor
    with a tty, which is the Claude Code process.
    """
    width = None
    pid = str(os.getppid())
    while width is None and pid not in ("0", "1"):
        fields = subprocess.run(
            ["ps", "-o", "tty=,ppid=", "-p", pid],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.split()
        if len(fields) != 2:
            break
        tty, pid = fields
        if not tty.startswith("?"):
            with open(f"/dev/{tty}", encoding="utf-8") as tty_file:
                size = subprocess.run(
                    ["stty", "size"],
                    stdin=tty_file,
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.split()
            width = int(size[1])
    return width


def shown_length(text: str) -> int:
    """Return how many columns text takes once bold and code marks render away.

    >>> shown_length("**bold** and `code`")
    13
    """
    return len(text.replace("**", "").replace("`", ""))


def table_width(rows: list[str]) -> int:
    """Return the rendered width of a Markdown table, box borders included.

    >>> table_width(["| a | bb |", "|---|---|", "| ccc | d |"])
    12
    """
    cells = [
        [cell.strip() for cell in row.strip().strip("|").split("|")]
        for row in rows
        if not SEPARATOR_ROW.match(row)
    ]
    widths = [0] * max(len(row) for row in cells)
    for row in cells:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], shown_length(cell))
    return sum(widths) + 3 * len(widths) + 1


def too_wide(text: str, width: int) -> list[str]:
    """Return a problem for each fence line or table wider than width.

    >>> too_wide("```\\n" + "x" * 30 + "\\nok\\n```", 20)
    ['a fence line of 30 columns: xxxxxxxxxxxxxxxxxxxx']
    >>> too_wide("| " + "y" * 30 + " | z |\\n|---|---|", 20)
    ['a table 38 columns wide, starting: | yyyyyyyyyyyyyyyyyy']
    >>> too_wide("| a | b |\\nprose " + "p" * 50, 20)
    []
    """
    problems = []
    in_fence = False
    table: list[str] = []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        elif in_fence and len(line) > width:
            problems.append(f"a fence line of {len(line)} columns: {line[:width]}")
        if not in_fence and line.lstrip().startswith("|"):
            table.append(line)
        elif table:
            rendered = table_width(table)
            if rendered > width:
                problems.append(
                    f"a table {rendered} columns wide, starting: {table[0][:width]}"
                )
            table = []
    return problems


def turn_text(transcript_path: str, start: int) -> str:
    """Return the assistant text after byte start, since the user's last message."""
    texts: list[str] = []
    with open(transcript_path, encoding="utf-8") as transcript:
        transcript.seek(start)
        for line in transcript:
            entry = json.loads(line)
            content = entry.get("message", {}).get("content")
            if entry.get("type") == "user" and not entry.get("isMeta"):
                is_tool_result = isinstance(content, list) and any(
                    block.get("type") == "tool_result" for block in content
                )
                if not is_tool_result:
                    texts = []
            elif entry.get("type") == "assistant" and isinstance(content, list):
                texts.extend(
                    block["text"] for block in content if block.get("type") == "text"
                )
    return "\n".join(texts)


def main() -> None:
    """Check this turn's newest text, and block or give up as the rewrite count allows.

    The state file holds the transcript size at the last block and the
    rewrites asked for so far. A stop that no hook caused starts a new turn,
    so it discards the state.
    """
    payload = json.load(sys.stdin)
    transcript_path = payload["transcript_path"]
    state_path = STATE_DIR / f"{payload['session_id']}.json"
    state = {"start": 0, "rewrites": 0}
    if payload["stop_hook_active"] and state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
    state_path.unlink(missing_ok=True)
    width = terminal_width()
    if width is not None:
        problems = too_wide(turn_text(transcript_path, state["start"]), width - MARGIN)
        if problems and state["rewrites"] >= MAX_REWRITES:
            message = (
                f"block_unwrapped_lines.py gave up after {MAX_REWRITES} rewrites. Still too wide "
                f"for {width} columns: {'; '.join(problems)}"
            )
            print(json.dumps({"systemMessage": message}))
        elif problems:
            STATE_DIR.mkdir(exist_ok=True)
            state = {
                "start": os.path.getsize(transcript_path),
                "rewrites": state["rewrites"] + 1,
            }
            state_path.write_text(json.dumps(state), encoding="utf-8")
            reason = (
                f'The terminal is {width} columns wide and cuts what doesn\'t fit with "...", '
                f"so the user can't read: {'; '.join(problems)}. Send the same content again so "
                "that it fits. Shrink a table by shortening cell text or dropping a column, and "
                "move a URL, path or sentence that still won't fit into a bulleted list. Put "
                "text the user should read in plain prose, not a fence."
            )
            print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    main()
