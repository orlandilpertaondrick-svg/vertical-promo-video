# Feedback → rules (English translation of `references/lessons.md`)

Feedback received while making real films, problems found in self-review, and the rules (and reasons) that came out of them. After each new film, append new lessons at the end.

## Product promo (public feeds, about 11 rounds)

| Feedback | Rule | Why |
|---|---|---|
| "Isn't making the video in code cheaper, without a video model?" | Picture in code, sound synthesized with ffmpeg | No external cost, precise edits, reproducible |
| "Not refined / not engaging enough; use your taste" | Each round, pick the problems yourself and say what will change before changing it | The user hands taste to Claude but needs to see the reasoning |
| "Sound and picture should feel connected and matched" | SFX times and on-screen actions share the same timing constants | Retiming moves the sound automatically |
| "The opening doesn't grab attention" "The opening looks different from the rest" | Move at the opening, use a familiar scene, keep the style consistent | The first 3 seconds decide the swipe; a style break looks stitched together |
| "The dot in the logo is in the wrong place" | Measure the logo geometry from the official vector file; never draw it by eye | A wrong brand mark is a hard error |
| "Too much empty space" | Fill with blurred layers, larger subjects, orbit lines | Large blank areas look empty and unfinished in vertical video |
| "I can't read the line below" | Small text ≥24px, dark enough | It's watched on a phone |
| "Don't mention platforms that aren't supported yet" | Only mention what is supported and works | Public promotion can't promise what can't be done |
| "The hiss at the start is too loud" | Noise-type SFX at volume ≤0.2 | Harsh sound makes people close the video |
| "The music in the first seconds doesn't match the rest" | One piece of music for the whole film, varying by section | A break in sound style is more obvious than in the picture |
| "The demo is too simple; make it more complex" | Demo cases realistic and complex, with the full chain | A simple demo makes the product look weak, and customers don't believe it |
| "Should we also make a 30-second cut?" → in the end only 1 minute | Default to about 60 seconds only | One film tells one thing; 60 seconds is enough |

## Industry acquisition film (lab testing, v1–v7)

| Feedback | Rule | Why |
|---|---|---|
| "Customers know the workflow better than you; don't explain the industry's logic or how it makes money" | Only "your problem → how we solve it → the result" | Explaining basics to insiders looks like an outsider |
| "Acquisition videos are at most 1 minute: attract first, sales follows up on details" | One film, one thing, shown through usage scenarios | The film opens the door; it doesn't explain everything |
| "Screenshots of the customer's current system can't be shown" | Pain scenes use redrawn illustrative UI | Screenshots contain customer data, and the film shouldn't be tied to one vendor's system |
| "The demo is only a reference; the product is still in development" | All product screens illustrative, labeled "UI is illustrative" | So customers don't take illustrative screens as a delivery promise |
| "No outsourcing, find a low-cost way, no video model" | Web animation + ffmpeg (Remotion requires a commercial license for companies over 3 people, so new films don't use it) | No cost, no licensing risk |
| "Change the case; see what suitable material the demo has" | Pick cases from real demo records | Evidence-based, not invented |
| Self-review: frame 0 almost black | Frame 0 is the cover (the chat preview) | People see it first in the chat list and decide whether to open it |
| "The first three seconds aren't good; change the style" | Open with a familiar scene (a message on the lock screen), not a slide title page | Title pages are static and preachy, the first to be swiped away |
| "Test on the demo and build a harder, more complex case" | Build the complex case from verified capabilities; list unverified items for confirmation | Complexity persuades, but don't promise what can't be done |
| "This line feels off to an insider" (the system chose the standard version for the customer) | The system only finds problems and hands them to a person, never deciding for the customer; check the whole film for similar wording | In the industry such decisions are confirmed by people with the customer |
| Self-review: one industry fact was wrong | Check industry facts | One factual error ruins the credibility of the whole film |
| "It looks like only the report went into the system" → "all three are linked and go in together" | The connecting line starts from the group frame (the whole group), not from one card; keep the graphics simple | The starting point decides how viewers read it; complicated lines are harder to read |
| "This industry gets custom solutions, not a generic product" | End-card positioning "Different workflow? We build it your way"; never "solution for industry X" | Positioning must match the actual business model |
| "No voice-over version; just deliver the MP4 with audio" | Deliver only one MP4 with music and SFX | The main channel is sending the original file; SFX are cut to the picture, so platform music wouldn't line up |
| "No logo, don't stress the brand; it hurts reach" | No branding on screen by default: turn `TurnTitle`, end card `ClosingCard`, no badge or website; post copy doesn't mention the brand either | Platforms treat logos, branded end cards and URLs as hard ads and cut reach; conversion comes from the account name and direct messages |
| Self-review bugs: ripple turning into a solid disc, flash-backs when scrubbing backwards, heading text shrunk, two layers of text ghosting | See "Known pitfalls" in components.md | Spot-checking a few frames in order doesn't find them |

## Review of the template itself (two rounds of cross-review + retesting)

| Finding | Rule | Why |
|---|---|---|
| When the audio is shorter than the picture, `-shortest` cuts the last frames | Pad the audio to the film length; after export **measure** video and audio durations of the output instead of trusting computed values | The "set to 60 seconds" in the log doesn't reveal it |
| Children of a hidden shot set `visible` themselves and show through when scrubbing back | When hiding a shot, also set opacity 0; components toggle visibility only via opacity | See components.md |
| The leftover-state check's reference frames carried other seek history, so the same bug was caught only sometimes | Reference frames are played in order, frame by frame, in a fresh page (the same history as export); compare jumps back from the start, the end and a few fixed later points; also check 0.25 s after each shot enters | The reference must equal the real history during export |
| After adding transition checkpoints, clean projects also reported leftovers, intermittently | Report a leftover only when "pixels clearly differ" and "the visible element state differs" both hold; name the element in the report | When an element scales continuously, when Chrome re-rasterizes text at the new scale isn't fixed; two identical sequential plays can differ by thousands of pixels |
| Component counts were hard-coded; one more item went out of frame | Compute widths from the count; throw above the limit | Counts always change with the industry |
| Components threw above their limits, but all you saw was "page not ready within 15 seconds" | QA and export collect page exceptions and report the real cause along with the timeout | A safeguard whose error can't get out is no safeguard |
| After editing chat copy a keyword wasn't found and the flying chip took off from (0,0) | Throw when not found | Silent errors are harder to track than loud ones |
| Creating a project with missing files built half a project, and an existing folder could be overwritten; with restricted write access, creating a temp folder outside the target failed | Check resources first; refuse non-empty folders; write only inside the target, and on failure clean up only what this run created | A template tool must never destroy the user's things |
| Switching industries changed only the data constants, not the copy hard-coded in the HTML | Go through the "industry replacement checklist" in components.md | Table headers and button copy are scattered through the HTML |
| A failed acceptance still overwrote the old film and cover first | Accept on a temporary file and replace only if it passes; otherwise save as `*_未通过.mp4` | "Publish first, check later" is no acceptance at all |
| True peak of an SFX-only mix was -0.3 dBTP, over the limit | Measuring stage by stage located the AAC encoder overshoot; now measure after encoding and lower by the excess | The acceptance criterion is defined on the output, so correction must use measurements of the output |
| Pure silence failed the two-pass loudness processing (-inf) | Skip loudness correction for silence | Edge inputs must actually be run, not only normal films |
| A music setting of `total: null` crashed QA itself | Check types before comparing values; check.py and gen_music share one set of music rules | A QA tool must report bad data, not crash on it |
| The Python bundled with macOS is 3.9 | Keep scripts 3.9-compatible; verify with static checks (syntax + f-strings + APIs new in 3.10) | A template that doesn't run can't be used |
| After closing Chrome, its profile folder occasionally wasn't fully deleted (2 left in 30 runs) | Ask Chrome to exit cleanly first, then end the whole process group, and retry deleting until it's gone | After the main process exits, a network child process still writes one last time and recreates the folder just deleted |

## Multi-store report film (two styles: bold poster → 3D miniature town, about 15 rounds)

| Feedback | Rule | Why |
|---|---|---|
| Self-review: a 15-character main caption didn't fit one line; the last two characters were out of frame and QA didn't report it | check.py checks for text out of frame (measuring the text itself and reporting only text partly cut off); at 80px a main caption holds about 11 characters per line | Out-of-frame text raises no error; it's silently cropped. Too many false alarms and people stop reading the report |
| Self-review: a page container named `.page` was squashed into a small white box by the library's style of the same name | components.md lists the class names taken by components, and check.py checks for collisions; pages don't reuse them | Global CSS class names contaminate each other, and the symptom is far from the cause |
| Self-review: card height estimated by mental arithmetic was wrong twice (forgot borders and line height); text got cut | Measure layout sizes with offsetHeight instead of estimating; after changes, capture and zoom in to verify | Estimates miss borders, line heights and padding |
| Self-review: the leftover check treated "same styles written in a different order" as a different state; a page error crashed the QA script itself | Sort styles by property name when comparing; when the error scan finds problems, list them and exit | Tools must explain the problem, not make people read a traceback |
| "Change the background music; the style must be completely different" | gen_music gained the marimba, lofi and dawn styles; Claude can't hear, so make two versions for the user to choose and match section levels to an approved style | Sound can only be safeguarded by measurement; whether it sounds good is a human call |
| "Tone it down": screen shake, things "slamming" in with scale, dense SFX too noisy | Default motion is slide-in / fade-in (≤30px movement, ≤1.1× scale), no screen shake; SFX only at key moments | A promo must let people read the information; noise looks cheap |
| "Too similar to the last film's style; it has to change" | Changing style means changing the **visual grammar** (what carries information, spatial relations, camera language), not just colors, fonts and corner radii; offer 3 different grammars at once (this time: isometric town metaphor / data-journalism charts / whiteboard drawing) | If both skeletons are "UI cards + page turns", no amount of recoloring makes it feel like a different film |
| Self-review: two background layers crossfaded in the wrong stacking order, one completely covered; QA all passed | After changing colors, stacking or opacity, sample pixels or look at frames to confirm the effect actually appears | QA catches "errors", not "had no effect" |
| "It's not good; make it fresh and new" (no specifics) | First review frame by frame yourself and list concrete problems, then compare 3 directions with key frames: two frames per direction (the opening + the same solution shot); once the direction is set, prioritize "facts and compliance → protagonist and emotion → life in the world → camera" | Only tweaking details gets rejected again; comparing the same shot shows the difference |
| Chose "still working at 23:47" for the opening | Base the emotional hook on the audience's real situation; time and light can carry the narrative by themselves | A fresh art style works once; recognizing their own situation keeps people watching |
| Self-review: captions said "the reports are exported by people", but the picture showed light points flying from every store into the system | **On-screen metaphors must respect the compliance red lines too**: draw data flowing the way it actually does | Viewers trust the picture more than the captions |
| AI listening review (by in-feed ad standards): energy "deflates" after the climax, weak sound hook at the opening, 3 static seconds before the end | After the climax, the new section's bass enters on the first beat and a bell with reverb bridges the turn; a crisp transient at 0 s; no static picture longer than 2 seconds before the end | An outside reviewer hears what Claude can't; verify changes by measuring section loudness |
| Self-review: changed the arrangement code, but section loudness of the film barely changed | After changing sound, measure section loudness on the output; the music cache key includes the contents of gen_music.py | "Changed" doesn't mean "made it into the film" |
| "Claude has no image or audio model; give that work to the models that are good at it" | Split: AI generates plates, the opening shot, music and voice-over, and does listening reviews; Claude trims and joins, mixes with ducking, wires assets into the page, checks compliance and measures. AI video is extracted to a frame sequence and drawn on a canvas in sync, never seeked with `<video>` | Outside assets must be "reproducible per frame" before entering the pipeline |
| "The cover is nice; make the film's content like that, more real" | Realism from AI plates, information from code: one master image + "change only the light / add only one thing" for 8 lighting states; grid coordinates mapped to the four corners of the base so overlays land automatically | Every building must stay put for crossfades to work; editing copy never requires regenerating images |
| "Make the voice-over sound less like AI" | Rewrite the script first (break up four-character parallel phrases, add "and also" to lists), then switch to a conversational style description; generate several takes, rank them by blind listening, and re-record only the most artificial lines | Half the AI flavor is in the script; changing the voice alone won't remove it |
| "The data flow is backwards" "Not one dashboard per store" "Don't hard-code the store count" | Before writing the script, ask: data from whom to whom, who sees the dashboard, how many dashboards; end with "N stores", no fixed upper limit; when the wording changes, change captions, voice-over, picture and audit trail together | If the business direction is drawn backwards, a beautiful picture is still wrong |
| "The music at the transition is suddenly loud, a different song" | Crossfade the music sections and match their loudness; after cutting picture, recheck the music seams | Cuts leave gaps in the music that you can't see in the picture |
| Self-review (after delivery): a camera pan overshot and a strip of background showed on one side; QA didn't report it | The camera function clamps its bounds so the plate always fills the frame; checklist item "no background showing at the edges" | The out-of-frame check covers text only, not exposed background |
| Wanted to turn the film into a template only after all working files had been deleted; the music and voice-over sources were unrecoverable | After the final cut and before deleting working files, move source, plates and prompts into examples/ | Wanting to save disk space doesn't mean giving up reuse |
| Making the public template: the example plates were the same town as a film currently running as an ad | Regenerate a different town for public example plates; scrubbing the text doesn't stop the visuals from matching | Films others make from the template would look exactly like your own ad, and anyone who has seen the ad could link the two |
| Regenerating the plates: the first sunrise sky was too pale for white text, and the dawn was brighter than the sunrise | Set sky brightness in time order when prompting (night → dawn → sunrise getting brighter) and say whether the top 40% carries white or dark text; after generating, measure drift with plates.py check | Each lighting change is a separate edit; the model knows neither the order nor the caption colour |
| Fresh review with a new model: the first "lights-off" building looked charred with its windows still glowing, and the closing button covered the lighthouse; earlier rounds missed both on the overview sheet | Besides the overview, export one frame per second and look at it enlarged; make things "go dark" by revealing a real lights-off plate, not with a darkening filter | Each overview cell is only 270 px wide: enough for composition, not for judging one building |
| Review: after a timeline change the mouse pointer vanished from the form-filling shot | Derive component default times from the values passed in; after changes run a "shift everything by 1 second" test, where every shot should look the same as before | A time hard-coded in a component default can't be found by searching film.html |

## Appendix (add here after new films)

| Date | Film | Feedback | Rule | Why |
|---|---|---|---|---|
