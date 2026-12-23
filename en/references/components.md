# Component catalog (English translation of `references/components.md`)

All components are in `lib/components.js` (their look in `components.css`); the turn, end card and backgrounds are in `lib/brand.js`; general utilities are in `lib/engine.js`.
**No branding by default**: the turn uses `TurnTitle`, the end card `ClosingCard`; the logo-bearing `LogoHandoff` / `EndCard` and the corner badge are used only when the user explicitly asks.
Usage examples for everything can be found in `examples/jiance/film.html`. Conventions:

- A factory `Component(container, options)` builds DOM from data; **positions** go in film.html's own `<style>` or are passed as options
- Put `measure()` into `Film.mount`'s `measure` (measures coordinates after layout)
- In `render(t)`, t is "this shot's local time" unless stated as film time

## Catalog

| Component | Effect | Used in (lab-testing film) | How other industries could use it |
|---|---|---|---|
| `LockScreen` | Lock screen + large thin clock + notifications (with count and message stack) → opened | S1 opening | Any "a customer messaged us" opening |
| `ChatThread` | Chat window with several messages; can scan, highlight keywords, grey out small talk, show a status pill | S1 (dark) / S7 (light) | Customer requests, measurement appointments, order enquiries |
| `FormFill` | Grey legacy-system form + a stack of to-dos behind + a grey mouse clicking faster and faster; can mark one wrong cell | S2 | Any manual data entry |
| `ErrorChain` | An error starts at the wrong cell, travels along the process nodes, ends with a "void and redo" stamp | S3 | Wrong quote → order → production → rework |
| `tableRows` / `ManualCopy` | Paper data table; the mouse copies row by row, faster and faster | S4 | Reconciliation, copying orders, entering measurements |
| `AutoFill` | Scan the data table → results fly into the record at once → a person clicks "checked" to confirm | S8 | Auto-filling any structured data |
| `StampPile` | Documents signed, stamped and filed one by one, faster and faster | S5 | Contracts, quotes, acceptance forms |
| `NotifPile` | New messages pile in one after another (climax of the pains) | S5 | Chasing orders, extra orders |
| `ChipFlight` | Info chips fly from the source into card slots; slots can carry a small "prefilled" tag or be marked yellow | S7 | Chat → work order / measurement sheet / order |
| `generateFx` | Card generated: badge pops + border turns blue + a light sweep | S7 | Any "generation done" |
| `renderFlags` | Yellow reminders appear one by one, icons breathing | S7 | Any "hand to a person to confirm" |
| `MergeTable` | Several exported tables fly one by one into rows of a summary table; same metrics with different header names are aligned (purple hint); the problem row is marked yellow + reminder; when all have landed the table moves up to center | Report-summary sample (source not included) | Multi-store / multi-platform report consolidation, reconciliation |
| `RiskRank` | Compare the summary with yesterday / last 7 days → mark anomalies → re-sort rows by severity → a person confirms | Report-summary sample (source not included) | Inspections, risk alerts, prioritizing work orders |
| `ReportCompose` | Several sources compose one formal document → signature → official seal → cross-page seal over several pages → badge | S9 | Quotes, contracts, proposals |
| `GroupToSystem` | Audit cards gather into a group → linked by a timeline → one line connects the whole group to the existing system | S10 | Plugging into ERP / CRM / existing systems |
| `TurnTitle` | Two lines of large text appear character by character → move up and fade; `center` positions the orbit lines and glow | S6 | The turn in every film (default) |
| `ClosingCard` | Two-line claim character by character + positioning line + call-to-action button with shine; `center` positions the gathering and orbit lines | S11 | The end card in every film (default) |
| `LogoHandoff` (branded) | The logo spins in with the panel + two lines of large text → flies to the top right as the badge | — | Only when the user wants branding |
| `EndCard` (branded) | Logo + brand name with shine + claim + website button with shine + positioning line | — | Only when the user wants branding |
| `Sheet` | The light world pushes up from the bottom as a panel, the dark world shrinks and darkens | 18.5–19s | The pains → solution turn |
| `Orbit` / `Bloom` / `backdropGlow` | Orbit lines, the reveal glow, drifting background light | Light sections | General |

## Calls (summary)

```js
LockScreen(el, {date, time, sender, count, text, open:1.0, travel:-210}) → render(a) returns {unlock, chatIn}
ChatThread(el, {avatar, name, msgs, theme:'on-dark'|'on-light', keywords:[[messageIndex, text]], ignore, ignoreLabel, status})
  .measure(root) .renderScan(b, start, duration) .renderStatus(b, {showAt, doneAt, readingText, doneText})
  .kwPos(i, scale, lift) keyword position inside the shrunken chat   .kwTime(i, start, duration) when the scan line passes (for SFX)
FormFill(el, {title, fields:[[label, value]], start:i=>startTime, counter, bad:{index, tag}}) .measure() .render(a, todoFade) .setBad(a, errorTime, tagTime) .fieldBox(i)
ErrorChain(scene, {nodes, top, hits, start, chainIn, voidText, voidAt}) .setFrom(x, y) .render(a)
ManualCopy({scene, paperRows, recRows, values, schedule:[{s,d}], counter:{el,label}}) .measure() .render(filmT, localU)
AutoFill({cam, paper, rec, paperRows, recRows, values, scan, badge, act:{el,tx,rip,text,okText}, shine, t:{SC0,SCD,rec,chip0,chipGap,chipDur,btn,press}}) .measure() .render(x) .cueTimes()
StampPile(container, {pile:[[rotation,x,y]], pages:[{e,k}], page:{title,no,signers}, sealText}) .render(filmT)
NotifPile(container, [[avatarChar, name, content, badge]], {top, gap}) .render(t, start)
ChipFlight(parent, card, [{slot, value, tag}]) .measure() .render(b, i=>start, t0, gap, dur, arc) .landTimes(t0, gap, dur) .slots
generateFx(card, badge, shine, b, time)    renderFlags([reminderElements], b, start, interval)
MergeTable(cam, {files:[{tag,cls,src,name,colsHTML,row,warn}], columns, widths, right, title, sub, badgeText, moreFiles, moreRows, note, map:{text,col,at}, top:{files,table}, settle, card:{w,h}, t:{in,inGap,table,fly,flyGap,flyDur}}) (the aligned column's header gets class "hit", which a restyle can light up as a whole cell) .measure() .render(b) .landTimes() .doneAt
RiskRank(cam, {rows:[{name,tag,cls,value,delta,down,issue,level:'high'|'mid'}], order, columns, grid, rowH, title, sub, badgeText, top, confirm:{text,done}, t:{in,delta,deltaGap,issue,issueGap,sort,sortDur,confirm,press}}) .render(b) .cueTimes() (rows are a div grid, each moves independently while sorting)
StampPile / ReportCompose take `seal:false` for no stamp (daily reports, lists); ReportCompose with `signers:[]` has no signatures
ReportCompose(cam, {sources:[{icon,title,id}], bodyHTML (blocks that appear line by line get class="rb"), signers, sealText, badgeText, merge, t:{src,merge,page,rows,sig,seal,fan,qf,done}}) .render(y) .blocks
GroupToSystem(cam, {items:[{icon,title,lineHTML,tag}], system:{titleHTML,sub,iconSVG}, top}) .measure() .render(z, gatherProgress) .gatherItems()
TurnTitle(scene, {line1, line2, top}) .render(w) .center      ClosingCard(scene, {line1, line2, subHTML, ctaHTML, top}) .render(c) .center
(branded) LogoHandoff(scene, {line1, line2}) .render(w, badgeLogoCenter)      EndCard(scene, {slogan, ctaHTML, subHTML}) .render(c)
Sheet(darkWorld, lightWorld, start, end) .render(t) returns {darkOn, lightOn}
sealSVG(sealName, note) illustrative stamp (the name must say "Example…", note defaults to "(illustrative)")
```

General pieces in the engine: `kinetic` (captions rising character by character), `fadeUp`, `vSwap` (push up) / `hSwap` (slide left) / `zoomIn` (wrap-up), `camPush` (slow push-in), `flyChip`, `ring` (expanding light ring), `gatherTo` (gather to a point), `pos` / `box` (layout coordinates).

## Restyling: components own structure and motion, the page overrides the look

- Components get their look from `components.css`. To restyle (e.g. a "bold poster" style), override the same classes in film.html's own `<style>`; the component code doesn't change. `generateFx` writes an inline `border-color`; add `!important` to pin a border color
- **Don't give page elements the same class names as the component library**, or the component styles apply to them (one sample named its scene container `.page` and the stamped-document page style squashed it into a small white box). Common taken names: `.page .paper .title .small .kicker .scene .cam .glass .badge .flag .chip .tb .row .rows .cell .slot .src .rep .big .disclaimer .shine .world .stage`; check with `grep -o '^\.[a-z-]*' lib/*.css` before naming. **check.py checks this automatically**: a class defined by a top-level rule on the page, used in the page's own markup and also defined at the top level of the library is reported. When you deliberately hand-write a component's structure and reskin it, scope with `#id .class`, or declare it with a comment in the page `<style>`: `/* 沿用组件类: paper tb */` ("reusing component classes")
- `ClosingCard` / `TurnTitle` line spacing is designed for 92px type (120px line height); larger type makes the two lines overlap. Don't add padding to the per-character `.hl` highlight blocks (it spreads the letter spacing); join the blocks with left/right box-shadow instead
- `.scene` only handles visibility, **not positioning**. When a scene sits directly under the canvas (not inside `.world`), write `position:absolute;inset:0` yourself

## Limits (exceeding them throws immediately, so you don't find out after export that something is out of frame)

| Component | Limit | Notes |
|---|---|---|
| `ErrorChain` nodes | 2–6 | Node width shrinks with the count; 200px for 4 |
| `ReportCompose` sources | 1–3 | Source card width is laid out by count: 430px for 2, 261px for 3; long titles and numbers are truncated with an ellipsis, so keep numbers short with 3 |
| `GroupToSystem` audit cards | 2–4 | The system box sits right below the group; bottom edge about 1508 with 4. A custom `top` that pushes the system box below 1510 throws |
| `RiskRank` rows | 3–8 | 62px per row; about 590px tall with 6 rows |
| `MergeTable` exported tables | 2–6 | 3-column grid, 288×124 each; 56px per table row, about 600px tall with 6 rows |
| `ChatThread` keywords | Must be found verbatim in the given message | Throws if editing the chat copy breaks a match |
| `ChipFlight` slots | The card must contain the matching `data-slot` | Slots not yet landed keep their content with transparent text, so sizes don't jump |

## Industry replacement checklist (go through it when turning the lab-testing example into a new film)

1. **Content constants**: `CHAT`, `KW7`, `CH7`, `FIELDS`/`BAD_FIELD`, `NOTIFS`, `RESULTS`, `TRACE`
2. **Copy hard-coded in the HTML**: each shot's `.small` text, S4/S8 table headers ("液相色谱检测报告" = liquid chromatography report, "结果（g/kg）" = result), the S7 work-order card structure (the three `wo-top` cells, the `smp` block slots), the S8 button text ("写入 LIMS" = write to LIMS)
3. **Copy in component options**: `LockScreen` date, time and sender, `FormFill.title`, `ErrorChain.nodes`, `StampPile.page`, `ReportCompose.bodyHTML/sources`, `GroupToSystem.system`, the two `TurnTitle` lines, the `ClosingCard` claim, positioning line and button
4. **Captions in render functions**: the main captions in `kinetic(...)` inside each `renderSx`, and "已识别 2 个样品" (2 samples recognized) in `renderStatus`
5. **Timeline and beats**: `T`, `S3_HITS`, `S4_ROWS` (follows the number of `RESULTS` rows; the layout is sized for at most 8, more rows run into the card and label below), `S5_PAGES`, `S7`/`S8`/`S9`; if shot durations change, update the `music` sections too
6. **When deleting a shot**: delete it from the HTML, the assembly section, `measure()`, `render()`, `cues()` and `Film.mount`'s `scenes` together, then run check.py
7. **Stamps**: change the name in `sealSVG` to the new industry's "Example … seal"
8. After editing, run `check.py` and look at every overview frame; changing only the data constants doesn't mean you're done

## Known pitfalls (already handled in the components; don't repeat them in new ones)

| Pitfall | Symptom | Fix |
|---|---|---|
| Enlarging a bordered element with `scale` | A button ripple scaled 80× turns its border into a solid disc covering content | Animate `width/height`, keep the border thin, container `overflow:hidden` |
| Parent `visibility:hidden` | Children that set `visible` themselves show through; elements from later shots flash back when scrubbing backwards | Hide whole worlds with `display:none` (`showWorld`); when a shot is hidden, `show()` also sets opacity to 0; components toggle visibility only via opacity. check.py compares "played in order" with "jumped here" screenshots |
| Positions from `getBoundingClientRect` | Push-ins, slides and scaling skew coordinates; flying chips miss their cells | Use `pos/box` (summed offsetTop, unaffected by transforms) |
| Measuring SVG elements | SVG has no `offsetLeft`, giving NaN | Measure the outer HTML element and add the offset (`watermarkLogoCenter`) |
| Crossfading two layers of text | Midway, two half-transparent layers overlap and look dirty | Stagger them: one leaves, then the other enters |
| CSS selector too broad | `#lims span` also shrank the Latin text in the title to small grey type | Target precisely with child selectors (`.sysbox > div > span`) |
| Elements are `display:none` while measuring | All offsets are 0 | At the start of `measure()`, make both worlds visible again |
| Card too tall | Covers "UI is illustrative", leaves the safe area | Shrink the elements above, tighten padding, keep the bottom edge within 1500 |
| Both start and end points moving | Chips fly to the wrong place | Compute the start from the shrunken chat (`kwPos`) and launch after the animation settles; destination slots always keep their content so sizes don't change |
| Scan line and highlights out of sync | Keywords light up before the scan line arrives | Compute hit times from the scan line's real path (starts 70px above, bright edge at 96%) |
| SFX but no music | The audio track is shorter than the picture and the last frames get cut when muxing | render.py pads the audio to the film length and measures the duration of the output |
