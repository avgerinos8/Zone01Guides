# Workflow: Adding a New Chapter / Section to an Existing Lesson

Use this workflow when inserting a new chapter (`Ενότητα`) into an existing guide or appending a new section before the final review.

---

## Step 1 — Inspect the Target Lesson First

Before writing any content, inspect the target `.html` file to learn:
1. **Section numbering & `TOTAL`**: Check existing `<div class="eyebrow">Ενότητα N / TOTAL — ...</div>` tags.
2. **Existing prerequisite ledger**: What has already been taught up to the insertion point? What must NOT be assumed yet?
3. **Promised hand-offs**: Did an earlier section promise something ("θα το δούμε σε επόμενη ενότητα") that this chapter should fulfill or re-route?
4. **Theme, language, and deck conventions**: Which `theme-*.css` is loaded (dark-mode tones)? What is the current `initSlideDeck({ version })`? Does it use `notify-progress.js` and JSON-LD `LearningResource`?

Confirm the new section outline with the user if the scope is non-trivial or not yet specified.

---

## Step 2 — Check Renumbering & `localStorage` Version Impact

1. **Eyebrow `TOTAL` update**: Adding a numbered section changes `TOTAL` (e.g., `8` → `9`). Update every `Ενότητα K / OLD_TOTAL` eyebrow across the file to `NEW_TOTAL` (and increment `K` for any section *after* the insertion point!).
2. **`localStorage` shift check**:
   - `static/script.js` stores quiz/fillblank/matching answers keyed by runtime **slide index** (`idx`).
   - If you insert slides **before** existing interactive slides (including before the final cumulative quiz/matching!), all subsequent `storeKey` indices shift.
   - **Rule**: On a published guide, **bump `version` in `initSlideDeck({ version })`** whenever inserting slides before existing interactive slides (or clearly confirm with the user if they prefer preserving/resetting progress).

---

## Step 3 — Write the New Chapter

Follow [pedagogy-and-greek-style.md](./pedagogy-and-greek-style.md) and [interactive-elements.md](./interactive-elements.md):
- Open every content slide of the chapter with the exact same `<div class="eyebrow">Ενότητα N / NEW_TOTAL — Τίτλος</div>` immediately before `<h1>`.
- Use `<pre><code class="lang-...">` (HTML-escaped `&lt;&gt;&amp;`), explicit `lang` on `addFillBlank` & `addQuiz` `q.code`, and `correct: 0` (or valid index) in quizzes.
- Standard chapter tail: `addQuiz` → `addFillBlank` → `addMatching` → VSCode Challenge (`.spoiler`) → Mini-Glossary (using a different glossary layout than neighboring sections).
- Also check whether the **deck tail** (`Τελική Επανάληψη`, cumulative `addQuiz`, final `addMatching`, final glossary) should add entries/questions covering the new chapter!
- **Never** leave duplicate quiz question stems anywhere in the deck.

### Safe Insertion Method
For large HTML files, write the new chapter to a temporary `.js` file and splice it via a Python script matching a unique anchor line (asserting the anchor occurs exactly once), then delete the temporary script.

---

## Step 4 — Verify, Re-Extract TOC & Update Metadata

1. Run verification with baseline comparison to prove no existing slides were accidentally dropped:
   ```powershell
   python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html> --baseline <backup.html>
   ```
2. Re-run `content-toc-go` (`extract_toc` is idempotent — existing `id="@..."` attributes are preserved untouched; only new headings receive slugs):
   ```powershell
   cd content-toc-go
   go run . ../<lesson.html>
   ```
3. Update `<div id="toc-list">` (preserving/updating `.toc-section` dividers in document order).
4. Update the page's JSON-LD `teaches` & `hasPart` if present, and bump `<lastmod>` in [sitemap.xml](file:///C:/dev/Zone01Guides/sitemap.xml).
