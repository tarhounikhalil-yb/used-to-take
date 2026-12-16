# used-to-take

> "This used to take three weeks and two people."

If you catch yourself saying that after every Claude session, and then doing the maths in your head, this skill does the maths for you so you can stop.

When you finish a deliverable, it tells you what the work used to take before AI, what it took today, and what the difference is worth in a unit you can picture.

```
⏱  Used to take: 16–40 h   (landing page · standard: copy from scratch, responsive, working form)
    Today: 1 h 10 m session + ~4 h review
    Saved: ~23 h. That's Madrid → New York almost three times.
    Total so far: 212 h saved · 64 h bonus
    Card: ~/.claude/used-to-take/cards/2026-12-16-landing-page.svg
```

And it draws you a card.

![Four sample cards: a flight map, a running track, working weeks and a trip to the Moon](assets/cards.png)

## What it covers

Not only code. Decks, documents, reports, spreadsheets, models, research briefs, email sequences, landing pages, websites, mockups, scripts, internal tools: 33 deliverable types, each split into light, standard and heavy. The full list and the hours behind each are in [`baselines.md`](skills/used-to-take/baselines.md).

## Install

```bash
git clone https://github.com/tarhounikhalil-yb/used-to-take.git
mkdir -p ~/.claude/skills
cp -r used-to-take/skills/used-to-take ~/.claude/skills/
```

Restart Claude Code. No hooks, no account, no telemetry. Cards need `python3` (standard library only); without it you still get the text.

## Use

- **Automatic**: finish something and it prints once.
- **On demand**: `/used-to-take`
- **Open the last card**: `/used-to-take card`
- **Your running total**: `/used-to-take total`
- **Reclassify the last entry**: reply `bonus` or `saved`
- **Your own baseline**: say "this used to take me two days" and it uses that instead of the table.
- **Text only**: say "no cards".

## How the number is made

```
saved = pre-AI baseline − session time − review allowance
```

1. **Evidence.** The skill counts what was actually produced: slides, pages, tabs, formulas, files, outside services, whether the content was supplied or written, whether the design was custom.
2. **Tier.** It matches that evidence to light, standard or heavy for the deliverable. A one-file script with one input is 1–2 hours. The same script with an API, error handling and config is 3–5. Add authentication, scheduling and retries and it is 6–10. You see the tier and the signals that decided it on the first line.
3. **Session time.** Read from the session transcript, ignoring gaps over 5 minutes.
4. **Review allowance.** 15% of the baseline, for the checking and polishing you still do afterwards.

It reports a range first and a single number second, and it never rounds up.

## Cards

Every logged deliverable gets a 1080 × 1350 SVG in `~/.claude/used-to-take/cards/`. Each unit has its own drawing:

| Unit | Drawing |
|---|---|
| Madrid → New York | Flight path over the North Atlantic |
| Marathon | Running track |
| Football match | Pitch |
| Trip to the Moon | Earth-to-Moon trajectory |
| Working days, weeks, months | Filled grid, last cell partly filled |
| Nights of sleep | Row of moons |
| Sitcom episodes, film trilogy | Row of screens |

You can also make one by hand:

```bash
python3 ~/.claude/skills/used-to-take/scripts/card.py --saved 23 --unit madrid-new-york \
  --deliverable "Landing page with signup form" --low 16 --high 40
```

SVG opens in any browser. To post one, export it to PNG from the browser or any design tool.

## Saved vs. bonus

A lot of what gets built with AI would never have been built by hand. That is not time saved. Nobody was going to spend 40 hours on it.

So the skill keeps two totals:

- **Saved**: work you would have done anyway.
- **Bonus**: things that exist only because they became cheap to make.

The split is the honest answer to "where did all the saved time go?" Part of it was never saved. It was spent on more.

## Honest limits

- The baselines are rough estimates, not research findings. They are a starting point.
- The tier is judged by the model, so two runs on the same work can differ.
- It measures tasks, not your week. Saving 20 hours on a task does not mean you got 20 hours back.
- Tested lightly. Expect rough edges and open an issue when you hit one.

## Privacy

One line per deliverable is appended to `~/.claude/used-to-take/log.jsonl`, and cards are written next to it. Nothing leaves your machine. Delete the folder to reset your total.

## Contribute

The most useful contribution is a better baseline. If you did one of these jobs for years and a tier looks wrong, open a pull request on `baselines.md` with your number and one line on where it comes from. New deliverables, new units and new card drawings are welcome too.

## Credits and licence

Made by Khalil Tarhouni. MIT licence: use it, fork it, rename it. Map outline from Natural Earth (public domain).
