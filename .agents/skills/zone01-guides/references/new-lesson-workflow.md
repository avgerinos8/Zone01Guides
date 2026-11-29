# Workflow: Creating a Full New Lesson

Use this workflow when building a brand-new standard Zone01Guides study guide from scratch. (For cheat sheets, workshops, or checkpoints, see [non-standard-decks.md](./non-standard-decks.md).)

---

## Step 1 — Fill `guide_config` & Confirm Curriculum Plan

Before writing lesson prose, gather/confirm any missing configuration values:
- `topic`, `guide_title`, `file_name` (e.g. `15-topic.html`)
- `theme_css` (existing `static/theme-*.css` or new theme — see [themes-and-backgrounds.md](./themes-and-backgrounds.md))
- `icon_path` (from `icons/` or new asset)
- `deck_version` (default `"1.0.0"` or `"3.0.0"`)
- `notify_url` (include `static/notify-progress.js` + standard Apps Script `notifyUrl` unless disabled)
- `section_count` (typically `8`, adaptable when topic scope dictates)
- `already_taught`, `forbidden_constructs`, `will_be_taught_later`
- `author_credit`: `pavgerin/avgerinos8`

**Confirm the curriculum outline** (section list, per-section learning objectives, and prerequisite ledger) with the user before writing full lesson content — unless the user already approved or supplied the outline.

---

## Step 2 — Initialize `<NN>-<topic>.html` Scaffold

Copy [lessontemplate/sample.html](file:///C:/dev/Zone01Guides/lessontemplate/sample.html) to `<NN>-<topic>.html` at the repository root and update `<head>` / scripts:
1. Replace `[TOPIC]` and `[FILENAME]` in `<title>`, `<meta name="description">`, `<link rel="canonical">`, `og:*`, and `twitter:*` tags.
2. Add `<script type="application/ld+json">` (`LearningResource` schema — populate `teaches` and `hasPart` in Step 5 after generating slugs).
3. Verify `<link rel="stylesheet">` order: `static/style.css` → (optional `static/viz-style.css`) → `static/theme-<name>.css` → (optional `static/present.css`).
4. Verify `<script src>` order before the inline deck `<script>`:
   - `static/script.js`
   - `static/notify-progress.js` (if tracking/feedback is enabled)
   - `static/highlighter.js`
   - (optional) `static/vizJS/viz-common.js` + `static/vizJS/viz-<name>.js`
5. Ensure `<div class="title-slide">...</div>` is properly closed before the first section slide.

---

## Step 3 — Standard Deck & Section Anatomy

### Opening
- **Title slide** (`.title-slide` with `.title-badge`, `.kicker-line`, `<h1>`, `.lede`, and the `"ask an AI when stuck"` `.callout`).

### Numbered Sections (`1..TOTAL`)
Standard default order per numbered section (adapt only when justified):
1. **1 or more `addContent()` theory slides**:
   - Eyebrow: `<div class="eyebrow">Ενότητα N / TOTAL — Τίτλος Ενότητας</div>` immediately before `<h1>`. Repeat identical eyebrow on continuation slides of the same section.
   - Include concrete failure examples, trace tables for state, `Πότε το αναγνωρίζεις` callout, `Το αναγνωρίζεις;` callbacks, and at least one `Προσοχή / Συχνό λάθος` callout.
   - Code blocks use `<pre><code class="lang-...">` (HTML-escaped `&lt;&gt;&amp;`).
2. **`addQuiz([...])`** checkpoint(s).
3. **`addFillBlank([...])`** (targeting decisions, explicit `lang`, 2–4 blanks default).
4. **`addMatching([[...], [...]])`** (2 distinct sets where helpful).
5. **VSCode Challenge slide** (`<div class="eyebrow">VSCode Challenge — Κλείνοντας την Ενότητα N</div>`), with hints + solution inside `.spoiler` blocks.
6. **Mini-Glossary slide** (`<div class="eyebrow">Μίνι Γλωσσάρι — Ενότητα N / TOTAL</div>`), deliberately varying `.glossary-table`, `.glossary-strip`, and `.glossary-columns` across sections.

### Deck Tail
1. **Final Review slide** (`<div class="eyebrow">Τελική Επανάληψη — <Guide Title></div>`): summary table of what each section added + whole-guide decision framework.
2. **Cumulative `addQuiz([...])`**: strong default `12–30` questions spanning every section (or scaled proportionally for shorter guides), reworded stems (no duplicates!).
3. **Final `addMatching([[...], [...]])`**: 2 cross-section sets.
4. **Final Glossary slide** (`<div class="eyebrow">Τελικό Γλωσσάρι — <Guide Title></div>`): themed `.glossary-group` blocks mixing the 3 glossary layouts.
5. **Closing slide** (`<div class="eyebrow">Έφτασες στο τέλος</div>`):
   - `<h1>Ελπίζω να έμαθες κάτι νέο και να σου φάνηκε χρήσιμο.</h1>`
   - Short paragraph on transferable takeaways + honest-limits callout pointing to the next guide
   - `<div class="sources-list">` with 3–4 real links (`target="_blank" rel="noopener"`)
   - `<div id="final-score"></div>`
   - Author credit (`pavgerin/avgerinos8` in monospace, 14px, muted ink)
   - Optional `.feedback-box` (`#feedback-form`) if `notify-progress.js` is active.
6. **Single `initSlideDeck({ version, notifyUrl })` call** at the very end.

### Authoring Large Decks Safely
For long decks, write each section to temporary modular `.js` chunk files and splice them cleanly right before the unique marker `initSlideDeck({` via a small Python script (asserting the marker appears once before and after), deleting scratch files once verified.

---

## Step 4 — Verify

Run `verify_deck.py` and fix any errors or unintended warnings:
```powershell
python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html>
```
Also perform the manual prerequisite & promise audit from [verification-and-delivery.md](./verification-and-delivery.md).

---

## Step 5 — TOC, JSON-LD, Site Index & Sitemap

Follow [toc-and-site-index.md](./toc-and-site-index.md) to:
1. Run `content-toc-go` (`go run . ../<lesson.html>`) to inject `id="@slug"` and generate `<lesson>-toc.md`.
2. Paste entries into `#toc-list` and add hand-curated `<div class="toc-section">...</div>` dividers.
3. Update the page's JSON-LD `teaches` and `hasPart`.
4. Register the new lesson in root [index.html](file:///C:/dev/Zone01Guides/index.html) and [sitemap.xml](file:///C:/dev/Zone01Guides/sitemap.xml).
