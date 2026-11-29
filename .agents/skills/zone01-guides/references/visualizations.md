# Interactive Step-by-Step Visualizations

Authoritative reference derived from [viz-common.js](file:///C:/dev/Zone01Guides/static/vizJS/viz-common.js), [viz-style.css](file:///C:/dev/Zone01Guides/static/viz-style.css), [viz-nqueens.js](file:///C:/dev/Zone01Guides/static/vizJS/viz-nqueens.js), [viz-loops.js](file:///C:/dev/Zone01Guides/static/vizJS/viz-loops.js), and [viz-boilerplate-overview.json](file:///C:/dev/Zone01Guides/lessontemplate/_docs/viz-boilerplate-overview.json).

---

## 1. STRICT IMMUTABILITY RULES (Read First)

When adding a new interactive visualization to any lesson:

1. **NEVER modify existing JavaScript files**:
   - Do NOT edit `static/script.js`
   - Do NOT edit `static/highlighter.js`
   - Do NOT edit `static/notify-progress.js`
   - Do NOT edit `static/vizJS/viz-common.js`
   - Do NOT edit any existing `static/vizJS/viz-*.js` belonging to another lesson/section
2. **NEVER modify, rename, or globally override existing CSS classes**:
   - Do NOT edit `static/style.css`
   - Do NOT edit or override existing `.vz-*`, `.vzm-*`, `.vzs-*`, `.vzf-*` rules in `static/viz-style.css`
3. **Where new code goes**:
   - **New JS**: Create a dedicated `static/vizJS/viz-<name>.js` wrapped in an IIFE + `VizWaitFor('<name>-viz', function (root) { ... })`.
   - **New CSS (only if existing classes aren't enough)**: **Append only** at the very end of `static/viz-style.css` using either:
     - a brand-new unique prefix (e.g. `.vz<short>-*`), OR
     - selectors strictly scoped under `#<name>-viz ...`.
   - **NEVER copy the legacy inline `<style>` / hardcoded hex pattern** seen in older `viz-bst.js` / `viz-list.js`. Always use the deck's CSS custom properties (`--tone-*`, `--accent`, `--accent-rgb`, `--correct`, `--correct-rgb`, `--wrong`, `--wrong-rgb`, `--ink`, `--ink-rgb`, `--font-mono`).

---

## 2. Why `VizWaitFor` Is Mandatory

`static/script.js` stores slides in `slides[]` and injects all slide HTML into `#deck` inside `initSlideDeck()` (`contentEl.innerHTML = slide.html`). Meanwhile, `<script src="static/vizJS/viz-<name>.js">` executes at initial page load, and inline `<script>` tags inside `addContent()` HTML do not execute under `innerHTML`.

Therefore, **NEVER** call bare `document.getElementById('my-viz')` at top level — wrap all initialization in:
```js
(function () {
  VizWaitFor("my-viz", function (root) {
    // Safe: #my-viz exists in the DOM now.
    // Query children inside root, build steps, wire buttons, call render().
  });
})();
```
*(No shared step-engine convention is imposed — each visualizer designs its own `steps[]` array shape and `render()` function.)*

---

## 3. Existing Classes to Reuse First

Before appending a single new line of CSS, reuse what already exists:

### Native Course Classes (`static/style.css`)
- `.reset-quiz-btn`: Secondary button look — ideal for Prev / Next / Play / Reset controls.
- `.quiz-code-block`: Accent-bordered stage container for the main visual grid/array.
- `.glossary-group` + `.glossary-strip` / `.gs-pill` / `.gs-name` / `.gs-def`: Responsive live variable/state display pills.

### Shared Visualizer Primitives (`static/viz-style.css`)
- **Controls & chrome**: `.vz-controls`, `.vz-tag`, `.vz-btn-stable` (fixed min-width for Play/Pause buttons whose label changes).
- **1D Array + Pointers** (no horizontal overflow on narrow screens):
  - One `.vz-pointer-row` per pointer (`left`, `right`, `i`, `j`) containing `.vz-pointer-cell` children — prevents pointer labels colliding when pointing at the same cell.
  - `.vz-array-row` containing `.vz-cell` children in matching order.
- **2D Grids** (backtracking, DFS/BFS, matrices):
  - `<div class="vz-grid" style="--vz-grid-cols: N">` with `rows * N` `.vz-grid-cell` children in row-major order.
- **Semantic-agnostic highlights** (usable on `.vz-cell` or `.vz-grid-cell`):
  - `.vz-highlight-a` (accent tint fill)
  - `.vz-highlight-b` (green inner ring `--correct`)
  - `.vz-highlight-c` (red inner ring `--wrong` + dimmed opacity)
- **Delta badge**: `.vz-diff-badge` + `.vz-show` + `.vz-positive` / `.vz-negative` (with `.vz-diff-eq` / `.vz-diff-value`, requires `position: relative` on its container).
- **State value flash**: `.vz-state-hl` (accent color for a `.gs-def` value that changed on the current step).

---

## 4. Step-by-Step Build & Verification Workflow

1. **Check `<head>` & `<script>` includes in target `<lesson>.html`**:
   - `<link rel="stylesheet" href="static/viz-style.css?v=20260817">` **before** `static/theme-*.css`
   - `<script src="static/vizJS/viz-common.js?v=20260826"></script>` **before** `<script src="static/vizJS/viz-<name>.js?v=..."></script>`, and both **before** the inline content `<script>`.
2. **Generate & verify the trace in Python/Node FIRST**:
   - Actually run the algorithm on the chosen dataset in a scratch script and verify every step's state and final result before transcribing or writing UI code.
   - **Granular step rule (default)**: When an algorithm has an inner loop (e.g., sliding-window shrink, column checks in N-Queens, inner loop passes), make **every inner iteration its own clickable step**, never collapsed into the outer loop pass (unless the user asks otherwise).
3. **Add container HTML inside `addContent(\`...\`)`**:
   - Give the root a unique `id="<name>-viz"`. Keep static skeleton clean; populate dynamic cells/steps from JS.
4. **Write `static/vizJS/viz-<name>.js`**:
   - IIFE + `VizWaitFor('<name>-viz', ...)`, disabled states at step boundaries (`cur === 0`, `cur === steps.length - 1`), min-height on narration notes (`.vz*-note`) so slide height doesn't jump between steps.
5. **Verify load-order & step behavior**:
   - Check JS syntax with `node --check static/vizJS/viz-<name>.js`.
   - Test with Node (or headless DOM) by loading `viz-common.js` + `viz-<name>.js` **before** inserting the `#<name>-viz` HTML via `innerHTML = ...` (reproducing real `initSlideDeck()` timing), then stepping forward and backward through all steps from `0` to `steps.length - 1` and checking boundary button `disabled` states.
   - Run `git diff static/script.js static/style.css static/highlighter.js static/vizJS/viz-common.js` to confirm **zero** unintended edits to existing engine files, and verify `git diff static/viz-style.css` is strictly append-only at the bottom.
