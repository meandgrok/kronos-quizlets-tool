# DADQUIZ · DESIGN

> status: **draft, draft for review** · 2026-10-13 · maker: KRONOS
> DADQUIZ = 'Doing and Done'.
>
> Dads are supposed to notice what you did and give you a gold star.

## what it is

A small KRONOS rom, the sibling of MOMQUIZ. MOM asks how you are; DAD notices what you did.
You put in an activity you're starting. Later you say it's done, fill out a short accomplishment form, and DAD gives gold stars.
No streaks to break, no scores to lose. Stars only ever get added.

## the flow

### 1. start

A tiny start form:

- **activity** (required): what you're starting, e.g. "clean the launcher recipes"
- **intent** (optional): one line on why, or what done looks like

Submit, and the activity goes into **doing**.

### 2. doing

- The activity shows as an open card with a quiet running timer (started at, time so far).
- The timer is only for noticing. It never nags, alarms or counts down.
- Whether several activities can be open at once is an open question (see below). The suggested default is yes, as a short stack of open cards.

### 3. done

Tap **done** on a card, and the accomplishment form opens:

- **what you did**: free text, prefilled with the activity, so you can say what actually happened
- **how it went**: a quick pick (smooth / bumpy / messy / surprising), plus an optional line
- **proud of**: one line, the bit worth a star
- **effort** *(maybe)*: light / steady / big
- **difficulty** *(maybe)*: easy / medium / hard

Submit, DAD gives the stars, a short "gold star" moment shows, and the card moves to the shelf.

## gold stars (suggestions)

All of these are **suggestions**, to be tuned:

- **Always one star** for anything marked done, however small.
- **Bonus stars**:
  - finishing something carried over from an earlier day (+1)
  - finishing something marked hard or big effort (+1)
  - coming back to an activity that was set down (+1)
  - a written proud-of line (+1, a small nudge to name it)
- A cap per activity (e.g. 3) so it stays sweet, not a points game.
- **Star shelf**: a tally view with stars by day, week and moon, the recent dones with their proud-of lines, and a running total that only grows.

## unfinished and set-down

Gentle, no shame:

- An open activity can just stay open. No overdue colour, no red.
- **set down** (not "abandoned") closes it without a done form; one optional line on why.
- **carry over**: an open or set-down activity can be carried to another day, in the spirit of KRONOS's migration idea. Finishing it later earns the carried-over bonus star.
- Set-down items stay in the record, so the rhythm bot sees them, but they never cost stars.

## storage

One markdown file per activity, named `date_time_slug`, with the start time and an activity slug:

    2026-10-13_2041_clean-launcher-recipes.md

If two clash, add `-b`, `-c`. The file is written at start and updated at done, set-down or carry-over.

Front matter: `started`, `done`, `duration`, `stars`, `moon_phase`, `sun_sign` (both calculated locally and offline, like MOMQUIZ), plus `status` (doing / done / set down) and the short form picks.
Body: intent, what you did, how it went, proud of.

### example

```markdown
---
started: 2026-10-13T20:41:00-04:00
done: 2026-10-13T21:26:00-04:00
duration: 45m
status: done
stars: 2
star_reasons: [done, carried over]
how_it_went: bumpy
effort: steady
moon_phase: waning crescent
sun_sign: libra
---

## activity
Clean the launcher recipes.

## intent
So the ROM Launcher only shows carts that open.

## what I did
Pointed KRONOS and MEM DECK at the new folder; marked the old-box ones for later.

## how it went
Bumpy; half of them live in the old box.

## proud of
The launcher opens KRONOS again.
```

## later reader (out of scope for v1)

The same rhythm bot that reads MOMQUIZ reads these too, side by side:
what you were doing when you felt a certain way, what tends to get finished and when, and how moods sit around dones.
It feeds KRONOS's day energy and learn-me mode. v1 only has to write clean, regular files.

## rom shape

Same shape as KRONOS and MOMQUIZ:

    DADQUIZ/
      DESIGN.md
      README.md
      rom.manifest        # title, sku, id, profile, size, rom_dir, port, producer KRONOS
      run.bat             # python run-in-deck-host.py
      run-in-deck-host.py # opens The Deck Host from the ROM DECK beside it
      server.py           # stdlib Python: serves rom/, /api/health, /api/doing, POST /api/start, /api/done, /api/setdown
      stars.yaml          # editable star rules (suggested)
      rom/                # index.html, app.js, app.css
      activities/         # the .md files (location is an open question)

- **port:** TBD
- **SKU:** `kronos.dad`
- **profile:** small card, like MOMQUIZ, with a wider star shelf view

## open questions

- **Several open at once?** Allow a stack of doing cards, or one at a time?
- **Star rules.** Which bonuses are real, and is there a cap?
- **Effort and difficulty.** Keep both, one, or neither?
- **Data folder.** Inside the rom, or shared with MOMQUIZ and KRONOS for the rhythm bot?
- **KRONOS link.** Should starting an activity from a KRONOS task (or carrying one over) be a direct handoff?
- **Palette and visuals.** What do the gold stars and the star shelf look like?
