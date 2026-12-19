# MOMQUIZ · DESIGN

> status: **draft, draft for review** · 2026-10-13 · maker: KRONOS
> MOMQUIZ = 'mood of me'.
>
> Moms are supposed to ask "how are you?" and help you learn your feeling words.

## what it is

A small KRONOS rom. It's a journaling tool shaped like a quizlet, or a mood ring.
Open it any time, answer six quick steps, submit. It closes after the submit.
No streaks, no scores. One quizlet is one moment.

## the flow

1. **Mood bucket.** Pick one: anger, sadness, fear, joy, etc. (table below).
2. **Texture.** Pick a sub-texture word from that bucket's mood-wheel list, e.g. *livid*, *forlorn*.
   The point is to grow feeling vocabulary, so show the words big and readable, with a short hint on hover.
3. **Gut pick.** A Rorschach-ish pick: tap whichever option pulls you, without thinking.
   The pick **type is fixed per bucket** (anger is always shapes, sadness is always colors), so over time the same kind of image means the same feeling.
4. **What is happening right now?** One free-text awareness line or paragraph.
5. **What did you just finish?**
6. **What did you want to do next?**

Submit, write the file, show a one-line "kept", then close the window.

## starter tables (editable)

All of this is a **starter set, meant to be edited**. Suggested home: one hand-editable YAML file,
e.g. `wheel.yaml` beside the rom, read at startup so you can add, cut or rename words without touching code.

### buckets and textures

| bucket   | textures |
| -------- | -------- |
| anger    | livid, irritated, resentful, bitter, frustrated, indignant, jealous, hostile, annoyed, furious, betrayed |
| sadness  | forlorn, lonely, grieving, hollow, wistful, disappointed, heavy, homesick, hurt, melancholy, numb |
| fear     | anxious, uneasy, dread, panicked, insecure, overwhelmed, rattled, wary, exposed, worried, frozen |
| joy      | elated, content, playful, proud, grateful, giddy, hopeful, delighted, cozy, free, radiant |
| love     | tender, adoring, devoted, warm, longing, safe, fond, close, cherished, open |
| surprise | startled, amazed, confused, awed, jolted, curious, dazed, astonished, bewildered |
| shame    | embarrassed, guilty, small, exposed, regretful, sheepish, humiliated, unworthy, awkward |
| calm     | peaceful, steady, quiet, rested, grounded, mellow, clear, at ease, spacious, still |

### gut-pick sets (one fixed type per bucket)

anger = shapes and sadness = colors are the original picks. **The rest are suggestions.**

| bucket   | pick type | options |
| -------- | --------- | ------- |
| anger    | shapes    | spike, jagged star, triangle, broken square, zigzag, spiral, hook, crack, flame, knot |
| sadness  | colors    | slate, indigo, dusty rose, rain grey, faded teal, ash, deep plum, fog white, ink blue |
| fear     | weather *(suggested)* | fog, distant thunder, hail, sleet, heat haze, gale, black cloud, first drops, static air |
| joy      | sounds *(suggested)*  | bells, birdsong, laughter, crackling fire, wind chimes, a kettle, a drum, a music box, waves |
| love     | textures to touch *(suggested)* | velvet, warm stone, wool, petals, sand, silk, fur, bread crust, moss |
| surprise | animals *(suggested)* | hare, owl, cat, deer, jay, fox, moth, frog, lizard |
| shame    | places *(suggested)*  | closet, hallway, empty stage, attic, under a bed, waiting room, back row, stairwell |
| calm     | light *(suggested)*   | dawn, lamplight, candle, moonlight, overcast noon, dusk, window glow, starlight, sunbeam |

Each option can carry a small picture or swatch later (see open questions). v1 can show words alone.

### YAML sketch

```yaml
# wheel.yaml · edit freely
buckets:
  anger:
    textures: [livid, irritated, resentful, bitter, frustrated]
    pick_type: shapes
    picks: [spike, jagged star, triangle, broken square, zigzag]
  sadness:
    textures: [forlorn, lonely, grieving, hollow, wistful]
    pick_type: colors
    picks: [slate, indigo, dusty rose, rain grey, faded teal]
```

## storage

One markdown file per quizlet, named `date_time_texture`:

    2026-10-13_2033_livid.md

If two land in the same minute with the same texture, add `-b`, `-c`.

Front matter: `when`, `bucket`, `texture`, `pick_type`, `pick`, `moon_phase`, `sun_sign`.
Moon phase and sun sign are **calculated locally and offline** (a plain lunar-cycle formula from a known new moon, and fixed sun-sign date ranges; no network, no library needed).
Body: the three awareness answers.

### example

```markdown
---
when: 2026-10-13T20:33:00-04:00
bucket: anger
texture: livid
pick_type: shapes
pick: jagged star
moon_phase: waning crescent
sun_sign: libra
---

## happening right now
The launcher won't find half my carts and I just moved everything.

## just finished
Writing the quest code spec.

## wanted to do next
Make tea and look at my day book before bed.
```

## later reader (out of scope for v1)

A worker bot reads the quizlet folder and finds rhythms (time of day, moon phase, bucket runs, what came before or after).
It feeds KRONOS's **day energy** and **learn-me mode**. v1 only has to write clean, regular files so that reader is easy later.

## rom shape

Same shape as KRONOS:

    MOMQUIZ/
      DESIGN.md
      README.md
      rom.manifest        # title, sku, id, profile, size, rom_dir, port, producer KRONOS
      run.bat             # python run-in-deck-host.py
      run-in-deck-host.py # opens The Deck Host from the ROM DECK beside it
      server.py           # stdlib Python: serves rom/, /api/health, /api/wheel, POST /api/quizlet
      wheel.yaml          # the editable tables
      rom/                # index.html, app.js, app.css
      quizlets/           # the .md files (location is an open question)

- **port:** TBD
- **SKU:** `kronos.mom`
- **profile:** small, a short card (around 520x640 suggested)
- Closing after submit: the page asks the Deck Host window to close once the save comes back ok.

## open questions

- **Data folder.** Keep quizlets inside the rom, beside the KRONOS `book\`, or somewhere shared that the worker bot and KRONOS both read?
- **Palette and visuals.** What does a gut-pick option look like: words, swatches, little drawings? And what is the overall look (mood-ring gradient, paper quiz, something else)?
