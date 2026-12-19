# DADQUIZ

KRONOS's 'Doing and Done'. Start an activity, mark it done with a short accomplishment form, and get gold stars. Stars only ever get added.

Part of [KRONOS Quizlets](../README.md), a companion to [KRONOS](https://github.com/meandgrok/kronos-tool).

## Run it standalone

Python 3.9 or newer; nothing to install.

```
cd dadquiz
python run-standalone.py
```

Then open http://127.0.0.1:43352/ in your browser (`--no-open` skips opening the browser; Ctrl+C stops it). On Windows, `run.bat` does the same when ROM DECK is not beside it. You can also run `python server.py` directly. Set `DADQUIZ_PORT` to use a port other than 43352.

`kronos.dad` · port **43352** · small card 520x640 · spec: `DESIGN.md`

- **doing**: start form (activity, optional intent), open cards with a quiet "so far" timer, and per card: done, set down, carry over. Several can be open at once.
- **set down** items can be picked back up or carried over; they never cost stars.
- **star shelf**: stars today, this week, this moon and all time, stars by day, and recent dones with their proud-of lines.
- `stars.yaml`: the star rules (always 1, bonuses, cap 3). All suggestions; edit freely.
- Each activity lands in `store/` (made on the first save) as a chip plus a rosedoc, written at start and updated at each change:
  - `store/activities-<binid>.rosebin/<date>_<time>_<slug>-<id>.chip`: status, times, picks, stars (data only)
  - `store/journal/<date>_<time>_<slug>.rosedoc/`: intent, what I did, how it went, proud of, set-down reason in `file.md`
- Skins come from a parent `.mypi/skins`, then `Maker_CC/ROM_DECK/skins` above, then the bundled `vendor/skins`. A standalone copy never creates a `.mypi/` folder.

## With ROM DECK

Inside a Pocket ROM collection, `run.bat` / `run-in-deck-host.py` opens DADQUIZ in the ROM DECK Deck Host window.
