# [Industry / topic] acquisition video · shot-by-shot script v1 (draft) (English translation of `templates/script-template.md`)

> How to fill in: replace everything in [brackets]; don't touch the picture for items marked "to confirm" until they're agreed. Reference examples: en/examples/jiance/storyboard.md (UI cards), examples/town/逐镜脚本.md (miniature town)

- **Purpose**: [who sends it to whom, where it's watched. E.g. sales sends it in WeChat to testing-lab customers; WeChat Channels ads]
- **Audience**: [owner / technical lead / front-line staff? The 2–3 numbers they care about most]
- **Positioning**: [promoting your product through this industry (no branding on screen); standard product or custom solution? What the end card says]
- **Format**: vertical 1080×1920, about 60 s, 30fps, captions only, with music and SFX (all synthesized in code, no copyright issues)
- **Visual principles**: all product UI is illustrative, product shots carry "UI is illustrative" at the bottom; companies, people and order numbers are fictional; stamps say "Example … seal (illustrative)"
- **No branding**: no logo, corner badge, brand name, URL or QR code on screen; post copy and hashtags don't mention the brand either
- **Wording red lines**: industry acquisition films don't say "AI"; none says "fully automatic", "unmanned", "replaces staff", "guaranteed approval / results"; no features that don't exist yet (e.g. unsupported platforms)

## One sentence

[This film tells only one thing. E.g. the same people, more reports, less rework]

## Structure (B by default; C for managing many similar things, starting from examples/town; A for public-feed brand films; see en/references/storytelling.md)

The table below is structure B's sections; for structure C, rewrite this section and the shot table after en/examples/town/storyboard.md

| Section | Time | Shots | Tone / transition |
|---|---|---|---|
| Pains | 0–18.5s | S1–S5 | Dark, redder as it gets busier; shots "push up" |
| Turn | 18.5–22s | S6 | A bright panel pushes up from the bottom; two lines of large text appear character by character, orbit lines unfold |
| Solution | 22–48.5s | S7–S9 | Light brand background + orbit lines; shots "slide left", with 01/02/03 step labels |
| Wrap-up | 48.5–60s | S10–S11 | Plugs into the existing system → gathers to the center → end card |

## Shots

| # | Time | Main caption (≤11 chars/line) | Small text | Picture | Components |
|---|---|---|---|---|---|
| S1 | 0–3s | [One line from the customer] | — | Frame 0 is the cover: lock screen [date, time, who sent how many messages, the message] → opened at 1s → expands into a chat window | LockScreen + ChatThread |
| S2 | 3–7s | [Staff copy from the chat, **cell by cell**] | […] | [Legacy form, the mouse clicking faster and faster; a stack of to-dos behind] | FormFill |
| S3 | 7–10s | [One wrong entry, **everything after it wrong**] | [What exactly was copied wrong] | [The error travels down the process → void and redo] | ErrorChain |
| S4 | 10–14s | [Second pain] | […] | [E.g. copying instrument results by hand] | ManualCopy |
| S5 | 14–18.5s | [Third pain] | [One done, another order arrives] | [E.g. documents stamped one by one → new messages pile in] | StampPile + NotifPile |
| S6 | 19–22s | Let **the system** do this work | — | The panel pushes up, two lines appear character by character, orbit lines unfold from the center of the text | TurnTitle |
| S7 | 22–33s | 01 […] / […, **straight into …**] | Anything unclear is flagged for you automatically | [Messy input → scan highlights → info chips fly into a structured card → yellow reminders handed to a person] (answers S2/S3) | ChatThread + ChipFlight + generateFx + renderFlags |
| S8 | 33–41s | 02 […] / […, **automatically …**] | One look to check, then confirm | [Recognized in one pass, a person clicks to confirm] (vs. S4) | AutoFill |
| S9 | 41–48.5s | 03 […] / [**… in one click**] | […added automatically] | [Several sources composed into one formal document] (vs. S5) | ReportCompose |
| S10 | 48.5–54.5s | Plugs into **your existing system** | Every step leaves a trace | [Audit cards gather into a group → one line connects the whole group to the customer's existing system] | GroupToSystem |
| S11 | 54.5–60s | [Claim, two lines] | [Positioning line, e.g. Different workflow? **We build it your way**] | Gather to the center → claim → call-to-action button [e.g. Tell us your workflow and we'll see how to plug in]; no URL; hold still ≥3 seconds | ClosingCard |

## Before / after (every solution shot answers a pain)

- Mouse: a grey mouse runs ragged in the pain section; no mouse in the solution section
- [S3 ↔ S7] […]
- [S4 ↔ S8] […]
- [S5 ↔ S9] […]

## Evidence for the demo case (show only what really works)

| Processing shown in the film | Evidence (hands-on test / demo log / product docs / **unverified**) |
|---|---|
| […] | […] |

## To confirm

1. [Unverified capabilities: can the real product do it? If not, change the case or cut it]
2. [End-card claim and call to action]
3. [Whether illustrative copy should be replaced with things sales actually hear]
4. How the music and SFX sound (all synthesized, delivered in the MP4; Claude can't hear, the user must listen)

## Post copy (about 30 characters, for WeChat Channels / Moments)

[…]
