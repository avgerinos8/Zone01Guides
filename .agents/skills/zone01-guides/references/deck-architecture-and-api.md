# Deck Architecture, HTML Scaffold & `addContent` API

Authoritative reference verified against [static/script.js](file:///C:/dev/Zone01Guides/static/script.js), [static/style.css](file:///C:/dev/Zone01Guides/static/style.css), [static/highlighter.js](file:///C:/dev/Zone01Guides/static/highlighter.js), [static/notify-progress.js](file:///C:/dev/Zone01Guides/static/notify-progress.js), and [lessontemplate/sample.html](file:///C:/dev/Zone01Guides/lessontemplate/sample.html).

---

## 1. `<head>` & Script/CSS Load Order

Every lesson is a standalone HTML file at the repository root (e.g. `02-go-02.html`). Start from [lessontemplate/sample.html](file:///C:/dev/Zone01Guides/lessontemplate/sample.html), keeping the two inline safety scripts at the top of `<head>` intact:

1. **`window.__initialHash` capture & strip** (first `<script>` in `<head>`): prevents native browser scroll-to-fragment bugs before JS builds the slides.
2. **Pre-init `window.addEventListener("error")` failsafe** (second `<script>` in `<head>`): catches uncaught errors before `window.__pageInitialized = true` and offers a grayscale `Reset Progress` screen.
3. **Metadata & SEO tags**:
   - `<title>[TOPIC] — Δωρεάν Ελληνικό Tutorial | Zone01 Athens Guides</title>`
   - `<meta name="description" ...>`, `<meta name="robots" content="index, follow">`
   - `<link rel="canonical" href="https://guides01.devs.surf/[FILENAME].html">`
   - `<link rel="icon" type="image/png" href="images/favicon.png">` (or full `https://guides01.devs.surf/images/favicon.png`)
   - OpenGraph (`og:type="article"`, `og:site_name`, `og:locale="el_GR"`, `og:title`, `og:description`, `og:url`, `og:image="https://guides01.devs.surf/images/zoneHaze.jpg"`) + `twitter:card`
   - Optional/recommended `<script type="application/ld+json">` (`LearningResource` with `teaches` and `hasPart` — see [toc-and-site-index.md](./toc-and-site-index.md)).

### CSS Load Order (strict)
```html
<link rel="stylesheet" href="static/style.css?v=20260801">
<!-- Include ONLY if the lesson uses visualizers or .vz-* classes: -->
<link rel="stylesheet" href="static/viz-style.css?v=20260817">
<!-- MUST load AFTER style.css (and viz-style.css) so :root palette vars override defaults: -->
<link rel="stylesheet" href="static/theme-burgundy.css?v=20260801">
<!-- Optional projector overlay — MUST load LAST if used: -->
<!-- <link rel="stylesheet" href="static/present.css"> -->
```

### `<body>` Scaffold & JS Load Order (strict)
Required siblings inside `<body>`:
- `<div id="progress-track"><div id="progress-fill"></div></div>`
- `<div id="slide-bg-layer"></div>` (**must** be sibling of `#deck`, NEVER nested inside `.slide`)
- `<div id="deck"></div>`
- `<div id="nav-bar">...</div>` (`#btn-toc`, `#btn-prev`, `#dots`/`#dots-track`, `#slide-counter`, `#btn-next`)
- `#toc-backdrop` and `#toc-sidebar` containing `#toc-list`

Scripts before the inline course `<script>`:
```html
<script src="static/script.js?v=20260801"></script>
<!-- Include if using progress/completion emails & #feedback-form: -->
<script src="static/notify-progress.js?v=20261129"></script>
<script src="static/highlighter.js?v=20260801"></script>
<!-- Include ONLY if the lesson embeds interactive visualizers: -->
<script src="static/vizJS/viz-common.js?v=20260826"></script>
<script src="static/vizJS/viz-<name>.js?v=20260826"></script>
```
*(Note: `sample.html` had an older `static/viz-common.js` path; always use `static/vizJS/viz-common.js`.)*

Ending of the inline `<script>`:
```js
initSlideDeck({
  version: "1.0.0",
  notifyUrl: "https://script.google.com/macros/s/AKfycbzZRFWgg0WwQXHE6H0yg-QS-cem-d4qaYYYNmZ58Fss-fZmSXqmuu-u7DPXyLzn1Lc/exec"
});
```
*(Omit `notifyUrl` if progress/feedback reporting is intentionally disabled for a standalone page.)*

---

## 2. `addContent(html, opts?)`

Creates one slide from a raw HTML template-literal string. Every call to `addContent`, `addQuiz`, `addFillBlank`, or `addMatching` pushes **one** entry onto `slides[]` in file order.

- **Supported `opts`**: `{ bg?, overlayAlpha?, backgroundSize?, backgroundRepeat?, backgroundPosition? }` (see [themes-and-backgrounds.md](./themes-and-backgrounds.md)). `addContent` does **NOT** accept `label`, `note`, or `allowHTML`.
- **Slide opening**:
  - Standard content slides open with `<div class="eyebrow">Ενότητα N / TOTAL — Τίτλος</div>` immediately before `<h1>...</h1>`, optionally followed by `<p class="lede">...</p>`.
  - Repeat the exact same eyebrow on continuation slides of the same section.
  - Never output unwrapped bare text as the body of a slide.

### Whitelisted HTML Elements & Classes

| Pattern | Purpose |
| :--- | :--- |
| `<div class="eyebrow">...</div>` | Section label above `<h1>` (required for `extract_toc` eyebrow-redirect when containing `Ενότητα`). |
| `<h1>`, `<h2>`, `<h3>` | Headings (`<h1>` once per slide for its main title; `<h2>`/`<h3>` for subsections). |
| `<p>`, `<p class="lede">` | Body paragraph and emphasized lead paragraph. |
| `<div class="callout"><span class="tag">...</span>...</div>` | Warning / attention box (accent-bordered). |
| `<div class="callout good"><span class="tag">...</span>...</div>` | Positive / confirmation box (`--correct` green-toned). |
| `<div class="grid2"><div class="card"><h3>...</h3><p>...</p></div>...</div>` | 2-column responsive card grid (`card-tag` also styled for small uppercase card tags). |
| `<div class="grid3">...</div>` | 3-column responsive card grid (auto-collapses on narrow screens). |
| `<pre><code class="lang-...">...</code></pre>` | Auto-highlighted code block (copy button added automatically by `decorateCodeBlocks()`). |
| `<table class="glossary-table"><tr><td class="gt-term">...</td><td class="gt-def">...</td></tr></table>` | Glossary variant 1 (formal table, **no `<thead>`**). |
| `<div class="glossary-strip"><div class="gs-pill"><span class="gs-name">...</span><span class="gs-def">...</span></div></div>` | Glossary variant 2 (flex-wrapping pills; optional `.glossary-group` wrapper). |
| `<div class="glossary-columns"><div class="gc-line"><span class="gc-term">...</span><span class="gc-def">...</span></div></div>` | Glossary variant 3 (compact multi-line list). |
| `<div class="sources-list"><a href="..." target="_blank" rel="noopener">...</a></div>` | Closing reference links. |
| `<div class="spoiler"><div class="spoiler-lock"><span>... — Drag to reveal →</span></div>...</div>` | Drag-to-reveal hidden answer/hint (see [interactive-elements.md](./interactive-elements.md)). |
| `<div id="final-score"></div>` | Aggregate score placeholder (place once, typically on the closing slide). |

### Title Slide Markup (First Slide Only)
```html
<div class="title-slide">
  <div class="title-badge"><img src="./icons/icon.png" alt="Course icon" onerror="this.parentElement.innerHTML='<span class=&quot;fallback&quot;>?</span>'"></div>
  <div class="kicker-line">Zone01 Athens · Cohort 2.3 · Author: AVGERINOS PAVLOS</div>
  <h1>[ΘΕΜΑ]<br>[Υπότιτλος]</h1>
  <p class="lede">[1-2 προτάσεις εισαγωγής.]</p>
  <div class="callout"><span class="tag">ΣΗΜΕΙΩΣΗ:</span>Άνοιξε ένα tab, ρώτα το AI για άγνωστες λέξεις ή κάνε copy-paste ό,τι σε δυσκολεύει για να σου το εξηγήσει με παραδείγματα. Ο οδηγός αυτός σου δίνει το push, η συνέχεια και η εξερεύνηση είναι δική σου!</div>
</div>
```

---

## 3. Syntax Highlighting (`static/highlighter.js`)

**Default rule**: ALWAYS use automatic language-based highlighting (`class="lang-*"` on `<code>`). Manual `<span class="tok-*">` spans are **only for rare exceptions** where the tokenizer cannot express something special.

### Supported Language Classes
- `lang-go`
- `lang-js`
- `lang-html`
- `lang-css`
- `lang-bash` *(colors escaped `&lt;placeholder&gt;` arguments distinctly)*
- `lang-docker`
- `lang-yml`
- `lang-json`
- `lang-generic` *(grays out line comments `#`, `//`, `--`, `;` — use for pseudocode or unsupported languages)*

### Rules inside `addContent()` Code Blocks
1. **Escape `<`, `>`, `&`** as `&lt;`, `&gt;`, `&amp;` in the raw HTML inside `<pre><code class="lang-...">...</code></pre>`. Otherwise the browser parses `<placeholder>` or `a < b` as HTML tags before `highlighter.js` reads `codeEl.textContent`.
2. **Never emit raw backticks (`` ` ``) or `${`** inside template literals! If showing JS template literals or backtick strings in Go/Bash/JS examples, note or avoid literal unescaped backticks (or escape `` \` `` and `\${` properly in JS source so the resulting HTML renders the character without terminating the outer template literal — verify with `node --check` via `verify_deck.py`).
3. **Preserved line wrappers (`ln-*`)**: `highlighter.js` preserves `<span class="ln-...">...</span>` elements when they wrap **whole lines** (never straddle a token across a span boundary).

---

## 4. Scoring, Persistence & Notifications

- **Per-page `localStorage` isolation**: `getStoragePrefix()` derives `"quiz_deck_" + location.pathname.replace(/[^a-zA-Z0-9]/g, "_") + "_"` so lessons never collide.
- **Version auto-wipe**: Passing a new `version` string to `initSlideDeck({ version })` clears `current_slide`, `answers`, `scores`, and `notified_100` for that page.
- **Aggregate `#final-score`**: `script.js` updates `#final-score` automatically (`Αποτέλεσμα SO FAR: N%` while incomplete, `Αποτέλεσμα: N%` when all scorable items have answers; unanswered items count as `0`). Never hardcode score text.
- **Dot grouping**: Consecutive interactive/special slides (`quiz`, `fillblank`, `matching`, plus `content` slides whose `.eyebrow` matches `/vscode challenge/i` or `/γλωσσάρι|λεξιλόγιο/i`) automatically group into `.dot-group` diamonds on `#dots-track`.
