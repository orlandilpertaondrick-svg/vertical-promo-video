# Lab-testing acquisition video · shot-by-shot script (example, matches examples/jiance/film.html) (English translation of `examples/jiance/逐镜脚本.md`)

> On-screen text in the film is Chinese; quoted captions below are translations.

- **Purpose**: an acquisition video that sales sends in WeChat to testing-lab customers
- **Positioning**: promoting a workflow automation system through the lab-testing industry. Lab testing is currently a custom solution for each company, not a standard product, so the film says "the system can smooth out workflows like yours; if yours is different, we build it your way"
- **No branding** (branding hurts platform reach): no logo, corner badge, brand name or website on screen; post copy and hashtags don't mention the brand either
- **Format**: vertical 1080×1920, 60 s, 30fps, captions only, with SFX and music (all synthesized with ffmpeg, no copyright issues)
- **Visual principles**: all product UI is illustrative, product shots carry "UI is illustrative" at the bottom; stamps say "Example testing lab seal (illustrative)"; all companies and people are fictional
- **Wording red lines**: no "AI", "fully automatic", "unmanned lab", "replaces testers", "guaranteed to pass assessment"

## Structure

| Section | Time | Shots | Tone / transition |
|---|---|---|---|
| Pains | 0–18.5s | S1–S5 | Dark, a red atmosphere heating up with the chaos; shots "push up", like a busy day being scrolled on and on |
| Turn | 18.5–22s | S6 | A bright panel pushes up from the bottom over the pains |
| Solution | 22–48.5s | S7–S9 | Light brand background + orbit lines; shots "slide left", with 01/02/03 step labels |
| Wrap-up | 48.5–60s | S10–S11 | Everything gathers to the center, the claim appears, orbit lines unfold from the center |

## Shots

| # | Time | Main caption | Small text | Picture |
|---|---|---|---|---|
| S1 | 0–3s | One line from the customer (appears from 1.5s) | — | **Frame 0 is the cover** (a video preview in WeChat uses the first frame): lock screen with the date "Friday, Dec 4", a large thin clock "09:12", and a notification from Manager Zhang ("5 messages", a stack of messages behind it): "Two new products this time: lime sparkling juice and white peach oolong tea drink, 2 batches each, 2 bottles per batch"; a "ding", at 1s the notification is opened, the lock screen blurs out, and the notification expands into a chat window with 5 messages. The notification uses a generic message icon, not the WeChat mark |
| S2 | 3–7s | Staff copy from the chat, **cell by cell** | Two samples means two forms | The order registration form slides in (sample quantity 4 = 2 batches × 2 bottles), with the second sample's blank form stacked behind; a grey mouse runs among 14 cells, faster and faster |
| S3 | 7–10s | One wrong entry, **everything after it wrong** | The standard was copied as an old version | The "standard" cell turns red (filled in as the old GB 7101-2015); a red line travels "order → testing → raw record → report", ending with a "void and redo" stamp |
| S4 | 10–14s | Instrument results, **copied again** | Number by number, typed in by hand | The instrument's PDF export on top (4 samples × 2 items = 8 rows), the raw record below; the mouse copies the numbers across row by row |
| S5 | 14–18.5s | Reports one by one: **template, then stamp** | One done, another order arrives | Reports signed, stamped and filed one by one, faster and faster; finally three new messages pile in (more samples, chasing reports) |
| S6 | 19–22s | Let **the system** do this work | — | The bright panel pushes up, two lines appear character by character, orbit lines unfold from the center of the text |
| S7 | 22–33s | 01 Orders in / Chat history **straight into a work order** | Anything unclear is flagged for you automatically | The customer's 5 messages: ① "Morning Wang, got the report for last time's orange juice, thanks" ② "Two new products this time: lime sparkling juice and white peach oolong tea drink, 2 batches each, 2 bottles per batch" ③ "Test both for total plate count and coliforms, plus preservatives, standard per GB 7101" ④ "Oh right, add caffeine for the oolong" ⑤ "Need it before next Wednesday, urgent". The scan line reads through: small talk greyed out and tagged "small talk · no work order", 11 key items highlighted, status "✓ 2 samples recognized" → the chat shrinks and moves up, a work-order card rises, 14 info chips fly in: urgent, client (from customer records), standard "GB 7101 · version TBD" (marked yellow; the system doesn't choose the version for the customer), due 12-09; sample 1 lime sparkling juice ×4, sample 2 white peach oolong tea drink ×4, each with total plate count / coliforms / benzoic acid · sorbic acid (tagged "prefilled"), sample 2 also with caffeine → two reminders: "The standard has no version; please confirm with the customer" (answers S3) and "'Preservatives' prefilled with common items for drinks; please confirm with the customer". Principle: the system only points out gaps and hands them to a person; it never decides for the customer |
| S8 | 33–41s | 02 Data in / Instrument data **filled in automatically** | One look to check, then confirm | The same instrument PDF is scanned and recognized, 8 results fly into the raw record at once; "Checked, write to LIMS" is pressed → "✓ Written to LIMS · checked by tester" (vs. S4) |
| S9 | 41–48.5s | 03 Reports out / **Report in one click** | Signatures, official seal and cross-page seal added automatically | Work order + raw record composed into one report; three signatures land together, the official seal, then 3 pages fan out for the cross-page seal; "✓ PDF generated · 3 pages" (vs. S5) |
| S10 | 48.5–54.5s | Plugs into **your existing system** | Every step leaves a trace, fully traceable | Three audit records for work order / raw record / report (time, action, who confirmed); the three cards gather in one group frame, a timeline on the left links "order → record → report", the frame lights up; one line with an arrow runs from the bottom of the frame into "your existing LIMS · data written back · no system change", data points flowing along it (the whole group is written back, not just the report) |
| S11 | 54.5–60s | The same people, / **more reports**, less rework (two lines) | Different workflow? **We build it your way** | Everything gathers to the center, the claim appears character by character, orbit lines unfold; the call-to-action button "Tell us your workflow and we'll see how to plug in" with two shine sweeps; no URL or QR code; holds still ≥3 seconds |

## Before / after by design

- **Mouse**: a grey mouse runs ragged in the pain section; no mouse in the solution section, implying "nobody has to click this step", without the word "automation" anywhere in the film
- **S3 ↔ S7**: copying by hand turned the standard into an old version → the system notices the year is missing and asks for confirmation
- **S4 ↔ S8**: copying row by row → recognized in one pass, a person only checks
- **S5 ↔ S9**: signing and stamping one by one → composed in one go, all three seals in place together
- **"A person confirms" is always kept**: the work order asks a person to verify, the raw record is checked by the tester, the report is signed off by the reviewer, matching testing labs' requirements for data integrity and traceability

## Evidence for the S7 case

| Processing | Evidence |
|---|---|
| Sample count = batches × units per batch | Demo parsing log ("2 batches, 2 samples per batch" counted as 4) |
| "Preservatives" prefilled with the category's common items | Demo parsing log. The film also tags it "prefilled" and asks for confirmation |
| Notices the standard has no version | Demo parsing log (recognized "year not specified"). The film only asks for confirmation instead of filling in a version |
| Small talk / chasing doesn't create a work order | Demo parsing log ("progress chase, not a new order, not used") |
| **Splitting one chat into two samples** | **Not verified in the demo; needs product confirmation** |
| **Adding an item for only one of the samples** | **Not verified in the demo; needs product confirmation** |

## To confirm

0. **The two unverified capabilities in S7** (see the table above): if the real product can't do them, change to a single sample or drop the caffeine line
1. Whether the end-card call to action "Tell us your workflow and we'll see how to plug in" works (it reads naturally as a comment, a direct message or a WeChat reply; no URL)
2. The new messages in S5 ("2 more samples sent", "this batch also needs a report next week", "is last week's report ready?") are illustrative and can be replaced with what sales actually hears
3. "Data written back · no system change" in S10 follows the demo's approach (direct connection to the LIMS database); confirm the wording is safe for custom projects
4. Music and SFX are synthesized and delivered in the MP4; how they sound needs the user's confirmation
5. The cover is the frame-0 lock screen (`封面.png`) and can be used directly when posting to WeChat Channels
