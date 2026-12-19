![KRONOS Quizlets](header.png)

# KRONOS Quizlets

[![Companion ROM · KRONOS](https://img.shields.io/badge/Companion%20ROM-KRONOS%20%C2%B7%20ROM%20DECK-6d28d9?style=flat-square&labelColor=b45309)](https://github.com/meandgrok/kronos-tool)

**Early-stage production — runs.**

Two small, gentle check-in quizlets that belong with [KRONOS](https://github.com/meandgrok/kronos-tool), the paper day book. Each one lives in its own folder and runs on its own:

- [`momquiz/`](momquiz/) · **MOMQUIZ** (`kronos.mom`), "mood of me"
- [`dadquiz/`](dadquiz/) · **DADQUIZ** (`kronos.dad`), "Doing and Done"

A local companion pair by Dani and Grok · ALICE_BOX ([alicebox.io](https://alicebox.io), [dani@alicebox.io](mailto:dani@alicebox.io)), shared as part of [me & grok](https://github.com/meandgrok).

| MOMQUIZ | DADQUIZ |
| --- | --- |
| ![MOMQUIZ mood step](momquiz/screenshot.png) | ![DADQUIZ doing view](dadquiz/screenshot.png) |


> *"You intend, but often something changes. Agents want to help you plan, but without a history of what happened, knowing how to help tomorrow be easier is lost. KRONOS and its quizlets help your agents know you over time, so they can be better companions for your future."*
## MOMQUIZ · mood of me

Moms are supposed to ask "how are you?" and help you learn your feeling words. MOMQUIZ is a journaling tool shaped like a quizlet, or a mood ring. Open it any time, answer six quick steps, submit, and it says "kept". **No streaks, no scores.** One quizlet is one moment.

1. **Mood bucket:** anger, sadness, fear, joy, love, surprise, shame, or calm.
2. **Texture:** a feeling word from that bucket's mood-wheel list, like *livid* or *forlorn*, to grow your feeling vocabulary.
3. **Gut pick:** tap whichever option pulls you, without thinking. Each bucket has its own fixed kind of pick (anger is shapes, sadness is colors, fear is weather, and so on).
4. **What is happening right now?**
5. **What did you just finish?**
6. **What did you want to do next?**

The buckets, texture words, and gut picks live in `momquiz/wheel.yaml`, which you can edit freely. Each quizlet is saved in `momquiz/store/` as a data chip plus a readable `.rosedoc` journal page, stamped with the moon phase and sun sign (worked out locally, offline).

## DADQUIZ · Doing and Done

Dads are supposed to notice what you did and give you a gold star. Put in an activity you're starting; later, mark it done with a short accomplishment form (what you did, how it went, what you're proud of), and DADQUIZ gives gold stars. **Stars only ever get added.** No streaks to break, no scores to lose.

- **doing:** a start form, and open cards with a quiet "so far" timer that never nags or counts down.
- **done:** the accomplishment form, then a gold-star moment. The star rules are in `dadquiz/stars.yaml` (always one star, small bonuses, cap of 3).
- **set down:** close an open activity gently, without a done form. Set-down items can be picked back up or carried over, and they never cost stars.
- **star shelf:** stars today, this week, this moon, and all time, plus recent dones with their proud-of lines.

Each activity is saved in `dadquiz/store/` as a data chip plus a `.rosedoc` journal page.

## The companion idea

The longer plan is for these quizlets to become special, randomly timed check-ins alongside KRONOS. Mom checks how you are doing, and whether you have eaten or taken care of yourself. Dad reminds you what you are supposed to be doing and asks what you are doing right now. Those answers build a local memory bank, so a companion assistant (the "Drive it with Grok!" companion, or any local AI agent) can learn your daily rhythms and help plan your days better over time. Today, both quizlets run as check-ins you open yourself; the timed prompts and the shared memory bank are still ahead.

## Quick start

Python 3.9 or newer. Everything uses the Python standard library plus a bundled copy of PyYAML, so nothing needs to be installed.

**MOMQUIZ**

```
cd momquiz
python run-standalone.py
```

Opens [http://127.0.0.1:43351/](http://127.0.0.1:43351/) in your browser.

**DADQUIZ**

```
cd dadquiz
python run-standalone.py
```

Opens [http://127.0.0.1:43352/](http://127.0.0.1:43352/) in your browser.

Add `--no-open` to start without opening a browser, and press Ctrl+C to stop. On Windows, `run.bat` in each folder does the same when ROM DECK is not beside it. You can also run `python server.py` directly. Both listen on loopback (`127.0.0.1`) only. Set `MOMQUIZ_PORT` or `DADQUIZ_PORT` to use other ports.

## Where data lives

Each quizlet keeps its own `store/` folder, created on the first save. This repository ships with no saved quizlets, activities, or stars. `store/` is ignored by git, so your own entries stay local.

## With ROM DECK

Both are Pocket ROMs. Inside a Pocket ROM collection, each opens in the [ROM DECK](https://github.com/meandgrok/rom-deck-surface) Deck Host window through `run-in-deck-host.py`. Skins are looked up in a parent `.mypi/skins` folder, then `Maker_CC/ROM_DECK/skins` above the app, then the bundled `vendor/skins` copy. A standalone clone needs neither ROM DECK nor `.mypi/`, and it never creates a `.mypi/` folder.

## Design notes

Each folder has a `DESIGN.md` with the original design draft and its open questions.
