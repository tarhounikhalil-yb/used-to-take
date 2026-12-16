---
name: used-to-take
description: Estimates how long a finished deliverable used to take before AI, subtracts the time this session actually took, and reports the difference in a fun unit with a shareable card and a running total. Use when a deliverable is finished (deck, document, spreadsheet, landing page, website, tool, script, research brief, email sequence), or when the user types /used-to-take, asks "how much time did that save", asks for their card, or asks for their total.
---

# used-to-take

Tell the user, in a few lines, how long the thing they just finished used to take before AI, how long it took today, and what the difference is worth in a unit they can picture. Then log it and render a card, so the total adds up on its own.

The point is to let the user stop doing this arithmetic in their head. Keep it short, keep it light, and never inflate.

## When to run

- **Automatically**, once, when a deliverable is clearly finished: the file is written, the page is built, the user says it is done or moves on.
- **On request**: `/used-to-take`, "how much time did that save?", "what would this have taken before?".
- **Card**: `/used-to-take card`, "show me the card". Open the last card (see step 9).
- **Totals**: `/used-to-take total`, "what's my total?". Go to *Totals* below.

Do not run for questions, quick edits, debugging back-and-forth with no finished output, or anything under about 30 minutes of pre-AI work. Never run twice for the same deliverable. If the user says to stop, stop for the rest of the session. If the user says "no cards", skip step 9 from then on.

## Steps

### 1. Name the deliverable

One plain phrase for what was produced: "12-slide investor deck", "landing page with signup form", "budget tracker with 3 tabs". If the session produced several distinct deliverables, estimate each and add them up.

### 2. Collect the evidence

Before looking at any numbers, write down for yourself what was actually produced. Count, do not guess:

- **Size**: slides, pages, words, tabs, rows, screens, files, lines of code.
- **Moving parts**: formulas, charts, external services, authentication, data sources joined, scheduled or automated steps.
- **Origin of the content**: supplied by the user and reshaped, or researched and written during the session.
- **Finish**: template or default styling, or custom design and polish.
- **Checks**: tests, validation, error handling, citations.

Read the files you created if you need the counts.

### 3. Pick the tier

Read `baselines.md` in this skill's folder. Find the closest deliverable, then choose **light**, **standard** or **heavy** by matching the evidence against the tier descriptions and the "what moves it up a tier" column.

- Two or more heavy signals: heavy.
- None of the standard signals: light.
- Otherwise: standard.

Use that tier's range as the baseline. Never use the full light-to-heavy span. Then apply at most one adjustment from the *Adjustments* table.

The baseline is one competent professional producing a first usable version with pre-2022 tools. It does not include meetings, waiting for feedback, or approval rounds.

If the user states their own baseline ("this used to take me two days"), use it and skip the table. If nothing in the table fits, estimate from the two closest deliverables and say "rough guess" in the output.

### 4. Measure what today actually took

Session time, in this order of preference:

1. The session transcript. Find the most recently modified `.jsonl` for the current project under `~/.claude/projects/`, read the first and last timestamps, and ignore gaps longer than 5 minutes (the user was away).
2. If that is not available, estimate from the conversation and prefix the number with `~`.

Then add a **review allowance** of 15% of the baseline midpoint. This covers the checking, fixing and polishing the user still does after the session. If the user states their own review time, use that instead.

### 5. Do the subtraction

```
saved = baseline − session time − review allowance
```

Use the low and high ends of the tier to get a range, and the midpoint as the single headline number. If the result is under 30 minutes or negative, say so plainly ("about even this time"), log zero, and skip the card. Do not round up.

### 6. Classify: saved or bonus

- **saved** (default): work the user would have done anyway, by hand.
- **bonus**: work that only exists because AI made it cheap. Use this when the user said so during the session ("I'd never have bothered", "nice to have", "just trying something").

Bonus hours are not time saved. They are things that now exist. Report and total them separately. If the user replies `bonus` or `saved` after the output, flip the last log entry and re-render its card.

### 7. Pick a fun unit

Read the units table in `baselines.md`. Pick a unit where the headline number converts to something between 0.5 and 20. Check the last few log entries and do not repeat a unit used in the last three. One unit per output, one decimal at most.

### 8. Print it

Exactly this shape, nothing before or after:

```
⏱  Used to take: 3–5 h   (script · standard: one API, error handling, config)
    Today: 25 m session + ~0.6 h review
    Saved: ~3 h. That's 1.5 football matches.
    Total so far: 215 h saved · 64 h bonus
    Card: ~/.claude/used-to-take/cards/2026-12-16-script-sync-crm.svg
```

The bracket on the first line names the deliverable, the tier, and the two or three signals that decided the tier. That is the whole explanation the user gets unless they ask for more.

For a bonus entry, replace the third line with `Bonus: ~3 h of work that would not exist otherwise.`

No disclaimers, no method notes, no follow-up question.

### 9. Render the card

Run the script in this skill's folder:

```bash
python3 scripts/card.py --saved 3.1 --unit football \
  --deliverable "Script: sync CRM contacts" \
  --low 3 --high 5 --session-min 25 --review-h 0.6 \
  --total-saved 215 --kind saved
```

It writes a 1080 × 1350 SVG to `~/.claude/used-to-take/cards/` and prints the path. Put that path on the last line of the output. Do not open the file unless the user asks for the card; when they do, open it with the system's default opener (`open` on macOS, `xdg-open` on Linux, `start` on Windows).

If `python3` is not available, skip the card line and carry on.

### 10. Log it

Append one line to `~/.claude/used-to-take/log.jsonl` (create the folder and file if missing):

```json
{"date":"2026-12-16","deliverable":"Script: sync CRM contacts","category":"script","tier":"standard","signals":["one API","error handling","config"],"baseline_low_h":3,"baseline_high_h":5,"session_min":25,"review_h":0.6,"saved_h":3.1,"kind":"saved","unit":"football","card":"2026-12-16-script-sync-crm.svg"}
```

Read the file first to compute the totals for the output. The log and the cards stay on the user's machine. Never send them anywhere.

## Totals

When asked for totals, read the log and print:

```
⏱  Since 3 Nov 2026: 41 deliverables
    Saved: 212 h. That's 5.3 working weeks.
    Bonus: 64 h of things that would not exist otherwise.
    Biggest: 5-page website (61 h) · Most common: slide decks (14)
```

Then render one card for the total with `--saved <total> --deliverable "<N> deliverables since <date>"`. If the log is empty or missing, say there is nothing logged yet.

## Rules

- Evidence first, tier second, number last. Never start from a number and justify it.
- One tier's range, never the whole row.
- Never count the same deliverable twice, including across sessions that revise it. A revision logs only the extra work.
- Never compare the user to other people or present the number as a productivity score.
- The user's own baseline beats the table.
