# Narrative, opening and copy (English translation of `references/storytelling.md`)

## Three proven structures

### Structure B: industry acquisition film (default; example examples/jiance)

For: sales sending it to customers in one industry, telling "your problem → how we solve it".

| Section | Time | Content |
|---|---|---|
| Opening | 0–3s | A message arrives on the lock screen (frame 0 is the cover) → opened |
| Three pains | 3–18.5s | Three manual steps, each busier than the last; the busier, the redder the picture; finally new messages pile in |
| Turn | 18.5–22s | A bright panel pushes up from the bottom over the pains; "let the system do this work" appears character by character, orbit lines unfold from the center of the text |
| Three-step solution | 22–48.5s | 01 / 02 / 03 step labels, shots slide left; each step answers one pain |
| Wrap-up | 48.5–60s | "Plugs into your existing system · every step leaves a trace" → everything gathers to the center → end card (claim + positioning line + invitation to comment / message, no branding) |

### Structure C: timeline acquisition film (example examples/town)

For: "one person managing many similar things" (stores, branches, sites, devices), in-feed ads. No scene cuts: the film moves forward through the light changing on the same miniature town from midnight to daytime; the solution appears at about 15 s.

| Section | Time | Content |
|---|---|---|
| Midnight | 0–7.5s | Big clock 23:47 + how many stores are still unchecked (frame 0 is the cover; the number changes within the first second) → checking store by store by hand, the clock fast-forwards to 02:40 → one store is still missed |
| Consequences | 7.5–15s | Next day, overcast: the consequences of the missed store stack up → head office asks → nagging messages pop up over the stores |
| Turn | 15–18.5s | That night a lighthouse standing for the system rises behind the town, its lantern room lights up, time fast-forwards to dawn |
| Three-step solution | 18.5–44s | See everything at a glance → spot problems and rank them (a person confirms) → results go out together (a person confirms); dawn → sunrise |
| Wrap-up | 44–57.7s | One dashboard + audit trail → a new row of shops grows at the edge of town, "30 → N stores", end card |

Memorable element: time and light. Narrative skeleton, how to edit and the AI asset prompts are in `references/style-town.md`.

### Structure A: public-feed product film

For: public feeds on Douyin / WeChat Channels / Xiaohongshu, presenting new product capabilities to strangers. The table is the rhythm of one delivered film (lines rewritten in generic form):

| Time | Scene | Example copy |
|---|---|---|
| 0–2s | Cold open: show the ending first | 2:14 a.m., nobody in the office / the mouse is moving by itself |
| 2–4.4s | Flashback chaos | Before it came / your 9,999th copy-paste today |
| 4.4–7s | Question | Does this repetitive work really need a person? |
| 7–16s | Job-ad twist | Hiring one employee / position filled / but it's not a person. |
| 16–22s | Reveal | It's a system that does the work itself (no branding) |
| 22–41s | Live demo | Organize scattered files into a knowledge base → use it to get work done, answers cite sources |
| 41–51s | Capabilities and trace | What it can do / starts on schedule, every step logged |
| 51–55s | Callback | 0 times today / leave the repetitive work to the system |
| 55–60s | End card | `ClosingCard`: claim + positioning + invitation |

Memorable element: one blue cursor throughout. Every action on a 120 BPM grid.
Note: public product films may say "AI" if that's the brand's wording at the time; structure B films sent to industry customers don't say "AI", they say "the system".

## Opening

- **Frame 0 = cover = chat preview**: complete information; at a glance you know "who this is and what's happening". Lab-testing film: lock screen + large thin clock + customer notifications ("5 messages" + a stack of messages); town film: big clock 23:47 + "22 stores still unchecked" + the town at night
- **Move within the first 3 seconds**; a static title page is what gets swiped away first
- **Use a scene the audience knows**: lock-screen notifications, chat windows, the office at midnight; understood without captions
- **Same style as the rest of the film** (actual feedback once: "the opening doesn't look like the rest")
- The pain section can start quiet (thin large type, cool colors) and get busier, for stronger contrast

## Callbacks

- Each solution shot answers one pain; record it in the script's "before / after" list: in the lab-testing film, S3 copying the wrong standard version ↔ S7 the system notices the version is missing; S4 copying by hand ↔ S8 filled in one pass; S5 stamping one by one ↔ S9 composed in one go
- A memorable element throughout: the product film has one blue cursor; the lab-testing film has "a grey mouse running ragged in the pain section, no mouse in the solution section"; the town film has time and light (midnight → morning)
- The ending answers the opening (structure A: 9,999 → 0; structure C: 22 left → 30 stores → N stores)

## Demo cases must be "realistic and complex"

Both films got the feedback "the demo is too simple; make it more complex". Add complexity along these dimensions, but **every item needs evidence**:

| Dimension | Example |
|---|---|
| Messy input | Several messages sent in bursts, out of order |
| Noise to filter out | Small talk, chasing progress (no work order created) |
| Vague wording | "preservatives", "heavy metals", "same as last time" → prefilled with common items and flagged for confirmation |
| Missing information | Standard without a version, deadline only "next Wednesday" |
| Several objects | Two samples in one chat / several files |
| Partial differences | Extra items for only one of the objects |
| Long processing chain | Scattered files → sorted → stored → used to get work done (product film) |

Make it visible on screen that "it made a judgement": scan highlights, greyed-out items, small "prefilled" tags, yellow reminders.

## Credible to insiders

- The system **only finds problems and hands them to a person**; it never decides for the customer (e.g. not "the current version has been applied" but "the standard has no version; please confirm with the customer")
- Industry facts must be right: standard numbers, categories, which test belongs where (e.g. caffeine is a common indicator for tea drinks; you can't say it's "not a routine item")
- Keep the human confirmation steps: sales verifies, the tester checks, the reviewer signs off, matching the industry's requirements for data integrity and traceability
- If you suspect an insider would object to a line, raise it yourself and offer an alternative

## Copy and captions

- Main captions ≤11 characters per line (at 80px), on screen for ≥ characters ÷ 4 seconds; the small line is one sentence
- Main captions 72–80px, small text 42px; highlights warm orange / red in the pain section, brand blue in the solution section
- Don't explain the industry to insiders; use the customer's own words
- Wording red lines: no "AI" (industry acquisition films), "fully automatic", "unmanned", "replaces staff", "guaranteed…"; no features that don't exist yet
- Positioning: promoting through an industry, customizable → small end-card line "Different workflow? We build it your way"

## Post copy (about 30 characters)

Attach one line at delivery for posting to WeChat Channels / Moments. Example:
- "Orders, data and reports for testing labs: three steps into your existing LIMS; the same people deliver more reports."
