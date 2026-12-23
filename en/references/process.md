# Process in detail (English translation of `references/process.md`)

## 0 Kickoff alignment (ask when unclear; don't guess)

Find the final use, audience and acceptance criteria first. Anything the material doesn't answer and the user has to decide: ask. Defaults come from two delivered films; if the user says nothing, use the default, but say in the reply that you did.

| What to pin down | Why it matters | Default |
|---|---|---|
| Who receives it, where is it watched? Chat / WeChat Channels / Douyin / Xiaohongshu | Decides the first-frame design and how strict the safe area is | Sales sends it to customers in WeChat + WeChat Channels |
| Who is the audience, which numbers do they care about | Decides which pains to show and in whose words | The customer's owner / manager |
| Standard product or custom solution | Decides the end-card positioning (lab testing is custom → "Different workflow? We build it your way") | Ask |
| Available material: decks, product docs, demo links, screenshots, meeting transcripts | Decides what can be shown and where the evidence comes from | — |
| **Is there evidence for the capabilities to be shown** | If nothing is verified, it can only be an internal concept cut (a prop for customer interviews, a direction piece for the team), not a public release | Check research notes and the knowledge base first; ask if not found |
| Industry-specific compliance red lines | Decides which claims can't appear on screen (e.g. data may only come from official exports; never "auto-scraping" or "logging into the other party's account") | Extract from the research material, write into the script |
| Claim and call to action | End card | No branding on screen by default (no need to ask); reuse the last claim or set a new one |
| Length, format, sound | — | ~60 s, vertical, captions only, with music and SFX (no need to ask); the town style can add AI voice-over: ask whether to |
| Deliverables | — | Film mp4 + cover png + shot-by-shot script + ~30-character post copy |

## 1 Study the material

Produce three things and show them to the user:
1. **A one-sentence product definition** (which scenario we borrow, which capability we show)
2. **The customer's pains**, written in the customer's own words, not our jargon
3. **A list of showable capabilities**, each tagged with an evidence level: hands-on test / demo log / product docs / unverified

Notes:
- **Internal training material is not a script.** Material that teaches sales covers how the industry makes money and what to ask first; but customers know their own workflow better than we do, so the film only covers "your problem → how we solve it → the result" (agreed in a meeting on the lab-testing film).
- Real system screenshots and customer chat logs are only for **understanding complexity**; on screen they are always redrawn as illustrative UI (screenshots contain customer company names, contacts, phone numbers).
- Speech-recognition errors in meeting transcripts: judge from context first; ask when unsure.

## 2 Narrative and shot-by-shot script

1. Choose a structure from `storytelling.md` (industry acquisition defaults to structure B; managing many similar things uses structure C with the `town` example; public-feed brand films can use structure A)
2. Copy `en/templates/script-template.md` and fill it in; for each solution shot, state which pain it answers
3. Give the user a **caption order table** (time + main caption) first, so the pacing can be judged at a glance
4. Touch the picture only after the user approves

## 3 Verify capabilities (show only what really works)

- If you can log into the demo, test it: open every module and record how each kind of processing actually behaves (screenshots or notes), paying attention to what it gets **wrong** (e.g. wrong units, wrong categories). Those can't appear on screen
- The user logs into demos themselves; never fill in captchas or passwords. If the browser can't show the page, ask the user for another route (e.g. their own browser)
- **Combine the verified capabilities into one complex, realistic case** (dimensions of complexity in storytelling.md); if you can't, say so honestly
- Add a "case evidence" table to the script: each piece of processing → its evidence; **unverified items in bold, listed separately**, confirmed with the product team before release
- One more pass from an insider's view: does the system decide for the customer anywhere? Are terms, standard numbers and step order right?

## 4 Sample (small before big)

- Build 1–2 shots first (suggested: the opening + the most important solution shot), 10–20 s, to fix the visual style
- Confirm the visual style and the production approach at the same time
- New project: `scripts/new_project.py <folder> --from=<example>`, chosen per "Choose an example first" in SKILL.md; for `town` edit `CONTENT` (see style-town.md); for `jiance` delete the shots you don't need

## 5 Full film

Order of edits in `film.html`:
1. **Content** (chats, fields, data, copy) → 2. **Timeline `T`** (shot start/end, preferably on multiples of 0.5 s) → 3. **Shot layout** (with components, see components.md) → 4. **SFX table `cues()`** → 5. **Music sections `music`**

After every round: `tools/check.py` → look at `out/质检/总览.png` → for doubtful moments capture full-size frames with `--times`. After structural changes (splitting components, swapping implementations) compare pixels with the previous file using `--compare`.
When turning an example into a new industry, go through the "industry replacement checklist" in `components.md` item by item; when deleting a shot, delete it from the HTML, assembly, measure, render, cues and scenes together.

## 6 QA and delivery

1. Go through `checklist.md` (especially: first frame, safe area, ghosting, small text, empty space, insider credibility, unverified items)
2. Run `tools/render.py` (in the background); when done, check the reported loudness and duration, then spot-check a few frames of the film itself
3. Deliver: the film mp4 (only one version with music and SFX; no separate voice-over or SFX-only versions, and replacing the music inside the platform isn't recommended; the town style's AI voice-over is mixed into this one version), the cover png, the shot-by-shot script (updated to match the film), and ~30-character post copy
4. Send the files; in the reply separate "verified" (duration, loudness, frame checks) from "needs your confirmation" (sound, unverified capabilities, illustrative copy)

## 7 Iterate and review

- Each round: restate the problem → find the cause (first principles; don't just patch the surface) → change → verify with screenshots → re-render
- When the user says "keep improving, use your taste": pick the problems yourself and **prioritize in the order the audience meets them**: preview (frame 0) → first 3 seconds → middle → ending; pick 3–4 items per round and say what and why before touching anything
- Find the root cause of the *kind* of problem behind each piece of feedback: e.g. "an insider would object to this line" → check every place in the film where the system decides on someone's behalf, not just that line
- Bump version numbers (`成片_v2.mp4`), keep old versions; back up `film.html` as `film_vN_备份.html` before editing
- After delivery, add new lessons to `references/lessons.md` so the template improves with use
- When the user wants to clean up working files, **first move the final source, plates and prompts into `examples/`**, then delete; music and voice-over source files can't be recovered from the finished film
