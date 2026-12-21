---
name: used-to-take
description: Shows a card with how long a finished deliverable used to take before AI, what it took today, and the difference in a fun unit, with a running total. Use when a deliverable is finished (deck, document, spreadsheet, landing page, website, tool, script, research brief, email sequence, post), or when the user types /used-to-take, asks "how much time did that save", asks for their card, or asks for their total.
---

# used-to-take

When a deliverable is finished, show the user one card: what the work used to take before AI, what it took today, and what the difference is worth in a unit they can picture.

The card is the output. Do the judging yourself, let the script do everything else, and keep your own words to one line. Never draw a card by hand.

## When to run

- **Automatically**, once, when a deliverable is clearly finished: the file is written, the page is built, the user says it is done or moves on.
- **On request**: `/used-to-take`, "how much time did that save?".
- **Breakdown**: `/used-to-take text`. Go to *Text breakdown*.
- **Totals**: `/used-to-take total`. Go to *Totals*.

Do not run for questions, quick edits, or back-and-forth with no finished output. Never run twice for the same deliverable. If the user says to stop, stop for the rest of the session.

## Steps

### 1. Judge the deliverable

This is the only part that needs you. Keep it in your head; do not write it out.

1. **Name it** in one plain phrase: "12-slide investor deck", "Script: sync CRM contacts".
2. **Count the evidence**: size (slides, pages, tabs, files), moving parts (formulas, charts, outside services, authentication), whether the content was supplied or written in the session, template or custom finish.
3. **Pick the tier.** Read `baselines.md` in this skill's folder, find the closest deliverable, and choose light, standard or heavy from the tier descriptions and the "what moves it up a tier" column. Two or more heavy signals: heavy. No standard signals: light. Otherwise standard. Use that tier's range only. Apply at most one adjustment from the *Adjustments* table.
4. **Session time in minutes.** Use the session transcript if you can read it (most recent `.jsonl` for this project under `~/.claude/projects/`, first to last timestamp, ignoring gaps over 5 minutes). Otherwise estimate from the conversation.
5. **Saved or bonus.** Default is `saved`. Use `bonus` only if the user said this is work they would not have done by hand ("nice to have", "just trying something").

If the user states their own baseline ("this used to take me two days"), use it as both low and high.

### 2. Run the script

One command. It works out the review allowance (15% of the baseline), the hours saved, the fun unit and the running total, appends the log line, and writes the card.

```bash
python3 scripts/card.py --log \
  --deliverable "Script: sync CRM contacts" \
  --category script --tier standard \
  --signals "one API, error handling, config" \
  --low 3 --high 5 --session-min 25
```

Add `--kind bonus` for bonus work, and `--review-h <hours>` if the user stated their own review time. The script is in this skill's folder under `scripts/`.

It prints two lines: a summary, and the path of the SVG card.

### 3. Show the card

- If you have a tool that sends or presents files to the user, send the SVG.
- If you are in a terminal on the user's machine, open it with the system opener (`open` on macOS, `xdg-open` on Linux, `start` on Windows).

Then write exactly one line, taken from the script's summary, and nothing else:

```
Saved ~3.1 h: 1.5 football matches. Total so far: 215 h saved, 64 h bonus.
```

No breakdown, no method notes, no follow-up question.

If the script says the result was "about even", pass that on in one line and show no card.

### If the script cannot run

If `scripts/card.py` is missing or `python3` is unavailable, do not draw a card yourself. Give the one-line result from your own arithmetic and say once that the card script is missing from this copy of the skill.

## Text breakdown

Only when asked. Read the last line of `~/.claude/used-to-take/log.jsonl` and print:

```
Used to take: 3–5 h   (script · standard: one API, error handling, config)
Today: 25 m session + 0.6 h review
Saved: ~3.1 h
```

## Reclassify

If the user replies `bonus` or `saved` after a card, change `kind` on the last log line and re-run the script without `--log`, passing `--saved`, `--kind` and the same `--low`, `--high`, `--session-min`, `--review-h` and `--deliverable`, to redraw the card.

## Totals

Read the log, add up `saved_h` by `kind`, and run:

```bash
python3 scripts/card.py --saved <total saved> --deliverable "<N> deliverables since <first date>"
```

Show that card and one line: total saved, total bonus, and the biggest single deliverable. If the log is empty or missing, say there is nothing logged yet.

## Rules

- Evidence first, tier second. Never start from a number and justify it.
- One tier's range, never the whole row.
- Never count the same deliverable twice. A revision logs only the extra work.
- Never compare the user to other people or present the number as a productivity score.
- The log and cards stay on the user's machine. Never send them anywhere.
