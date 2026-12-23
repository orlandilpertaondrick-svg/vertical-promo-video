# Miniature-town style (example `examples/town/`) (English translation of `references/style-town.md`)

The method comes from a delivered multi-store acquisition film; the example's stores, copy and all 8 plates are newly made fictional content (chain-store inspection). The core idea: **one 3D miniature model + time and light tell the story + an information layer drawn in code**. Realism comes from AI-generated plates; every word, number and motion is drawn by code, so editing copy never requires regenerating assets.

## 1 When to use it

| | Miniature town (town) | UI cards (jiance) |
|---|---|---|
| Good for | "Managing many similar things": stores, branches, sites, devices, projects, customers | "Processing one piece of material": chat → work order, form filling, reports |
| Feel | Realistic and emotional; good for stopping the scroll in feeds | Dense and professional; good for sales sending it privately |
| Assets | A new setting needs new AI plates | Pure code, no external models |

The two use completely different visual grammars: alternate them when making several films in a row, to avoid "too similar to the last one".

## 2 Three depths of reuse (agree on one with the user first)

| Depth | What changes | Good for |
|---|---|---|
| **A Content only** | `CONTENT` in `film.html` (+ small timing and voice-over tweaks if needed) | Still "many stores / branches / shops": restaurant chains, pharmacies, franchise supervision |
| **B New setting** | A + regenerate the 8 plates + re-measure `GEO` | The objects aren't shops: construction sites, factory equipment, warehouses, housing estates. The narrative skeleton stays |
| **C Method only** | Rewrite the shots, keep the skeleton from section 3 and the methods from sections 5–7 | The objects aren't "many of a kind", or the user wants something fresh |

## 3 Narrative skeleton (ready to reuse)

1. **Still not done at midnight** (big clock + count remaining; frame 0 is the cover; the number changes within 3 seconds)
2. **Checking one by one by hand** → clock fast-forwards → **one is still missed**
3. **The consequences of the miss** stack up → the customer asks
4. **Nagging pops up from every direction**
5. **The turn at about 15 seconds**: the system, as a "building", rises behind the town, lights up, and morning comes
6. **Three-step solution**: see everything at a glance → spot problems and rank them (a person confirms) → results go out together (a person confirms)
7. **One dashboard + audit trail**
8. **Same people, more managed**: a new row really grows in the plate, the count climbs from 30 and stops at N

Time itself is the plot: midnight → lights out → overcast → that night → dawn → sunrise → daytime. Each shot has different light, so the film stays varied without changing scenes.

## 4 Steps

```bash
python3 -I ~/.claude/skills/vertical-promo-video/scripts/new_project.py "<project-folder>" --from town --lang en
```

A new project renders right away (plates included, synthesized music, no voice-over). `film.html` starts with five blocks; edit them in order:

1. **Content `CONTENT`**: every on-screen word is here; the page HTML has no copy. Main captions are 84px, ≤11 Chinese characters per line. The number of items is matched to the animation, so change the words, not the count: `risks` 3 (one `house` each of hero / second / amber), `reports.lines` 3, `todos.lines` 3, `effects` 3, `log` 3, `nags` 5. If a count is off, `check.py` says which one; to really add or remove items, change the matching timing table in the code (`NAGS`, `LOG`…) as well
2. **Asset switches `ASSETS`**: `opening` (number of frames of an AI opening video), `showGeo` (coordinate overlay), `aiAudio` (AI music + voice-over)
3. **Plate coordinates `GEO`**: leave alone for the same town. With new plates: turn on `showGeo` and capture with `check.py --times=1,22,55`; roof numbers, the three desk points, the lantern and the lighthouse reveal box must all land in the right places. For exact numbers, make a coordinate grid with `tools/plates.py grid`. Turn it off before export
4. **Timing**: `T` shot start/end → in-shot time points → `CLK` the on-screen clock → `VO` voice-over table. Apart from the first few seconds everything is written as "shot start + seconds" (`T.s8+5.4`), so changing one number in `T` moves that shot's actions, SFX, clock and voice-over together; if a shortened shot puts actions out of order or past its end, the page stops with an error naming them
5. Animation code: normally untouched

The total of 30 comes from the 30 roof points in `GEO.shops` (6×5 grid order: 5 rows from back to front, 6 buildings per row from left to right). If the buildings in the plate don't form a neat grid, measure them one by one; if there are fewer than 30 buildings, put two points on a wide one. If you have a different number of objects, write the big number in the copy ("hundreds of sites") and keep the counter at 30. To really change the total: give `GEO.shops` a new set of NC×NR points → change `NC`/`NR` → every index in `GEO.hot` (`k`), `DONE0`, `PLANES`, `NAGS` and `EXPORT` must be below the total (counting from 0) → edit the sentences in `CONTENT` and the voice-over that say 30 by hand. The counter and "how many left" are computed; an index out of range or too few points raises an error.

After every round: `check.py` → look at the overview → `render.py`.

## 5 Generating the plates (depth B)

The example's 8 plates were made exactly this way: one conversation, about 40 minutes (not counting measuring coordinates).

**Tool**: any image model that can keep editing an earlier image in the same conversation. The example used the Gemini web app's image creation with aspect ratio 9:16 and resolution 2K (1530×2720 output). 1K output is smaller than the 1080×1920 frame, so it is upscaled once in the film and goes soft when S3 pushes in 1.6×. Downscale the 2K output to 1080×1920 (JPEG quality 88) before putting it in `img/`; the film reads plates at 1080×1920.

**Star, not chain**: make one daytime master first. After that, every plate is a single edit from one already-final image (mostly the master; the lights-off plate and the night lighthouse come from night; dawn, sunrise and the new row come from day, see the table); never keep editing an image that was itself a retry. Each extra layer of edits makes the buildings drift a little more. Daytime images (the master and `day`, which has the lighthouse) have the clearest geometry, so night and dawn edits from them stay stable.

| File (`img/`) | Edited from | Change only | Finish |
|---|---|---|---|
| (master, not in the film) | — | Daytime, no lighthouse | |
| `town_night.jpg` | master | Late night, about two thirds of the windows lit | `check` |
| `town_night_dim.jpg` | night | 2:40 am, nearly all lights off, only the missed store still lit | `check` |
| `town_overcast.jpg` | master | Next day, overcast, all lights off | `check` |
| `town_night_tower.jpg` | night | Add only a lighthouse (standing for the system) | `lock` (night as base) |
| `town_day.jpg` | master | Add only the same lighthouse (daytime, lantern unlit) | `check` |
| `town_dawn.jpg` / `town_sunrise.jpg` | day | Blue-hour dawn / sunrise | `check` |
| `town_day_plus5.jpg` | day | Add only a row of 5 new stores at the edge of the base | `lock` (day as base) |

After each plate, run `tools/plates.py` (Pillow only; see "Requirements" in README.en.md):

- `check original new`: measures whether buildings moved; dx and dy must both be 0 for a clean crossfade. All 8 example plates are 0. If not, regenerate; `--fix output` can shift and scale it back but leaves a missing strip at an edge, so use it only for 1–2 px
- `lock original with-addition output`: finds what changed from the pixel difference between the two images (adding the lighthouse means the lighthouse area), keeps only that and puts everything else back from the original; it prints the changed area. Nothing else visibly changes when the lighthouse is revealed or the new stores appear (pixel-identical only if you save as `.png`; `.jpg` has tiny compression differences). If the changed area is much larger than what you added, the model touched other things: regenerate
- `grid image x0,y0,x1,y1`: enlarges one area 2× with a 25/50 px coordinate grid (`out/grid.jpg`) for measuring `GEO`; all coordinates are pixels on the 1080×1920 plate

The two lighthouse plates (night_tower, day) are generated separately and the tower must sit in the same place: generate day right after night_tower and say "the same lighthouse as in the most recent image"; afterwards compare the tower-top coordinates of both with `grid`.

Master prompt (what the example actually used; change the bold parts for a new scene):

> Vertical 9:16 key art. Isometric 3D miniature diorama of **a lively small shopping district: 30 chunky little shop buildings with FLAT roofs, arranged as a 6 by 5 grid separated by light grey streets with white crosswalks, on a thick square base plate of warm honey-sand stone**. High three-quarter isometric angle; the whole base plate is a diamond: left corner about 1% from the left edge, right corner about 1% from the right edge, top corner at about 45% of the frame height, bottom corner at about 84%. **Buildings: cream, white, peach and terracotta walls, big glass shopfronts, flat roofs in deep teal, sage green and slate blue with tiny rooftop planters, striped fabric awnings in teal, mustard and coral.** Plenty of small round trees, tiny street lamps, a few tiny scooters and bicycles. In the front-left corner of the base plate a tiny outdoor office desk with a desk lamp, a computer, a tall stack of papers and one small person sitting at it. Bright clear late-morning daylight, tilt-shift photography, shallow depth of field, matte clay and paper-craft texture. The top 40% of the frame is a large clean very light pale sky, completely empty, kept for dark text overlay. No tower, no text, no letters, no numbers, no logos, no signs.

Relighting pattern (in one conversation, name the source by its position; replace N with that image's number in the conversation):

> Edit the DAYTIME image (image N in this chat). Keep the exact same district: every building, roof, awning, street, tree, the desk with the tiny person, the base plate and the camera framing absolutely identical, at the same positions. Change only the time and lighting to **…**. Vertical 9:16, no text, no letters, no logos.

Adding-something pattern (the lighthouse; the new row works the same way):

> …identical. Add only one new object: **a tall slender miniature lighthouse-style watchtower standing on the ground just behind the far back-right edge of the base plate, its centre at about 82% of the frame width; white tower with deep teal bands, a small gallery railing, and a glass lantern room at the top glowing warm golden-white. The top of the tower reaches about 26% from the top of the frame.** No light beams. Everything else unchanged.

When adding the lighthouse to the daytime image, write `the exact same … watchtower as in the most recent image, at exactly the same position and size` so the towers in the two plates line up.

Dawn and sunrise (change the bold part to the matching time and light):

> …Change only the time and lighting to **early blue-hour dawn, a few windows still lit, the lighthouse lantern glowing softly**. The top 40% of the sky stays fairly dark and saturated deep navy so white text stays readable; any warm glow only low near the horizon. Vertical 9:16, no text, no letters, no logos.

New row of stores:

> …identical. Add only one new short row of **5 small new shops** on a new extension of the same thick honey-sand stone base plate at the **front-right edge**, same miniature clay style, fresh brighter colours so they read as new. Everything else unchanged.

Even when asked for "the same thick base", models often draw only a thin slab, and the new shops tend to come out too bright, as if pasted on. The example lowers the saturation of that row and warms it slightly so it shares the town's palette.

Models often draw fewer than 30 buildings (the example has 29). No need to regenerate: put two points on one wide building (see section 4); the film draws only one check mark there.

Three things the example had to redo:

1. **The sky must keep getting brighter**: for dawn and sunrise, say the top 40% is `fairly dark and saturated … so white text stays readable`, with the warm glow only near the horizon. The first sunrise sky was too pale and the white caption almost disappeared; the first dawn was brighter than the sunrise, so the crossfade looked like night falling again
2. Daytime and overcast use dark text: write `very light pale sky, kept empty for dark text`
3. Name the missed store in the lights-off plate (`Only ONE building is still lit: the teal-roofed rounded corner shop in the very centre`), measure `GEO.hot.hero` on that building, and aim the S3 push-in (the `fx`/`fy` of the `T.s3` row in `CAM`) at it

**Coordinates to measure** (`GEO`): `shops`, 30 roofs · `desk`, three points: the person, the paper stack, the computer · `lantern`, the lantern room · `towerClip`, the rectangle the lighthouse is revealed in · `hot`, roof and shopfront of the three problem stores · `plusTag`, the new-stores label.

**"One checked, one goes dark" needs no extra coordinates**: the code lays the lights-off plate over the night plate and, as each store is checked, reveals one soft-edged ellipse around its roof point. That is why dx and dy of the two plates must be 0, and why the windows must really be dark in the lights-off plate rather than the whole image being dimmed; otherwise the building looks charred with its windows still glowing.

**AI opening video (optional)**: upload the night image to an image-to-video model (the original used Gemini's video generation, i.e. Veo). Say at which second which building turns its lights off, and `buildings stay perfectly stable: no morphing, no new objects, no camera shake`. Extract the result to a 24fps frame sequence `video/opening/f_000.jpg…` (first `mkdir -p video/opening`, then `ffmpeg -i opening.mp4 -t 3.2 -vf fps=24 -q:v 2 -start_number 0 video/opening/f_%03d.jpg`; the film only uses about the first 3 seconds before crossfading to the plate, so the light must go off before 2.5 s; without `-start_number 0` numbering starts at 001) and set `ASSETS.opening` to the frame count, or leave it at 0 for no opening video; look through every frame, replace frames with flickering lights by the previous frame, and align `COVER_OFF` with the frame where the light actually goes off.

The example plates are 2K originals downscaled to 1080×1920 and may be used freely with this repository; they are not high-resolution enough for large posters.

## 6 Sound (`aiAudio:true`)

- **Music**: generate three sections with a music model (the original used Gemini's music generation), then join them with `tools/mix_ai_music.py`
  - A midnight: `minimalist modern corporate tension, late-night office, A minor, 92 BPM, deep muted synth bass pulse, subtle mechanical clock ticking, sparse low felt piano, no drums, no vocals`
  - B dawn: `uplifting modern minimalist tech, dawn to bright morning, C major, 108 BPM, warm marimba and soft plucked strings, gentle kick, builds gradually, no vocals`
  - C outro: `warm resolving indie-corporate outro, C major, 108 BPM, Rhodes chords, airy pad, building to a bright major-chord resolution with a chime tail, no vocals`
  - Length each section needs in the film (with the example timeline, not counting the start offset): A about 18 s, B about 28 s, C about 14 s; generate longer than that. The change-over times are read from `LAPSE` and `T.s10` in `film.html`, so there is nothing to copy after a timing change; if a source is too short, the script says by how much
  - The three sections must **crossfade and be loudness-matched** (a 3dB jump feels like "suddenly loud, a different song"); land section C's resolving chord on the new shops appearing
- **Voice-over script**: `mix_ai_music.py --script` prints it from the `VO` table. Style: short spoken sentences, one idea each; break up runs of four-character phrases and parallel lines (things like "no back-office logins, no new spreadsheets" sound like an ad instantly); add "and also" / "then" to lists to break the menu-reading rhythm
- **Voice generation**: use a speech model that accepts a style description (the original used Google AI Studio speech generation, male voice), with this style description:
  > Relaxed, conversational Mandarin Chinese, like a man in his early 30s who runs **a chain of retail stores**, chatting with a peer over tea, not reading a script, not announcing. Natural uneven rhythm: speeds up a little on familiar details, slows down and drops slightly in volume at the end of a thought. Warm, a hint of a knowing smile on the pain points, plain and sincere on the last two lines. No hype, no broadcast tone, no exaggerated emphasis.
- Generate 2–3 takes of the same script, have another model rank them by blind listening, and re-record only the most artificial lines; pickups use the same voice and description and are matched in loudness
- Find cut points with `--segments=`; **don't use timestamps a model "heard"** (off by 0.2–0.4 s, sometimes beyond the end of the file)
- **Putting it together (six steps, run from the project root)**:
  1. `python3 -I tools/mix_ai_music.py --script` prints the voice-over script; generate speech from it
  2. `mkdir -p audio_ai` and put the original music and voice files there
  3. `python3 -I tools/mix_ai_music.py --segments=filename` lists each segment's start and end; enter them in `VO_SRC` at the top of the script: `(file, [(start, end), …], tempo, gain dB)`, the last two optional
  4. Put each line's duration (end minus start, segments added up, divided by tempo) back into the `VO` table in `film.html`; fill in `MUSIC`: `(file, start offset in the source, gain dB)`
  5. `python3 -I tools/mix_ai_music.py` writes `audio/music_ai.wav` and one file per line; missing files, mismatched durations and cut points beyond a file are all listed before it stops
  6. Set `ASSETS.aiAudio` to `true`, then run QA and export
- Without AI audio: the synthesized `dawn` music + SFX is also a complete film

## 7 Rules this film taught us

- **Pin down the business logic before drawing**: who gives data to whom, who sees the dashboard, one dashboard or several. All three were corrected in the real project; picture, captions, voice-over, counter and audit-trail copy must change together
- Don't hard-code an upper limit at the end: use "N stores", not a specific number
- The system metaphor (the lighthouse) only "looks, consolidates, reveals"; a person always confirms before anything goes out; how data is obtained isn't shown
- Ad version: the solution must appear at about 15 seconds and repeated pains are cut; each shot keeps one thing to look at (that's how the roof-color legend got cut)
- Camera pans are clamped (end of `cam()`), so the plate never shows its edges
- After the final cut and **before** deleting working files, move the source and plates into the template
