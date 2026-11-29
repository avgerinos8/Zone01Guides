# Workflow: Editing, Fixing & Refactoring an Existing Lesson

Use this workflow when correcting typos, factual bugs, broken code snippets, quiz flaws, prose quality, or updating existing slides in a lesson.

---

## Step 1 — Targeted Inspection & Backup Baseline

- Locate the exact slide(s) or `add*()` call(s) to modify using search (`rg -n` / `Select-String`) rather than reading an entire 5,000+ line HTML file.
- If making multi-spot structural edits, save or track the pre-edit baseline (e.g. git `HEAD` or temporary scratch copy) so you can verify structural counts (`--baseline`) and optionally produce a **Πριν / Μετά** diff summary.

---

## Step 2 — Safe Editing Mechanics

- **Small targeted edits**: Use exact substring replacement (`edit_file`) or a Python script with `(label, exact_old, exact_new)` pairs that asserts `content.count(exact_old) == 1` before writing anything (abort on mismatch).
- **Positional edits** (e.g., "replace option 2 of question 4 in quiz 3"): parse `add*()` calls via paren/string/template-literal depth matching (matching `content-toc-go`) and apply edits from **last offset to first** so byte offsets stay valid.
- **Respect scope**: Do not silently rewrite unrelated sections. If you notice unrelated bugs elsewhere in the deck, report them clearly in your final message rather than modifying unrequested areas silently.

---

## Step 3 — `localStorage` & `version` Bump Policy

Decide intentionally whether `initSlideDeck({ version })` needs bumping:

| Type of Edit | Bump `version`? | Why |
| :--- | :---: | :--- |
| Prose typo, HTML formatting fix, `q.explain` clarification, code comment fix, adding `lang:` | **No** | Slide indices, option indices, and blank IDs did not shift; learners keep their progress. |
| Editing `addFillBlank` code/blank answer (without changing blank IDs or slide order) | **Usually No** | `addFillBlank` persists by string `blank.id`, not numeric index. |
| Adding, removing, or reordering slides before interactive slides | **Yes** | Shifts `slideIdx` (`storeKey = idx + "_" + qIdx`) for all following exercises. |
| Removing or reordering `options[]` in `addQuiz` or `pairs[]` in `addMatching` | **Yes** | Saved answers store numeric indices into `options[]` / `pairs[]`. (`renderMatching` won't crash out-of-bounds, but shifted indices corrupt meaning.) |

---

## Step 4 — Verify & Update Downstream Metadata

1. Run `verify_deck.py` (with `--baseline` if checking structural counts):
   ```powershell
   python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html>
   ```
2. **If headings changed, were added, or were removed**:
   - Re-run `content-toc-go` (`go run . ../<lesson.html>`), update `#toc-list` (remember: `extract_toc` never overwrites existing `id="@..."` attributes; remove orphaned `#toc-list` links if you deleted headings).
   - Sync the page's `<script type="application/ld+json">` (`teaches` / `hasPart`).
3. Update `<lastmod>` in [sitemap.xml](file:///C:/dev/Zone01Guides/sitemap.xml) when publishing meaningful updates.
4. For major review passes with multiple changes across a file, optionally provide a concise **Πριν / Μετά** list (or difflib markdown report) so the author can inspect each change quickly.
