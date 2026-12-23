# Sound: SFX, music, loudness (English translation of `references/audio.md`)

All sound is synthesized with ffmpeg (no copyright issues); files live in the project's `audio/`. **Claude can't hear sound**: every delivery can only report "loudness and peak measured"; whether it sounds good must be checked by the user.

## SFX library

| Name | Sounds like | Typical use |
|---|---|---|
| `ding` | Bright chime | Message arrives, recognition done |
| `pop` | Short rising blip | Element pops in, info chip lands, card enters |
| `key` / `type` | Key press / light typing | Clicking a cell, filling in character by character, signing |
| `whoosh` | Air | Shot change, panel pushes up, card rises |
| `suck` | Reverse whoosh | Gathering, merging |
| `impact` | Low hit | Reveal, end card, error |
| `stamp` | Thud + paper | Stamping, "void and redo" |
| `wood` | Wood knock | New message piling in, error passed to the next step |
| `success` | Two rising notes | Generation done, written successfully |
| `riser` | Rising noise | Scan starts (volume ≤0.2, louder sounds like hiss) |
| `pluck0`–`pluck7` | Plucked string, different pitches | Highlighting keywords one after another (rotate them to form a melody) |
| `rewind` `drone` `tense` `night` `room` `gather` | Rewind / low drone / tension / night / room tone / gather | Cold open and atmosphere (spare) |
| `knock` `bell` `flip` | Muffled wood knock / bell with reverb tail / mechanical page flip | Message alert (instead of the high `ding`) / transition at the turn / sound hook at the opening |

## Writing the SFX table

- `cues()` in `film.html` returns `[[seconds, name, volume], ...]`
- **Derive every time from timeline constants and components** (e.g. `T.s7+S7.done`, `chatB.kwTime(...)`, `fly7.landTimes(...)`) so SFX follow when the pacing changes; never hard-code times
- Volume: main actions 0.4–0.7, dense small actions 0.2–0.35, atmosphere ≤0.2
- Don't stack too many at one moment; use low volume for dense sequences (e.g. 14 info chips landing)

## Music

- **One piece for the whole film, varying by section**: not one track for the pains and another for the solution (actual feedback once: "the music in the first seconds doesn't match the rest")
- `tools/gen_music.py`: A minor, 120 BPM (one beat = 0.5 s), Am-F-C-G, arranged by section:
  `intro` → `build` → `verse` half-time groove → (half a beat of silence) → `drop` full arrangement → `break` breather → `end` outro
- Pass `music: {style, intro:[start,end], build, verse, drop, break, end, total, gain, hit}` to `Film.mount`; render.py generates and caches it (the cache key includes the contents of gen_music.py, so changing the arrangement code regenerates it)
- **Four styles** (`style`, all 120 BPM with the same section structure, so switching styles doesn't touch the timeline):

  | style | Key and instruments | Feel | Good for |
  |---|---|---|---|
  | `trap` (default) | A minor Am-F-C-G; pad, arpeggio, 808, claps and hats | Dark, punchy | UI-card films (lab-testing example) |
  | `marimba` | C major C-G-Am-F; marimba arpeggio, plucked bass, claps, shaker, light kick in the full section | Light, clean | Bright bold-poster style |
  | `lofi` | F major Fmaj7-Em7-Dm7-Cmaj7; electric piano (vibrato + slight detune), vinyl noise, half-time boom-bap drums | Relaxed, warm | Everyday feel, slow pace |
  | `dawn` | First half A minor: low pad + clock ticking + muffled bass, heartbeat and high tremolo in the groove; full section moves to C major: soft mid-low marimba + warm pad + light kick | Midnight tension → morning release | "Pain at midnight → solved at dawn" (town example) |

- **Don't let dense high-register notes run through the whole film**: a marimba note every 0.25 s at 523–1046Hz from start to finish was reviewed as "constant high-pitched blips, plasticky". Use low frequencies and slow rhythms for night and tension; keep short high notes for the climax, sparingly
- **Build in the second half and land the ending on a highlight**: add a bell counter-melody in the second half of the full section and strengthen the pad in the last 30%; write `hit: seconds` in `music` to land the final chord + bell on the film's closing highlight (the town example lands on the new shops appearing); only `dawn` supports `hit`, it must fall within the film, and `check.py` reports mistakes
- **Don't use high-pitched message alerts**: `ding` / `pop` clash with the bass in tense sections and are harsh on phone speakers; use `knock` (330Hz muffled wood, 0.3 s)
- **Measure section loudness around the turn**: if the section after a riser + impact is more than 3 dB quieter, it feels deflated; bring the new section's bass in on the first beat, and bridge the turn with `bell` (reverb tail). Put a crisp transient at 0 s (`flip`, a mechanical page flip) as a sound hook
- When adding a style, match section levels to trap: relative to the full section, intro and breather about -14 dB, build about -3 dB, outro about -7 dB (measure each section with `volumedetect`); fade each note out over the last 10ms, or it clicks
- **AI music + voice-over (optional, town example)**: sections of generated music must crossfade and be loudness-matched (a 3 dB jump feels like "suddenly loud, a different song"); the music ducks under the voice. Method and prompts in section 6 of `style-town.md`; mix with the example's own `tools/mix_ai_music.py`
- Mapping in the lab-testing film: intro = lock screen; build + groove = pain section; half a beat of silence before the reveal (panel pushing up); full section = solution; breather = plugging into the system; outro = end card
- Put key actions on multiples of 0.5 s to sit on the beat
- **Deliver only one MP4 with music and SFX**: no separate voice-over or SFX-only versions (the town style's AI voice-over is mixed into this one MP4). Reason: sales sending files privately is the main channel and only the original file can be sent; SFX are cut to the picture, so platform music wouldn't line up. `--sfx-only` remains for when the user explicitly asks

## Loudness and encoding

- render.py normalizes loudness in two passes: **-14 LUFS, true-peak target -1.5 dBTP, pass mark ≤ -1.0 dBTP**; then limits once more to prevent overshoot from encoding; AAC 256k; moov atom at the front (playback starts fast after upload)
- The audio track is padded to the film length (SFX ending early won't cut the last frames); fully silent tracks skip loudness correction
- AAC encoding makes sharp transients (stamps, impacts) overshoot by 1–2 dB, which pre-encode limiting can't catch: render.py measures true peak after encoding and, if it's over, lowers the whole track by that amount and re-encodes only the audio, up to 3 rounds
- Acceptance happens on a temporary file: only when video duration, audio duration, loudness and true peak all pass are the film and cover replaced; otherwise the old film stays and the new result is saved as `*_未通过.mp4` with exit code 2. Put the measured values in the report
