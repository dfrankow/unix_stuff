---
name: wave-invoice
description: Enter the user's daily hours from ~/hours.tsv into a Wave (waveapps.com) invoice through Claude in Chrome. Use when asked to fill in, add hours to, or update a Wave invoice, or for /wave-invoice.
---

# Enter hours into a Wave invoice

Adds one invoice line per day worked. Needs the invoice's edit URL from the
user, which looks like
`https://next.waveapps.com/<business id>/invoices/<invoice id>/edit`, and which
days to enter (by default, the latest month in the hours file).

Use the browser rather than Wave's API, which needs a registered application.

This repo is public. Keep customer names, item names, rates and invoice URLs out
of this file.

## Before starting

1. Check that the Chrome tools are available. If they aren't, ask the user to
   run `/chrome`, or restart with `claude --chrome --continue`.
2. Read the days from `~/hours.tsv`, which `bin/parse_hours.py` writes from the
   user's journal. If the journal is newer, ask the user to rerun the script
   first.

## Look at the invoice first

Open the URL in a tab from this session's group, wait about 5 seconds, then take
a screenshot and read the page.

- Note the customer under "Bill to".
- Look for lines already there, and enter only the missing days so that nothing
  is billed twice. Line descriptions are dates such as 12/1. They sit in
  textboxes, which the page-text tool leaves out, so look at screenshots.

## Add the lines

Use `find` once to get the ref of the "Add an item" button. The ref stays the
same as lines are added. "Add an item" is what the user may call "Add hours".

For each day:

1. Click "Add an item" by ref. This opens a picker with its search box focused.
2. Wait 1 second, type the item's name, wait 2 seconds, press Return. The right
   item is the one named for the "Bill to" customer. If no item clearly matches,
   ask the user. Never choose "Create ... as a new item".
3. Wait 1 second. The new line appears with its description focused.
4. Press cmd+a and type the date as month/day, such as `12/1`.
5. Press Tab to reach Hours, press cmd+a, and type the hours, such as `8.0`.

Leave the rate and tax alone. Wave fills in the rate from the item.

After the last day, press Tab so that the amount and subtotal update.

### Go fast

Do the first day by itself and take a screenshot to confirm that the page still
works this way and that the item is right. Then put all the remaining days in a
single `browser_batch`, ending with a screenshot. Several smaller batches make
the user wait between them. A batch stops at its first error, but a pick that
silently fails doesn't stop it, so the check below matters.

## Check

The invoice total must equal the month's total hours in `~/hours.tsv` times the
hourly rate shown on the lines. This prints the hours, with the month filled in:

`awk -F'\t' '$1 ~ /^YYYY-MM/ {sum += $3} END {printf "%.2f\n", sum}' ~/hours.tsv`

Compare against the whole month, including lines that were already on the
invoice. If the totals match, stop there. If they don't, scroll through the
lines, compare each date and number of hours with the file, fix what differs,
and check the total again.

## Finish

- Nothing is saved until "Save and continue" is clicked. Tell the user that the
  invoice is unsaved, and leave the tab open. The user saves it, unless they ask
  you to.
- Never send the invoice.
- Report the number of lines, total hours, amount, and the invoice and due
  dates.
