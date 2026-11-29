# Zone01Guides — Agent Instructions

Static HTML/CSS/JS interactive slide-deck guides for **Zone01 Athens** (`https://guides01.devs.surf/`). Zero build step; GitHub Pages serves the repository root directly.

## 1. Source of Truth Hierarchy

1. **Live engine (`static/`)** — authoritative runtime behavior:
   - `static/script.js` (slide deck engine: `addContent`, `addQuiz`, `addFillBlank`, `addMatching`, `initSlideDeck`)
   - `static/highlighter.js` (automatic `class="lang-*"` & `window.Zone01Highlight` syntax highlighter)
   - `static/style.css` (core layout, `--tone-*`/`--syn-*` tokens, interactive & glossary classes)
   - `static/viz-style.css` & `static/vizJS/viz-common.js` (`VizWaitFor` + shared `.vz-*` visualizer primitives)
   - `static/notify-progress.js` (progress notifications + `#feedback-form` handler)
   - `static/theme-*.css` (palette overrides) & `static/present.css` (optional projector overlay)
2. **Local skill (`.agents/skills/zone01-guides/`)** — structured, task-indexed instructions and `scripts/verify_deck.py`. **Always read `SKILL.md` and the specific `references/*.md` files for your task before editing.**
3. **Original template & specs (`lessontemplate/`)** — preserved original archive:
   - Use `lessontemplate/sample.html` as the HTML scaffold for new standard lessons.
   - Ignore stale duplicate engine copies inside `lessontemplate/` (`script.js`, `style.css`, `highlighter.js`, `viz-common.js`, `viz-sliding-window.js`, `viz-style.css`); always target `static/`.
   - **NEVER use `lessontemplate/_docs/template-inline-figures_specific-dontUse.json`** (use `.agents/skills/zone01-guides/references/inline-figures.md` / `_docs/template-inline-figures-updated.json`).

## 2. Hard Invariants vs. Flexible Guidelines

### Hard Technical Invariants (Never Break)
- **Template literal safety**: `addContent(\`...\`)` and `addFillBlank` code strings live inside JS backtick literals — **NEVER** emit an unescaped raw `` ` `` or `${` inside slide content.
- **HTML escaping in code blocks**: Inside `addContent()` `<pre><code>...</code></pre>`, escape `<`, `>`, `&` as `&lt;`, `&gt;`, `&amp;` (especially bash placeholders like `&lt;name&gt;`). Inside `addQuiz` `q.code` and `addFillBlank` `code`, do NOT HTML-escape (plain JS strings).
- **Automatic syntax highlighting**: ALWAYS use `<pre><code class="lang-go|js|html|css|bash|docker|yml|json|generic">...</code></pre>` in `addContent()` and explicit `lang: "..."` in `addQuiz` / `addFillBlank` (note: `addFillBlank` defaults omitted `lang` to `"go"` in `static/script.js`). Use manual `<span class="tok-*">` spans **only in rare exceptions** where automatic highlighting cannot express a snippet.
- **`allowHTML` scope**: `addQuiz` `q` and `options[]` are **ALWAYS plain text** (`allowHTML` does NOT exist for `addQuiz`; put code in `q.code` + `q.lang`; `q.explain` is always HTML). `opts.allowHTML` exists **ONLY** on `addMatching`.
- **Single `initSlideDeck`**: Exactly one `initSlideDeck({...})` call at the very end of the inline `<script>`.
- **Immutability for new visualizations**: NEVER edit `static/script.js`, `static/style.css`, `static/highlighter.js`, `static/vizJS/viz-common.js`, existing `static/vizJS/viz-*.js` files, or existing CSS classes in `static/viz-style.css`. New visualizers go in a new `static/vizJS/viz-<name>.js` using `VizWaitFor(...)`, with any extra CSS **appended** to `static/viz-style.css` under a unique prefix or `#<name>-viz` scope.
- **No hardcoded hex in figures or new visualizations**: Derive all colors from CSS custom properties (`--tone-1..5`, `--tone-N-rgb`, `--tone-text`, `--accent`, `--correct`, `--wrong`, `currentColor`).
- **Never solve student exercises openly**: Full solutions belong inside drag-to-reveal `.spoiler` blocks.

### Flexible Editorial / Pedagogical Guidelines (Strong Defaults)
- Follow the `detailed-lesson-generator-instructions.json` standards (Greek prose / English code comments, banned-expression checks, Greek grammar checks, per-section `addQuiz` + `addFillBlank` + `addMatching` + VSCode Challenge + mini-glossary, `correct: 0` source convention with one ~2–8 word longer plausible distractor, prerequisite & promise discipline).
- In **rare, justified cases** (short topics, workshops, cheat sheets, exam checkpoints, or when strict counts hurt clarity), you may adapt section counts, exercise counts, or distractor rules — **state any deliberate deviation explicitly** in your summary.

## 3. Task Routing Index (Read Before Acting)

Always start from [.agents/skills/zone01-guides/SKILL.md](file:///C:/dev/Zone01Guides/.agents/skills/zone01-guides/SKILL.md) and read ONLY the references mapped to your task:

| Task | References to Read |
| :--- | :--- |
| **Create a full new lesson** | `new-lesson-workflow.md`, `deck-architecture-and-api.md`, `pedagogy-and-greek-style.md`, `interactive-elements.md`, `toc-and-site-index.md`, `verification-and-delivery.md` |
| **Add a new chapter / section to an existing lesson** | `new-chapter-workflow.md`, `pedagogy-and-greek-style.md`, `interactive-elements.md`, `toc-and-site-index.md`, `verification-and-delivery.md` |
| **Edit or fix an existing lesson** | `edit-lesson-workflow.md`, `verification-and-delivery.md` (+ `pedagogy-and-greek-style.md` or `interactive-elements.md` as needed) |
| **Add an inline figure (SVG or stacked CSS)** | `inline-figures.md` |
| **Add an interactive visualization** | `visualizations.md` |
| **Add / remove / edit quizzes, fill-blanks, matching, spoilers, feedback** | `interactive-elements.md`, `edit-lesson-workflow.md` |
| **Update TOC, `#@slug` deep-links, JSON-LD, `index.html`, `sitemap.xml`** | `toc-and-site-index.md` |
| **Themes (`theme-*.css`), slide backgrounds (`opts.bg`), projector mode** | `themes-and-backgrounds.md` |
| **Cheat sheets, workshops, exam checkpoints (non-standard decks)** | `non-standard-decks.md`, `deck-architecture-and-api.md` |

## 4. Verification & TOC Commands

Run after creating or modifying any lesson HTML file:

```powershell
python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html>
```

To regenerate `@slug` anchors and the `#toc-list` snippet:

```powershell
cd content-toc-go
go run . ../<lesson.html>
```
