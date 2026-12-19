# MOMQUIZ

KRONOS's mood quizlet: 'mood of me'. Six quick steps (mood bucket, texture word, gut pick, then three awareness lines), submit, "kept", and the window closes. No streaks, no scores.

Part of [KRONOS Quizlets](../README.md), a companion to [KRONOS](https://github.com/meandgrok/kronos-tool).

## Run it standalone

Python 3.9 or newer; nothing to install.

```
cd momquiz
python run-standalone.py
```

Then open http://127.0.0.1:43351/ in your browser (`--no-open` skips opening the browser; Ctrl+C stops it). On Windows, `run.bat` does the same when ROM DECK is not beside it. You can also run `python server.py` directly. Set `MOMQUIZ_PORT` to use a port other than 43351.

`kronos.mom` · port **43351** · small card 520x640 · spec: `DESIGN.md`

- `wheel.yaml`: the buckets, textures and gut picks. Edit freely; it is read fresh each time. A word you add with "my word isn't here" is appended to it.
- Each quizlet lands in `store/` (made on the first save) as a chip plus a rosedoc:
  - `store/quizlets-<binid>.rosebin/<date>_<time>_<texture>-<id>.chip`: the picks, moon phase and sun sign (data only)
  - `store/journal/<date>_<time>_<texture>.rosedoc/`: the three answers in `file.md` (same-minute clashes get `-b`, `-c`)
- Moon phase and sun sign are worked out locally, offline.
- Skins come from a parent `.mypi/skins`, then `Maker_CC/ROM_DECK/skins` above, then the bundled `vendor/skins`. A standalone copy never creates a `.mypi/` folder.

## With ROM DECK

Inside a Pocket ROM collection, `run.bat` / `run-in-deck-host.py` opens MOMQUIZ in the ROM DECK Deck Host window.
