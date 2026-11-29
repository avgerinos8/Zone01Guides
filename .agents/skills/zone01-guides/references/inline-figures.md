# Inline Figures & Diagrams (CSS Stacked Blocks & Inline SVG)

Derived strictly from [template-inline-figures-updated.json](file:///C:/dev/Zone01Guides/lessontemplate/_docs/template-inline-figures-updated.json) (v4).
**NEVER read or apply `template-inline-figures_specific-dontUse.json`.**

---

## 1. Does the Figure Earn Its Place?

- **Use a figure ONLY** when the concept has spatial/structural geometry that prose alone forces the reader to reconstruct mentally: **time/timeline, position, flow, hierarchy, overlap, memory layout, or scale**.
- **Do NOT add a figure** merely to illustrate what a sentence already states clearly (decoration costs attention).
- **Check native components first**: Before writing custom CSS/SVG, check whether `.card`/`.grid2`/`.grid3`, `.glossary-table`, `.glossary-strip`, or `.callout` expresses it equally well.

### Choosing the Medium
- **Stacked CSS block**: Best for code or pseudocode divided into colored zones/phases. Flows naturally with text, wraps cleanly on narrow screens, and keeps text selectable.
- **Inline SVG**: Best when real spatial geometry is required (axes, Bezier curves, arrows, overlaps, crosshatching, rotated marginalia).
- Both can coexist on the same slide when they serve different needs.

---

## 2. Aesthetic Direction & Color Protocol

- **Clean infographic style**: Precise geometry, crisp lines (`stroke-linecap="round"`), subtle dark/gray low-opacity shadows for depth (never colored shadows, never border-stacked-on-border).
- **Restraint**: Every arrow, box, shadow, and color must answer a reader's question — if an element does not inform, remove it.
- **Typography inside figures**: 3 hierarchy levels max (title, data, secondary note). Labels sit *inside* the figure where they point (not as a detached caption below). Secondary notes recede via opacity, not tiny illegible font sizes.
- **Color limits**: `2–4` colors per figure (`~6` max perceptually).

### Strict Color Protocol (ZERO Hardcoded Hex)
- **NEVER emit hardcoded `#hex` colors** anywhere in inline SVG attributes (`fill`, `stroke`) or custom CSS styles!
- Derive everything from the deck's CSS variables:
  - Ink / primary structure: `currentColor` (white/light text in dark themes) and secondary lines in `var(--tone-4)` or `var(--tone-5)` or `rgba(var(--tone-text-rgb), ...)`.
  - Semantic / accent colors: `var(--accent)`, `var(--correct)`, `var(--wrong)`, `var(--tone-1..5)`, and translucent fills via `rgba(var(--tone-N-rgb), alpha)` or `rgba(var(--accent-rgb), alpha)`.
  - **Confirm theme tokens first**: Inspect the target lesson's `static/theme-*.css` before assigning semantic tone vars (also check whether the deck uses a dark or light background, since alpha contrast differs). If tone mapping is ambiguous, build monochrome in `currentColor` and ask/note which tokens should encode which regions.

---

## 3. Inline SVG Craft & Responsive Rules

1. **Tight `viewBox`**: Start right on the figure geometry (no huge wasted top/bottom margins).
2. **MANDATORY `max-width` + centering**:
   - **NEVER use bare `width: 100%` without a `max-width`** — `width: 100%; height: auto;` scales proportionally upward on wide monitors, turning figures giant.
   - Standard root attributes:
     ```html
     <svg viewBox="0 0 W H" xmlns="http://www.w3.org/2000/svg"
          style="width:100%; max-width:920px; height:auto; display:block; margin:18px auto; color:inherit;">
     ```
   - Sizing judgement: typically `~920px–1024px` max-width for text-dense diagrams; lower (`~720px`) only for sparse diagrams with large elements.
3. **Narrow-screen readability & reflow**:
   - Check what font size your smallest SVG label effectively reaches on a narrow phone (`~360px` wide) when scaled down from `viewBox` width `W`. Break long strings into two lines rather than overflowing `viewBox`.
   - `<style>` media queries **do not work reliably** on dynamically injected content (`innerHTML`). If true reflow is ever needed, either build that part as wrapping HTML/CSS flex/grid, keep the diagram narrower from the start, or use `ResizeObserver` / two layouts only when strictly necessary (never break timelines/axes across wrapped rows).
4. **Global SVG `id` prefixing**: `<defs>` IDs (`pattern`, `marker`, `filter`, `clipPath`) live in one shared document DOM across ALL slides. **Always prefix every SVG `id`** uniquely per diagram (e.g., `id="sw-arrow"`, `id="dp-hatch"`) so multiple diagrams never collide.
5. **Exact numerical coordinates**: Compute timelines, bars, and grid coordinates mathematically from the data — never eyeball proportions.

### Visual Techniques Toolkit
- **Hatching**: Repeating rotated `<pattern patternTransform="rotate(-35)">` with consistent angle across the figure.
- **Curves & Brackets**: Clean Bezier curves (`C ...`) exiting/re-entering frames for non-linear connections; brackets grouping zones.
- **Marginalia**: Rotated side labels (`transform="rotate(-90 cx cy)"`) as notebook margin notes.
- **Blueprint / Sticker aesthetic** (when contrasting multiple distinct elements):
  1. Diagonal crosshatching at low opacity (`0.10–0.15`) inside large boxes.
  2. Transparent pills behind titles/code: rounded `<rect rx="8">` with accent/semantic colors (`var(--accent)`, `var(--correct)`, etc.) at `opacity="0.4"`.
  3. **`.blacked-shadow` sticker typography** (class defined in `static/style.css`): use **EXCLUSIVELY** for large labels placed in front of transparent pills. **CRITICAL**: `fill` & `stroke` on `.blacked-shadow` text MUST always be **light-colored** (`var(--tone-1)`? Wait — check the deck's actual `theme-*.css`! In dark themes `--tone-1` is near-black and `--tone-text`/`--tone-4`/`--tone-5` are light, whereas `--tone-1`/`--tone-2` may be dark — inspect the actual theme file so the text contrasts strongly with the black shadow!).
  4. Vertical marginalia (`rotate(90)` / `rotate(-90)`) cutting across box edges, plus thin connector lines with proper z-order.

---

## 4. Structure, Numbering & Prose Pairing

- **Rhythm**: Short intro explaining *why* the figure exists → the figure → per-part analysis → callouts for exceptions & traps.
- **Per-part explanation**: Each labeled part gets one focused paragraph (what it is, why it sits there, what breaks if missing/moved). Avoid duplicating the diagram word-for-word, and never leave anything inside the diagram unexplained in prose.
- **Honesty callout**: If a diagram shows *shape/structure* rather than *correctness/mechanism*, state explicitly what it does NOT guarantee.
- **Region numbering**:
  - With `2–3` parts, plain names in prose + labels usually beat numbers.
  - When numbering IS helpful, **avoid Unicode circled glyphs (`① ② ③`)** — they render tiny and inconsistently across OS fonts. Build HTML/SVG circular badges instead, keeping the badge color, bold prose heading color, and figure stroke color identical (`var(--tone-N)` / `var(--accent)`).
- **Template literal escaping**: Never emit raw `` ` `` or `${`; double backslashes (`\\\\`) in ASCII art; escape `< > &` inside `<pre><code>`.
