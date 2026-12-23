# vertical-promo-video · 60-second vertical promo videos, made in code

[中文](README.md) | **English**

A skill for [Claude Code](https://docs.anthropic.com/en/docs/claude-code) that takes you from source material to a shot-by-shot script, then renders every frame from code, synthesizes sound effects and music, runs automated QA, and delivers a 1080×1920 vertical promo / customer-acquisition video of about 60 seconds.

Every frame is computed by code, so changing one word or shifting one beat re-renders exactly. Two examples in completely different visual styles are included; a new project renders out of the box at no external cost.

> The skill itself (what Claude reads at run time) is written in Chinese. Full English translations of every document are in [`en/`](en/). On-screen text in the examples is Chinese.

## Two examples

| | UI cards `jiance` | Miniature town `town` |
|---|---|---|
| Look | Lock screen, chat, forms, reports; information-dense | A 3D miniature town from midnight to morning; time and light tell the story |
| Good for | "Turn messy input into a result": chat → work order, form filling, reports | "One person managing many similar things": stores, branches, sites, devices |
| Example content | Lab-testing industry acquisition film (fictional) | Chain-store inspection acquisition film (fictional) |
| Assets | Pure code | 8 AI-generated background plates (included) + an information layer drawn in code |

![UI-cards example: pain points → turn → solution → end card](docs/preview.png)

![Miniature-town example: midnight → one store missed → lighthouse rises → dawn → manage more stores](docs/preview-town.png)

## What problem it solves

For a one-minute product or acquisition short, the usual options are outsourcing, an editing app, or a video generation model. They are expensive, or one change means starting over, or the picture is hard to control and on-screen text comes out wrong. This template takes a different approach:

- **A frame is a function `seek(t)`**: given time t it computes the state of every element. The same t always yields the same frame, so you can scrub the preview, export frame by frame, and fix things precisely
- **AI only does what it is good at (optional)**: in the town style, realism comes from AI-generated plates, while every word, number and motion is drawn by code, so editing copy never requires regenerating images
- **Sound and picture from one timeline**: sound-effect times are derived from the same timeline, so retiming the cut moves the sound with it; the whole film uses one piece of music arranged in sections
- **Process captured**: lessons from three delivered films are written down as seven ground rules, a checklist and a "feedback → rule" table

## How it works

```
film.html (content + timeline + shot layout)
   │  window.seek(t)
   ▼
tools/render.py ── headless Chrome (DevTools protocol), frame by frame ──► ffmpeg H.264
   │                                                    │
   └── window.CUES / MUSIC ──► ffmpeg-synthesized SFX & music ──► two-pass loudness normalization (-14 LUFS)
                                                        ▼
                       成片.mp4 + 成片_封面.png (duration, loudness and true peak measured; published only if they pass)
```

Before export, `tools/check.py` runs QA: an error scan with sequential and random-order seeking, a "scrub backwards" leftover-state check, a text-out-of-frame check, a check for class names that collide with the component library, validation of the SFX table and music sections, and an overview sheet of every shot with safe-area guides.

## Requirements

- Python 3.9+ (standard library only; `check.py` and the town example's `plates.py` also need [Pillow](https://pypi.org/project/pillow/))
- Google Chrome (set the `WX_CHROME` environment variable if it isn't found)
- ffmpeg / ffprobe (on your PATH)

Check that everything is there (no error means you're ready):

```bash
python3 -I -c "import PIL; print('Pillow', PIL.__version__)" && ffmpeg -version | head -1
```

If PIL is missing, run `python3 -m pip install pillow`. If it is still missing after that, it was probably installed into your user directory, which `-I` ignores: run `check.py` and `plates.py` without `-I`.

Used on Linux and macOS; Windows has compatibility code but has not been tested.

## Install

To use it as a Claude Code skill, clone the repository into your skills folder (use the URL from the "Code" button on this page):

```bash
git clone <this-repo-url> ~/.claude/skills/vertical-promo-video
```

Or download the ZIP, unzip it, rename the folder to `vertical-promo-video` and put it in `~/.claude/skills/`.

Then tell Claude Code something like "make an acquisition video for the X industry", "use the town template to make a film about X", or "turn this deck into a one-minute vertical promo". Claude follows the process in `SKILL.md`: it aligns on requirements first, gives you a shot-by-shot script to approve, and only then builds the picture.

## Manual use

```bash
# New project: --from jiance (default, UI cards) or --from town (miniature town)
# --lang en gives you the English script template and example script (on-screen captions stay Chinese)
# Installed elsewhere: cd into this repository, then python3 -I scripts/new_project.py ~/my-video --from town --lang en
python3 -I ~/.claude/skills/vertical-promo-video/scripts/new_project.py ~/my-video --from town --lang en

cd ~/my-video
python3 -I tools/check.py      # QA + shot overview out/质检/总览.png
python3 -I tools/render.py     # export out/成片.mp4 + out/成片_封面.png (3–10 minutes for 60 s)
```

Open the project's `film.html` in a browser to preview; drag the bar at the bottom to scrub, or add `#12.5` to the URL to jump to 12.5 s.

The town example switches to another industry by editing only the `CONTENT` block at the top of `film.html`. For a different setting (construction sites, warehouses…), regenerate the plates with AI following [`en/references/style-town.md`](en/references/style-town.md) (the example's 8 plates were made that way), then check drift and measure coordinates with `tools/plates.py`.

## Layout

```
SKILL.md                 Skill entry: seven ground rules, choosing an example, process, commands
references/              Process, storytelling, component catalog, town style, visual rules, sound, checklist, feedback → rules
templates/               Fill-in shot-by-shot script template
starter/lib/             engine (timeline, transitions, per-character captions, measuring) · brand (colors, turn, end card) · components (shot components)
starter/tools/           render.py export · check.py QA · gen_music.py music (trap / marimba / lofi / dawn)
starter/audio/ fonts/    Synthesized SFX · fonts (Noto Sans SC, Inter)
scripts/new_project.py   Create a project
examples/jiance/         UI-cards example: film.html + script + cover
examples/town/           Miniature-town example: film.html + 8 plates + plate tools + AI music / voice-over mixing script + script + cover
en/                      English translations of all documents: start with en/SKILL.md, then en/references/ (the skill itself reads the Chinese ones)
```

## A few defaults

- **Frame 0 is the cover**: when the video is sent in a chat app, the first frame is what people see first
- **No branding on screen by default**: in practice, logos, brand names and URLs get content classified as hard ads. If you need branding, replace the placeholder logo and brand info in `starter/lib/brand.js`
- **Show only what really works**: every capability in the script needs evidence; unverified ones are listed separately
- **The system finds problems and hands them to a person to confirm**: on-screen metaphors must match how things actually work too
- **Safe area**: key text stays within y 230–1500 and x ≤ 930 to avoid the UI overlays of short-video apps

## License

- Code and docs: MIT (see `LICENSE`)
- Fonts: SIL Open Font License 1.1 (see `starter/fonts/NOTICE.md`)
- Sound effects and synthesized music: all generated with ffmpeg, released under MIT with the repository
- The 8 plates in `examples/town/img/` were generated with an AI image model and may be used freely with this repository
- All companies, stores, people, order numbers and figures in the examples are fictional
