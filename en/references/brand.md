# Brand and visual rules (English translation of `references/brand.md`; replace the placeholders with your own)

> **No branding on screen by default**: in practice, logos, brand names and URLs get content classified as hard ads and reduce reach.
> So by default there's no logo, corner badge, brand name, URL or QR code on screen; the turn uses `TurnTitle`, the end card uses `ClosingCard`.
> The "logo", "badge" and branded end card below are only for when branding is explicitly required; colors, the two worlds, the safe area, illustrative labels and density always apply.

## Logo (placeholder, replace when branding is required)

- `logoSVG(size, spin)` in `starter/lib/brand.js` draws a **placeholder** (black disc + white ring + white dot); `BRAND` holds a placeholder brand name and URL
- To use your own: measure the geometry from the official vector file and rewrite `logoSVG`. **Don't redraw it by eye**: getting a brand mark wrong is a hard error (a real project was sent back because "the dot is in the wrong place")
- After replacing, confirm with `check.py --compare` that positions haven't moved
- How it appears (branded version): corner badge top right; at the turn it spins in and flies to the badge (`LogoHandoff`); on the end card it spins in with a glow (`EndCard`)

## Corner badge (branded version)

- Top right `top:120px; right:40px`, 44px logo + 30px bold brand name in a translucent white pill; use `.wm.dark` in dark sections
- Small, present from start to finish; the end card has a large logo, so the badge fades out before it

## Colors and fonts

| Use | Value |
|---|---|
| Primary (solution highlights, buttons, badges) | `--blue #3B66E7` → `--blue-2 #5B6CF0`, accent `--violet #8B5CF6` |
| Text | `--ink #15151B`, `--ink-2 #3A3A44`, `--muted #8A8A93` |
| Pain section | background `#0D0E13`, highlight `--warn #F2A65A`, error `--red #E5484D / --red-2 #FF7A7E` |
| Reminder (handed to a person) | `--amber #E0A23A`, background `--amber-soft #FFF4D6` |
| Illustrative stamp | `#D33A2C` |
| Fonts | Chinese `WX Noto Sans SC` (Noto Sans SC variable weight), Latin and digits `WX Inter`; loaded locally, rendering needs no network |

Colors live in `:root` of `starter/lib/brand.css`; swap in your product's primary color. The town example (`town`) doesn't use the two worlds; its colors are in `:root` of its own `film.html` (navy, red, amber, green, gold) and follow the light of the plates.

## Two worlds

- **Dark world (pains)**: dark background + dot grid + a red atmosphere that heats up with the chaos (`.dark-heat` opacity 0.2 → 1) + vignette; shots push up
- **Light world (solution)**: light grey gradient + drifting blue-violet glow + dot grid + vignette + orbit lines (two ellipses enlarged into full-screen hairlines, nodes moving slowly); shots slide left
- Turn: the light world pushes up from the bottom as a panel (`Sheet`), two lines of large text appear character by character (`TurnTitle`), orbit lines unfold from the center of the text

## End card

- Default (`ClosingCard`): a two-line claim as the hero + a positioning line + a call-to-action button; holds still ≥3 seconds. Write the call to action so it works as a comment, a direct message or a chat reply (example: "Tell us your workflow and we'll see how to plug in"); **no URLs, QR codes or contact details** (platforms throttle them)
- Branded (`EndCard`, only when branding is required): logo (spin in + glow) → brand name (shine sweep) → claim → website button (two shine sweeps) → positioning line
- Only list platforms that are actually supported
- Write the positioning line for this film's positioning: custom solution → "Different workflow? **We build it your way**"

## Safe area (regions covered on WeChat Channels / Douyin)

- Key text between **y 230–1500**: the platform navigation covers about 230px at the top, title and caption about 420px at the bottom
- **About 150px on the right (x>930)** holds like, comment and share buttons; keep key text and click targets away
- The overview sheet from `check.py` draws these three red lines
- Chat-only distribution isn't covered, but laying out for the strictest case means the same film can go straight into ads

## Illustrative labels (required)

- Product shots carry "UI is illustrative" at the bottom (light section y=1560); demo sections can say "demo data"
- Companies, people and order numbers are all fictional ("Example Beverages Ltd.", "Manager Zhang")
- Stamps say "Example … seal" with "(illustrative)"; `sealSVG()` does this by default
- No real customer screenshots, chats or contact details; no third-party logos such as WeChat (use a generic message icon for notifications)

## Density

- "Too much empty space" is common feedback: fill large blank areas with blurred stacked to-dos behind, larger cards, orbit lines, dot grids
- But key information needs room to breathe: one idea per screen, main caption + one subject + the small text that's needed
