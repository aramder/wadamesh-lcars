# LCARS style guide for wadamesh-lcars web pages

This is the one visual system for every wadamesh-lcars web page: the installer, the docs, and anything added later. The goal is a site that feels like a single LCARS terminal, so pages share these styles instead of carrying their own.

The look follows the screens of the starship computer: color blocks on black, condensed capitals, curved elbows, and numbers that change. It is an LCARS-style fan skin, not an official design (see [Credits and trademarks](#credits-and-trademarks)).

## Files

| File | What it is |
|---|---|
| `lcars.css` | The system: color tokens, the frame, every component, motion. |
| `lcars.js` | The moving parts: data cascade, changing codes, stardate clock, red alert toggle. |
| `index.html` | Live specimens of everything below. Open it in a browser. |
| `examples/terminal.html` | A full-screen console page. |
| `examples/document.html` | A long-form page with the rail as its table of contents, the model for `/docs`. |

The pages open straight from disk, with no build step. A deployed page needs `lcars.css` and `lcars.js` beside it, or a path to them.

## Principles

1. **Black ground, color blocks.** Shapes are solid fills on pure black. There are no outlines, borders, shadows, bevels or gradients, apart from the scan line's glow.
2. **Gaps, not lines.** Pieces are separated by a thin black gap (`--gap`, 0.35rem). Never draw a rule between two colors.
3. **Round or square, nothing in between.** Ends are full half circles (pills) or square cuts. Each elbow has one large outer curve and one concave inner fillet.
4. **Asymmetry.** Segments in a bar have different widths. Rail blocks have different heights. Repeating equal blocks look like a progress bar, not LCARS.
5. **Labels sit in the corner of their block.** Text in a block or pill is right-aligned and sits at the bottom right, in black.
6. **Capitals for interface, sentences for reading.** Titles, labels, buttons and readouts are uppercase. Body copy is sentence case.
7. **Numbers as texture.** Codes like `02-9917`, sector numbers and the data cascade make a panel feel alive. They mean nothing and should not look like real data.
8. **Few colors at once.** Any one region uses two to four colors from the palette. Orange is the accent. Bluey and red belong to the frame's top and bottom.
9. **Motion is stepped and sparse.** Things flick on, blink and rewrite. Nothing slides, bounces or eases. All of it switches off for reduced motion.

## Color

### Palette

The 15 LCARS Classic colors from [TheLCARS.com](https://www.thelcars.com), used with permission. The same values are in `src/ui-touch/LcarsPalette.h` for the firmware. The contrast column is black text on that fill (WCAG AA needs 4.5:1).

| Color | Hex | Token | Black on it | Typical use |
|---|---|---|---|---|
| Orange | `#EB943A` | `--orange` | 8.8:1 | Accent: page title, primary pill, data cascade, scrollbar |
| Butterscotch | `#EA9C72` | `--butterscotch` | 9.5:1 | Bar segments, sub-headings, warning callouts |
| Almond | `#D29B7F` | `--almond` | 8.7:1 | Rail blocks, short bar segments |
| Almond creme | `#FCC19F` | `--almond-creme` | 13.3:1 | Body text, hover state, pressed pills |
| Barley | `#EDB378` | `--barley` | 11.3:1 | Pills, meters |
| Bluey | `#8899FF` | `--bluey` | 8.1:1 | Top elbow, links, readout values, tag bars |
| African violet | `#BAA4E5` | `--african-violet` | 9.5:1 | Section headings, rail blocks |
| Lilac | `#8A72A7` | `--lilac` | 5.1:1 | Long bar segments, small pills |
| True mauve | `#C082A9` | `--true-mauve` | 7.0:1 | Rail blocks, pills |
| Dusty mauve | `#9D698A` | `--dusty-mauve` | 4.8:1 | Disabled pills |
| Subdued sienna | `#C47D69` | `--subdued-sienna` | 6.5:1 | Dim cascade digits, bar segments |
| Red | `#CF4F4F` | `--red` | 4.9:1 | Bottom elbow, alerts, errors |
| Mars | `#FF2200` | `--mars` | 5.5:1 | Pill press flash, red alert pulse |
| Dirty mauve | `#7A506D` | `--dirty-mauve` | 3.2:1 | Unlabeled bar segments only |
| Brown | `#895129` | `--brown` | 3.3:1 | Unlabeled bar segments only |

### Roles

Pages use role tokens, not raw colors, so a change of look is one edit in `lcars.css`.

| Token | Default | For |
|---|---|---|
| `--bg` | black | The page |
| `--text` | almond creme | Body copy |
| `--heading` | african violet | Section headings and section bars |
| `--accent` | orange | Page title, primary pill, emphasis, scrollbar |
| `--link` | bluey | Links, readout values |
| `--frame-top` | bluey | Top elbow and its arm |
| `--frame-bottom` | red | Bottom elbow and its arm |
| `--on-fill` | black | Any text on a light fill |
| `--alert` | red | Error callouts, red alert |

### Contrast

The rule is the same as on the device (AGENTS.md, "Contrast"):

- Light fills (pills, rail blocks, table headers, elbows) take black text only. Every palette color except two scores 4.8 to 13.3:1 with black.
- Dirty mauve and brown fail with black and with the palette's light tones. Use them for unlabeled bar segments, never behind text.
- On black, every palette color except those two passes as text. Use almond creme for paragraphs, since it reads best over long runs. Keep lilac, dusty mauve and red text to large sizes.
- Never put palette-colored text on a palette-colored fill. Violet on butterscotch is about 1:1.

## Type

Antonio (SIL Open Font License 1.1), a condensed face in the LCARS manner, at weights 400 and 700. Load it from Google Fonts before `lcars.css`:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Antonio:wght@400;700&display=swap" rel="stylesheet">
```

There is no monospace anywhere, including identifiers and numbers. Use a readout tag instead.

| Style | Size | Weight | Case | Color |
|---|---|---|---|---|
| Page title | 3rem | 700 | Capitals | `--accent` |
| Section heading | 1.6rem | 700 | Capitals, 0.08em tracking | `--heading` or the bar's `--c` |
| Sub-heading | 1.3rem | 400 | Capitals, 0.06em tracking | butterscotch |
| Body | 1.35rem | 400 | Sentence | `--text` |
| Pill label | 1.5rem (1.8 big, 1.15 small) | 700 | Capitals, 0.08em tracking | black |
| Readout, codes, cascade | 1.1 to 1.4rem | 400 | Capitals | `--link` or `--accent` |

Body text has 0.03em tracking and a 1.4 line height, and paragraphs stop at about 46em wide. Bold in body copy is orange at weight 400, not heavier.

## Layout

### The frame

Every page sits in one frame, a grid on `.lcars`:

```
+-----------+------------------------------------------+
| elbow.top |  header: h1 . . . . . . . . . . readout  |
|           +=====( bar.top: arm, segments )==========)|
+--+  rail  |  main                                    |
   | block  |    .panel (scrolls)       .cascade       |
   | block  |                                          |
   | block  |                                          |
+--+--------+=====( bar.bot: arm, segments )==========)|
| elbow.bot |                                          |
+-----------+------------------------------------------+
```

The elbow and its bar's first segment (`span.arm`) are one shape: same color, no gap. Under the turn sits a concave fillet, made with a radial mask. The rail's blocks stack below the top elbow, and the bottom elbow closes the column. Add `.no-bottom` to drop the bottom row on short pages.

Geometry tokens, all in rem:

| Token | Default | Is |
|---|---|---|
| `--gap` | 0.35rem | The black gap between any two pieces |
| `--rail` | 9rem | Sidebar width (5.5rem on narrow screens) |
| `--top` | 6.5rem | Top frame height |
| `--bot` | 3.2rem | Bottom frame height |
| `--arm` | 1.6rem | Bar thickness |
| `--fillet` | 2.4rem | Inner elbow radius, and the arm's width |
| `--outer-top`, `--outer-bot` | 4rem, 3rem | Outer elbow radii |
| `--inset` | 3.2rem | Content's distance from the rail |

### Scaling

Every size is in rem, and the rem follows the window: `font-size: clamp(9px, min(1.15vw, 2.05vh), 22px)` on `html`. The whole frame scales as one piece, from a laptop to a wall screen, and always fits the window without page scrolling. Only `.panel` scrolls, inside the frame, with an orange pill thumb on a dark track. Its text fades out at the top and bottom edges instead of being cut off by the frame.

On phones and portrait windows (under 760px wide, or taller than wide) the page scrolls as a whole instead. The rail narrows, its last block runs down to the bottom elbow, and the cascade and header readout are hidden. These rules apply only to the page's own frame (`body > .lcars`), so a small frame shown inside content keeps its size.

## Components

Every component below is live in `index.html`. Colors come from the `--c` custom property, so one class covers every color: `style="--c:var(--bluey)"`.

### Elbows

```html
<div class="elbow top"><span class="code">LCARS <span class="rnd">4471</span></span></div>
<div class="elbow bot"><span class="code">SECTOR 001</span></div>
```

The top elbow is `--frame-top` (bluey) and the bottom one is `--frame-bottom` (red). The `.code` label sits in the corner, in black.

### Bars

```html
<div class="bar top">
  <span class="arm"></span>
  <span style="--f:6"></span>
  <span style="--c:var(--almond);--f:1"></span>
  <span class="label">T-DECK</span>
  <span style="--c:var(--orange);--f:.6"></span>
</div>
```

Each `span` is a segment. `--f` is its share of the width and `--c` its color (orange by default). Only the last segment rounds off. A `.label` is colored text on black inside the bar, set in the bar's height. Use three to six segments of clearly different widths.

### Section bars

```html
<div class="section-bar" style="--c:var(--butterscotch)"><h2>Navigation</h2></div>
```

A heading inside a bar: a rounded stub, the title in the bar's color, and a long rounded rule. Use one per major section. Change the color from section to section.

### Rail

```html
<nav class="rail" aria-label="Contents">
  <a href="#install" style="--c:var(--almond)">02 Install</a>
  <div style="--c:var(--bluey);--f:2" aria-hidden="true">03-<span class="rnd">2245</span></div>
</nav>
```

Blocks stack down the left with a gap between them. `--f` sets a block's share of the height. A block holds a numeric code or a short label at its bottom right. Blocks that are links become the page's navigation: hover lightens them, and `aria-current="page"` marks the current one in orange. Decorative blocks are `div`s with `aria-hidden="true"`. Start link labels with a two-digit number (`01 Overview`).

### Pills

```html
<button class="pill big">Install</button>
<button class="pill" style="--c:var(--bluey)">Sync</button>
<button class="pill small" style="--c:var(--lilac)">Channel 1</button>
```

Black text, right-aligned, on a light fill. Orange is the primary action and other light colors are secondary. States: hover turns almond creme, a press flashes mars, `aria-pressed="true"` shows almond creme with a colored inset bar, and `disabled` is dusty mauve.

Variants: `.big` and `.small` sizes; `.left`, `.right` and `.square` for buttons that butt against each other in a `.pill-row`; `.pill-stack` for a column. A `.num` span puts a code at the far left: `<span class="num">01</span>Port`.

### Readout tags

```html
Pick the port named <span class="tag">USB JTAG/serial debug unit</span>.
```

Identifiers (ports, menu paths, node IDs, settings names) sit in a tag: capitals on a dark ground, with a bluey bar on the left. Set `--c` to recolor the bar. Use tags where other sites would use code formatting.

### Status lines and lights

```html
<div class="status"><span class="light blink" aria-hidden="true"></span><span>Standing by</span><span class="value">lcars-v1.0.0</span></div>
```

A round light, a word in capitals and a value in bluey. A blinking light means waiting or working. A steady light means a settled state. Color the light with `--c`: orange for normal, bluey for links and sync, red for faults.

### Callouts

```html
<div class="callout"><p>Back up first.</p></div>
<div class="callout" style="--c:var(--bluey)"><p>Nothing is uploaded.</p></div>
<div class="callout alert"><p>This browser can't reach USB devices.</p></div>
```

A field with a heavy colored left bar. Butterscotch is a caution, bluey is information, and `.alert` is an error in red.

### Data tables

```html
<table class="data">
  <tr><th>Link</th><th>RSSI</th><th>SNR</th></tr>
  <tr><td>Hilltop</td><td>-98</td><td>4.25</td></tr>
</table>
```

The header row is a band of rounded blocks in black text. The first column is an orange label and the numbers are right-aligned.

### Meters and the scan line

```html
<div class="meter" style="--v:.81;--c:var(--barley)"></div>
<div class="scan" aria-hidden="true"></div>
```

A meter is a dark track filled with separate segments up to `--v` (0 to 1). The scan line is a glow that sweeps along a dark track, for "working" without a known progress.

### Data cascade

```html
<main class="with-cascade">
  <section class="panel">...</section>
  <section class="cascade" aria-hidden="true"></section>
</main>
```

Four columns of right-aligned numbers beside the content. `lcars.js` fills them and rewrites a few cells every 140ms, lighting each changed cell almond creme for a moment. Keep it to wide screens. It is decoration and is always `aria-hidden`.

## Motion

| Effect | Class or attribute | Use |
|---|---|---|
| Power-up | `.boot` on the frame, `--d` on each child | Pieces flicker on in order of `--d` (0, 1, 2 ...), 90ms apart, when the page loads |
| Blink | `.blink` | A waiting light, a cursor |
| Flicker | `.flick`, offset with `--fd` | One or two rail blocks per page, never more |
| Sweep | `.scan` | Indeterminate progress |
| Changing codes | `.rnd` | Numbers in elbows and rail blocks, one change every 0.9s |
| Cascade | `.cascade` | See above |
| Red alert | `data-alert="red"` on `.lcars`, or a `data-alert-toggle` button | The frame turns red and the bars and rail pulse |

All animation uses `steps()` or hard keyframes, so it looks like a display switching, not like movement. Under `prefers-reduced-motion: reduce` everything above stops: the frame appears at once, and codes and the cascade are drawn once and stay put. Any new animation must join that off-switch at the end of `lcars.css`.

## Writing for the frame

- Interface text is short and in capitals: `INSTALL`, `STANDING BY`, `NO CONNECTION`. Nouns and verbs, no articles.
- Body copy stays plain, direct and in sentence case. The look is Starfleet; the instructions are not.
- Header readouts give context in two lines: what this screen is, then the stardate clock (`<span data-stardate>`).
- Decorative codes are made up: `LCARS 4471`, `02-9917`, `SECTOR 001`. They never carry real node IDs, keys or names.
- Demo data uses made-up names (`Relay Bravo`, `Hilltop`) or the Enterprise-D crew, as the simulator does. Never real contacts, channels or places.

## Making a new page

Start from `examples/document.html` for text and `examples/terminal.html` for a console, then:

1. Keep the trademark comment and the `copyright` meta tag at the top.
2. Link the Antonio font, `lcars.css` and `lcars.js`.
3. Pick the rail: navigation links for multi-page sections, decorative codes for a single screen.
4. Give the top bar a short `.label` naming the area (`DOCS`, `OPS`, `T-DECK`).
5. Add `--d` values in document order so the power-up runs top left to bottom right.
6. Check it at 1440x810, at a phone width, and with reduced motion on.

Page-specific CSS is fine for layout (a grid of readouts, say), but colors, type and shapes come from `lcars.css`. If a page needs a new component, add it to `lcars.css`, show it in `index.html`, and document it here.

### Don'ts

- No monospace, no outlined buttons, no drop shadows, no gradients other than the scan line.
- No light text on light fills, and no text on dirty mauve or brown.
- No equal-width segment rows, no thin divider lines.
- No ease-in or bouncing animation, and no animation that skips the reduced-motion switch.

## Credits and trademarks

- Colors: the LCARS Classic palette from [TheLCARS.com](https://www.thelcars.com), used with the author's permission.
- Type: Antonio, SIL Open Font License 1.1.
- LCARS was designed by Michael Okuda for Star Trek.
- LCARS and STAR TREK are trademarks of CBS Studios Inc. wadamesh-lcars is an unofficial, non-commercial LCARS-style fan skin and is not affiliated with or endorsed by CBS Studios.

Every page carries that notice in its source but not on screen: an HTML comment at the top of the file and a `copyright` meta tag.

```html
<!--
  wadamesh-lcars is an unofficial LCARS-style fan skin for wadamesh (GPL-3.0).
  LCARS and STAR TREK are trademarks of CBS Studios Inc.; this project is not
  affiliated with or endorsed by them. Colors: the LCARS Classic palette from
  TheLCARS.com, used with permission. Antonio font: SIL Open Font License 1.1.
-->
<meta name="copyright" content="wadamesh-lcars: unofficial LCARS-style fan skin for wadamesh (GPL-3.0). LCARS and STAR TREK are trademarks of CBS Studios Inc.; not affiliated with or endorsed by them. Palette by TheLCARS.com, used with permission. Antonio font: SIL OFL 1.1.">
```
