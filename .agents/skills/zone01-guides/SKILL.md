---
name: zone01-guides
description: >-
  Author, extend, edit, visualize, index, and verify interactive HTML slide-deck
  guides in Zone01Guides. Use this skill for any task involving Zone01Guides
  lessons: writing a full new lesson, adding a chapter or section, adding inline
  SVG or CSS figures, adding step-by-step visualizations, fixing or refactoring
  an existing lesson, adding/removing/editing quizzes, fill-in-the-blank,
  matching games, spoilers, or feedback forms, updating TOC/@slug links, SEO
  JSON-LD, root index.html, sitemap.xml, or configuring themes and slide
  backgrounds.
---

# Zone01Guides Authoring & Maintenance Skill

This skill is the structured operational manual for **Zone01Guides** (`https://guides01.devs.surf/`).
It consolidates and reconciles the specifications in `lessontemplate/` against the **actual live runtime engine** in `static/`.

> **Truth Rule**: Whenever older files in `lessontemplate/` disagree with `static/`, the live engine (`static/script.js`, `static/style.css`, `static/viz-style.css`, `static/highlighter.js`, `static/vizJS/viz-common.js`, `static/notify-progress.js`) wins. Never use `lessontemplate/_docs/template-inline-figures_specific-dontUse.json`, and ignore stale `script.js`/`style.css`/`highlighter.js`/`viz-*` copies inside `lessontemplate/`.

---

## Task Routing Index (Read ONLY What Your Task Needs)

| If you are asked to... | Read these files (in order) |
| :--- | :--- |
| **1. Write a new full lesson** | [new-lesson-workflow.md](./references/new-lesson-workflow.md) → [deck-architecture-and-api.md](./references/deck-architecture-and-api.md) → [pedagogy-and-greek-style.md](./references/pedagogy-and-greek-style.md) → [interactive-elements.md](./references/interactive-elements.md) → [toc-and-site-index.md](./references/toc-and-site-index.md) → [verification-and-delivery.md](./references/verification-and-delivery.md) |
| **2. Add a new chapter / section to an existing lesson** | [new-chapter-workflow.md](./references/new-chapter-workflow.md) → [pedagogy-and-greek-style.md](./references/pedagogy-and-greek-style.md) → [interactive-elements.md](./references/interactive-elements.md) → [toc-and-site-index.md](./references/toc-and-site-index.md) → [verification-and-delivery.md](./references/verification-and-delivery.md) |
| **3. Fix, update, or refactor an existing lesson** | [edit-lesson-workflow.md](./references/edit-lesson-workflow.md) → [verification-and-delivery.md](./references/verification-and-delivery.md) *(also read [pedagogy-and-greek-style.md](./references/pedagogy-and-greek-style.md) if changing prose, or [interactive-elements.md](./references/interactive-elements.md) if changing exercises)* |
| **4. Add an inline figure / diagram (SVG or CSS blocks)** | [inline-figures.md](./references/inline-figures.md) *(uses updated v4 spec only; never `dontUse`)* |
| **5. Add a step-by-step interactive visualization** | [visualizations.md](./references/visualizations.md) *(CRITICAL: never touch existing JS or existing CSS classes)* |
| **6. Add / remove / edit quizzes, fill-blanks, matching, spoilers, or feedback** | [interactive-elements.md](./references/interactive-elements.md) + [edit-lesson-workflow.md](./references/edit-lesson-workflow.md) *(for `localStorage` & version bump rules)* |
| **7. Update TOC (`#@slug`, `#toc-list`), JSON-LD, root `index.html`, `sitemap.xml`** | [toc-and-site-index.md](./references/toc-and-site-index.md) |
| **8. Create/swap themes (`theme-*.css`), slide backgrounds (`opts.bg`), projector mode** | [themes-and-backgrounds.md](./references/themes-and-backgrounds.md) |
| **9. Write a cheat sheet, workshop, or exam checkpoint** | [non-standard-decks.md](./references/non-standard-decks.md) → [deck-architecture-and-api.md](./references/deck-architecture-and-api.md) |

---

## Core Invariants (Always Apply Regardless of Task)

### Hard Technical Rules (Never Break)
1. **Backtick & interpolation safety**: `addContent(\`...\`)` and `addFillBlank` template literals break silently on unescaped raw backticks (`` ` ``) or `${`. Use `<code>...</code>` in prose and escape backslashes in ASCII art (`\\\\`).
2. **Automatic syntax highlighting**:
   - In `addContent()`, ALWAYS use `<pre><code class="lang-<id>">...</code></pre>` (supported: `go`, `js`, `html`, `css`, `bash`, `docker`, `yml`, `json`, `generic`). `static/highlighter.js` colors it automatically.
   - Inside `addContent()` `<pre><code>`, HTML-escape `<`, `>`, `&` as `&lt;`, `&gt;`, `&amp;` (especially bash `<placeholder>` tokens!).
   - In `addQuiz()` (`q.code`) and `addFillBlank()` (`code`), pass raw plain code (NO HTML escaping) and set `lang: "..."` explicitly (`addFillBlank` defaults omitted `lang` to `"go"` in `static/script.js`).
   - Manual `<span class="tok-kw|tok-type|tok-str|tok-com|tok-num|tok-func">` spans are reserved **ONLY for rare exceptions** where automatic highlighting cannot express something.
3. **`allowHTML` rule**: `addQuiz` does **NOT** have `opts.allowHTML` (`q` and `options[]` are always plain text; `q.code`+`q.lang` holds code; `q.explain` is HTML). Only `addMatching` supports `opts.allowHTML: true`.
4. **Visualization isolation**: When adding a visualization, **NEVER** edit `static/script.js`, `static/style.css`, `static/highlighter.js`, `static/vizJS/viz-common.js`, existing `viz-*.js` files, or existing CSS classes in `static/viz-style.css`. Put logic in a new `static/vizJS/viz-<name>.js` wrapped in `VizWaitFor(...)`, and append any new CSS at the end of `static/viz-style.css` using a unique prefix or `#<name>-viz` scope.
5. **No hardcoded hex in figures or new visualizations**: Use CSS custom properties (`--tone-1..5`, `--tone-N-rgb`, `--tone-text`, `--accent`, `--correct`, `--wrong`, `currentColor`).
6. **Single `initSlideDeck({...})`**: Call once at the very end of the bottom inline `<script>`.
7. **Language split**: Prose and UI instructions in **Greek**; code comments in **English**. Engine chrome (`Check`, `CORRECT!`, `Reset this quiz`, `Score: N%`) is controlled by `static/script.js` — never hand-write score badges or TOC markup (`#toc-list` is populated via `content-toc-go` + curation).
8. **Never solve student exercises in the open**: Keep assignment/challenge solutions inside drag-to-reveal `.spoiler` blocks.

### Flexible Editorial / Pedagogical Rules (Strong Defaults)
The pedagogical and exercise-writing specs (e.g., 8-section anatomy, per-section quiz + fillblank + matching + VSCode challenge + mini-glossary, `correct: 0` source convention, 2–8 word distractor length band, 12–30 final quiz questions, 2–4 fill-blanks) are **strong defaults**, not blind dogma. If a rare case genuinely benefits from adapting a rule (e.g., short topic, workshop, single critical blank, non-standard deck), you may adapt it — **and explicitly note the deviation and reason** in your summary.

---

## Verification Helper

Before finishing any HTML lesson edit or creation, run:

```powershell
python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html>
```

See [verification-and-delivery.md](./references/verification-and-delivery.md) for flags (`--baseline`, `--nonstandard`) and manual checklist items.
