# Pre-release checklist (English translation of `references/checklist.md`)

Run `python3 -I tools/check.py` first (automatic items), then go through `out/质检/总览.png` item by item (manual items).

## Credible content

- [ ] Every capability shown has evidence (hands-on test / demo log / product docs); **unverified items are listed separately and confirmed with the user**
- [ ] No features that don't exist yet, no unsupported platforms
- [ ] The system doesn't decide for the customer (it only finds problems and hands them to a person); terms, standard numbers and workflows hold up for insiders
- [ ] Wording red lines: no "AI" in industry acquisition films; neither kind says "fully automatic", "unmanned", "replaces staff", "guaranteed…"
- [ ] Companies, people and order numbers are fictional; stamps say "Example … (illustrative)"; product shots carry "UI is illustrative"
- [ ] No real customer screenshots, chats or contact details; no WeChat logo

## Narrative

- [ ] Frame 0 is a cover with complete information (check `out/成片_封面.png` after export)
- [ ] Movement within 3 seconds, in a familiar scene, same style as the rest
- [ ] Every solution shot answers a pain; the case is consistent throughout (if the case changed, the opening, forms and data changed with it)
- [ ] The demo case is complex enough (messy input, noise, vague words, several objects)
- [ ] End card: claim, positioning line and call-to-action button are right, holding ≥3 seconds

## Picture

- [ ] Key text inside the safe area (y 230–1500, x ≤930); "UI is illustrative" at the bottom isn't covered
- [ ] No text out of frame (check.py checks automatically); main captions ≤11 characters per line at 80px
- [ ] No two layers of text ghosting over each other (capture the crossfades and look)
- [ ] Small text readable on a phone (≥24px, dark enough); no headings shrunk into small grey text
- [ ] During camera push-ins and pans, no background color shows at any edge (look at the moments with the largest camera moves)
- [ ] No large empty areas, and no screen crammed full
- [ ] No logo, badge, brand name, URL, QR code or contact details on screen (unless the user explicitly wants branding)
- [ ] On-screen metaphors also respect the wording and compliance red lines: data flow and who does what match how things actually work (e.g. the system must not be drawn pulling data from the other party)
- [ ] Scrubbing backwards / jumping out of order brings nothing back (check.py's leftover-state check passes)

## Sound

- [ ] One piece of music for the whole film; the opening matches the rest in style
- [ ] SFX times derived from the timeline; scanning and noise-type SFX at volume ≤0.2
- [ ] Loudness about -14 LUFS, true peak ≤ -1.0 dBTP (target -1.5; render.py measures and warns if it fails)
- [ ] Video and audio durations both equal the film length (measured by render.py)
- [ ] The user has been reminded: sound needs a human ear

## Delivery

- [ ] Film mp4: one version with music and SFX (1080×1920, 30fps, about 60 s); cover png (same name as the film plus `_封面`)
- [ ] Shot-by-shot script updated to match the film (timing, copy, case evidence, items to confirm)
- [ ] Post copy of about 30 characters
- [ ] File names carry version numbers, old versions kept, source files backed up
