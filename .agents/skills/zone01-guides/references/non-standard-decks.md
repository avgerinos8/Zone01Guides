# Non-Standard Decks: Cheat Sheets, Workshops & Exam Checkpoints

The repo includes guides that intentionally deviate from the strict 8-section `Ενότητα N / TOTAL` course pattern (e.g., [bash-cheat-sheet.html](file:///C:/dev/Zone01Guides/bash-cheat-sheet.html), [piscine_Go-Exam-Checkpoint.html](file:///C:/dev/Zone01Guides/piscine_Go-Exam-Checkpoint.html), [go-reloaded-workshop.html](file:///C:/dev/Zone01Guides/go-reloaded-workshop.html), [welcome-to-main-curriculum.html](file:///C:/dev/Zone01Guides/welcome-to-main-curriculum.html), [sudoku-piscine9.html](file:///C:/dev/Zone01Guides/sudoku-piscine9.html)).

---

## What Remains Mandatory
- All **hard technical invariants** from [SKILL.md](../SKILL.md):
  - Zero raw backticks / `${` inside template literals
  - `<pre><code class="lang-...">` automatic syntax highlighting + HTML-escaped `&lt;&gt;&amp;`
  - `addQuiz` plain text `q`/`options` (no `allowHTML`), valid `correct` index
  - Valid `addFillBlank` `__id__` ↔ `blanks[]` sync + explicit `item.lang`
  - No hardcoded hex in inline figures or new visualizations; zero edits to existing JS / existing CSS classes
  - Greek prose / English code comments & forced/banned terminology standards
  - Single `initSlideDeck({ version })` at the end
- Run `verify_deck.py <file.html> --nonstandard` to run technical checks without failing on missing standard-course sections.

---

## What May Be Adapted
- **Section structure**: Cheat sheets may organize slides by tool/topic without per-section `addQuiz` + `addFillBlank` + `addMatching` + `VSCode Challenge` + mini-glossary tails.
- **Eyebrows**: Non-numbered slides (`Quick Reference`, `Checkpoint`, `Workshop`) do not need `Ενότητα N / TOTAL` — `extract_toc` falls back cleanly to placing `id="@slug"` directly on `<h1>` (use `-mode=1`..`-mode=3`, not `-mode=0`).
- **Notifications (`notify-progress.js` / `notifyUrl`)**: Optional for pure reference sheets or standalone utilities without exercises/tracking.
- **Cumulative quiz & `#final-score`**: Include `#final-score` if the deck has scored exercises; omit if it has zero interactive exercises.
- **Projector mode**: Workshops designed for live delivery can load `static/present.css` last in `<head>`.
