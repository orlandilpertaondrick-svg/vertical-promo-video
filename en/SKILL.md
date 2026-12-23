# Vertical promo video template (English translation of `SKILL.md`)

> Translation for reading. The skill Claude loads is the Chinese `SKILL.md` at the repository root; paths below refer to the Chinese files.

**What it does**: an end-to-end template for ~60-second vertical product promos and industry customer-acquisition shorts, with two examples in different styles: UI cards (lab-testing industry) and a 3D miniature town (chain-store inspection). Study the material → shot-by-shot script → verify the capabilities to be shown → generate the picture in code (web animation exported frame by frame), synthesize SFX and music → automated QA → iterate and deliver the film, cover and post copy. Use it when someone wants a product promo, acquisition video, vertical short for WeChat Channels / Douyin / Xiaohongshu, a sample cut or a storyboard, and wants precise, code-controlled output; also for "make another one like last time", "do one for another industry", "make one with the town template".

## Vertical promo template

Make a one-minute vertical promo in code: no filming, no outsourcing. The picture is a web animation (exported by screenshotting `seek(t)` frame by frame); SFX and music are synthesized with ffmpeg, and both examples render at no external cost. For extra realism in the town style, the plates, music and voice-over can optionally be generated with AI. People set direction and sign off; Claude writes the script and code, renders and runs QA.

The process, components and rules come from three delivered films: one public-feed product promo and two industry acquisition films. Each acquisition film left a complete example (content replaced with a fictional case).

## Choose an example first (the first decision for a new film)

| Example | Style | Good for | Start with |
|---|---|---|---|
| `jiance` | UI cards: lock screen, chat, forms, reports; information-dense | "Turn messy input into a result": chat → work order, form filling, reports | `--from=jiance` (default), then read `references/components.md` |
| `town` | 3D miniature town from midnight to morning; time and light tell the story; strong realism | "One person managing many similar things": stores, branches, sites, devices, projects | `--from=town`, then read `references/style-town.md` |

The two use completely different visual grammars; alternate them when making several films in a row. When the user says "base it on the town film", first agree on how deep the reuse goes: content only / new setting / method only (see section 2 of style-town.md).

## Seven ground rules (each one cost a rework; reasons in references/lessons.md)

1. **Frame 0 is the cover.** When the video is sent in a chat app, the preview people see first is made from the first frame; it can't be blank or a bare title page.
2. **Move within the first 3 seconds, in a scene the audience knows** (a notification on the lock screen, the office at midnight), in the same style as the rest; never a slide-deck title page.
3. **Show only what really works.** Every capability carries evidence (hands-on test / demo log / product docs); unverified items are listed separately and confirmed with the user before release; never mention things not yet supported (e.g. an unsupported platform).
4. **Credible to insiders.** The system only "finds problems and hands them to a person to confirm"; it never decides for the customer. Terms and workflows must hold up in front of people from the industry.
5. **Demo cases must be realistic and complex**: messy input (several messages, small talk, changes of mind, vague words), several objects, checkable results. Both films were asked to "make the demo more complex".
6. **Callbacks**: every solution shot answers a pain point; one memorable element runs through the whole film.
7. **Sound and picture as one**: one piece of music for the whole film, varying by section; SFX times derived from the timeline; loudness -14 LUFS; nothing harsh.

**No branding on screen by default** (from experience: logos, brand names and URLs get content classified as hard ads and reduce reach): no logo, corner badge, brand name, URL or QR code; the turn uses `TurnTitle` ("let the system do this work"), the end card uses `ClosingCard` (claim + positioning + an invitation to comment / message); post copy and hashtags don't mention the brand either, and conversion comes from the account name. If branding is required, first replace the placeholder logo and brand info in `starter/lib/brand.js`, then use the corner badge and branded end card from `references/brand.md`.

Wording red lines: acquisition films sent to industry customers don't say "AI", they say "the system"; none says "fully automatic", "unmanned", "replaces staff" or "guaranteed…".

## Process

| Stage | What | Output | User signs off |
|---|---|---|---|
| 0 Align | Purpose / channel / audience / positioning / material / deliverables; check first whether the capabilities to be shown have evidence; ask when unclear; if the user only wants one stage (e.g. only a storyboard), deliver only that | Requirements list | ✅ |
| 1 Study the material | One-sentence product definition; pain points in the customer's words; capability list with evidence | Analysis + open questions | |
| 2 Script | Pick a narrative structure, fill in `templates/script-template.md` | Shot-by-shot script + caption order table | ✅ |
| 3 Verify | Test on the demo, build a realistic, complex case | Case + evidence table | ✅ (unverified items) |
| 4 Sample | Build 1–2 shots first to fix the visual style | Sample mp4 | ✅ |
| 5 Full film | Create the project, edit content and timeline, assemble shots from components, write the SFX table and music sections | First cut | |
| 6 QA & delivery | `check.py` + review the overview + export + spot-check frames | Film (one MP4 with music and SFX; the town style may include AI voice-over), cover, script, post copy | ✅ |
| 7 Iterate & review | Each round, say what will change before changing it; bump versions, keep old ones; write new lessons back to lessons.md | vN | ✅ |

Details for each stage, the questions to ask at kickoff and the defaults: `references/process.md`.

## Commands

```bash
# New project (then work inside the project folder); --from picks the example: jiance (default) or town (miniature town, plates included, renders right away)
python3 -I ~/.claude/skills/vertical-promo-video/scripts/new_project.py "<project-folder>" --from town --lang en

# Inside the project folder:
python3 -I tools/check.py                    # QA: error scan (in order + random order), leftover state, SFX table, music sections, overview out/质检/总览.png
python3 -I tools/check.py --times=0,24.6     # also capture specific moments
python3 -I tools/check.py --compare=old.html # after structural changes, compare pixels with the old version moment by moment
python3 -I tools/render.py                   # export out/成片.mp4 + out/成片_封面.png (3–10 minutes for 60 s; run in the background)
python3 -I tools/render.py --out=out/成片_v2.mp4    # the cover becomes 成片_v2_封面.png; replace only after it passes, otherwise it's saved as *_未通过.mp4
python3 -I tools/render.py --audio           # remix only, when only the SFX changed; if you exported with --out, pass the same --out
```

Preview: open the project's `film.html` in a browser (the examples inside the skill folder lack `lib/` and can't be opened directly; create a project with new_project.py first). Drag the bar at the bottom to scrub; add `#12.5` to the URL to jump to 12.5 s.
Requirements: Python 3.9+ (standard library only; check.py also needs Pillow), Google Chrome, ffmpeg / ffprobe. If Chrome isn't found, set `WX_CHROME`; where writing is restricted, point `TMPDIR` to a **short** temporary path (Chrome exits immediately if the path is too long).

## Project layout

```
<project>/film.html     content + timeline + shot layout (most edits happen here)
<project>/逐镜脚本.md    shot-by-shot script, kept in sync with the film
<project>/lib/          engine (timeline, transitions, per-character captions, measuring) · brand (colors, backgrounds, orbit lines, turn, end card; logo pieces unused by default) · components (shot components)
<project>/tools/        render.py · check.py · gen_music.py
<project>/audio/ fonts/ synthesized SFX, fonts (Noto Sans SC, Inter, both SIL OFL 1.1)
<project>/out/          film, cover, QA images
```

`film.html` only needs to call `Film.mount({duration, scenes, measure, render, cues, music})`; the contract is documented at the top of `lib/engine.js`.

## Reference documents (read as needed)

| File | When to read |
|---|---|
| `references/process.md` | Before starting; at every new stage |
| `references/storytelling.md` | Writing the script, designing the opening and demo case, settling captions |
| `references/components.md` | Writing film.html from the `jiance` example: what each component does, parameters, pitfalls |
| `references/style-town.md` | Using the `town` example: narrative skeleton, what to edit, re-measuring coordinates for new plates, AI prompts for plates / music / voice-over |
| `references/brand.md` | Colors, safe area, "illustrative" labels, end card; logo and badge only when branding is required |
| `references/audio.md` | Writing the SFX table, setting music sections, handling loudness |
| `references/checklist.md` | Before export and before delivery |
| `references/lessons.md` | To learn why a rule exists; append new lessons after delivery |
| `examples/jiance/` | UI-cards example: `film.html` + `逐镜脚本.md` + `封面.png`. All demo data fictional; UI is illustrative |
| `examples/town/` | Miniature-town example: `film.html` + 8 plates in `img/` + `tools/plates.py` (new plates: check drift, lock pixels, coordinate grid) + `tools/mix_ai_music.py` + `逐镜脚本.md` + `封面.jpg`. Stores and figures fictional; capabilities are a concept demo |

## Reporting

Use the user's language (Chinese by default), conclusion first; mark progress as done / draft / verified / to confirm. Claude can't hear sound, so every delivery must say "loudness measured; whether it sounds good needs your ears". Send the film and cover to the user; bump file versions (`_v2`, `_v3`), keep old ones, and back up `film.html` before editing it.
