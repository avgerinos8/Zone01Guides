# Verification & Delivery Protocol

Every lesson creation or edit MUST pass automated verification (`verify_deck.py`) and manual pedagogical checks before delivery.

---

## 1. Automated Verification (`verify_deck.py`)

Run from the repository root (`C:\dev\Zone01Guides`):

```powershell
# Standard guided lesson:
python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html>

# Non-standard deck (cheat sheet / workshop / exam checkpoint):
python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html> --nonstandard

# Compare structural slide counts against a pre-edit backup:
python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html> --baseline <backup.html>
```

### What `verify_deck.py` Checks
1. **HTML & engine scaffold**: `__initialHash`, error fallback script, `#progress-track`, `#slide-bg-layer`, `#deck`, `#nav-bar`, `#toc-list`, `static/style.css`, `static/script.js`, `static/highlighter.js`, single `initSlideDeck(...)`.
2. **JS syntax & runtime execution**: Extracts the inline content `<script>`, prepends stubs for `addContent` / `addQuiz` / `addFillBlank` / `addMatching` / `initSlideDeck`, runs `node --check`, and executes it in `node` to parse every slide object cleanly.
3. **Backtick parity & template interpolation leaks**: Odd backtick count or unescaped `${` outside code/strings fails immediately.
4. **Code block & highlighting hygiene**:
   - Flags unescaped raw `<` / `>` / `&&` inside `addContent()` `<pre><code>` blocks (ignoring allowed wrappers like `ln-*`).
   - Flags manual `<span class="tok-*">` spans as warnings (prefer `class="lang-*"`, reserve `tok-*` only for rare exceptions).
   - Verifies every `lang-*` / `q.lang` / `item.lang` is one of the 9 supported highlighter IDs (`go`, `js`, `html`, `css`, `bash`, `docker`, `yml`, `json`, `generic`).
   - Warns when `addFillBlank` omits `item.lang` (since `static/script.js` defaults omitted `lang` to `"go"`).
5. **Quiz invariants & quality**:
   - Plain text check on `q` and `options[]` (flags literal HTML tags).
   - Valid integer `correct` within `0..len(options)-1`.
   - Duplicate question stems deck-wide & duplicate options within a question.
   - `alsoCorrect` flagged for review.
   - Distractor word-count checks (correct option longest warning, missing 2–8 word longer distractor warning, 3+ longer distractors warning — skipping short `<= 3` word answers and `< 5` word option sets).
6. **Fill-in-the-blank & matching checks**:
   - Every `__id__` (matching `[a-zA-Z0-9]+`) matches `blanks[].id` and vice versa; flags underscores/hyphens in IDs or single-blank exercises.
   - Flags HTML tags in `addMatching` `term`/`def` when `opts.allowHTML` is not `true`.
7. **Greek terminology, banned phrases & grammar heuristics**:
   - Scans prose for `forced_terminology` (`συνάρτηση`, `διάσχιση`, `λούπα`, etc.) and all `banned_expressions_with_replacements`.
   - Flags likely enclitic double-accent omissions and masculine accusative `ένα <masculine noun>` heuristics as warnings for human review.
8. **Inline SVG & CSS checks**:
   - Every `<svg>` has `max-width` in `style`.
   - Zero hardcoded `#hex` colors inside `<svg>` or inline `style="..."`.
   - Duplicate DOM `id="..."` values (especially SVG `<defs>` IDs).
9. **Structure & baseline comparison**:
   - Presence of `#final-score` (in standard mode), sequential `HINT 1`..`HINT N` check inside `.spoiler-lock`, and structural count comparison against `--baseline`.

---

## 2. Manual Audit (What Automation Cannot Guarantee)

Verify manually before declaring a lesson finished:
1. **Prerequisite audit**: Every term in a quiz, matching game, or glossary was taught in prose earlier — no `forbidden_constructs` leaked into examples.
2. **Promise audit**: Every `"θα το δούμε σε επόμενη ενότητα"` forward reference is fulfilled later in the deck or explicitly deferred to a named future guide.
3. **Quiz semantic ambiguity**: Read every question's `options` + `explain` — ensure two options are never both defensibly right, and `explain` addresses why the most tempting distractor is wrong.
4. **Diverging worked examples & trace accuracy**: Confirm hand-traced examples and trace tables actually match execution on the stated inputs.
5. **Hint label vs. body**: Confirm `HINT 1` genuinely corresponds to hint 1 and doesn't spoil the full solution.

---

## 3. Delivery Summary

Report cleanly in your final message:
- Target file(s) modified or created + slide counts (`addContent`, `addQuiz`, `addFillBlank`, `addMatching`)
- `verify_deck.py` output (and `extract_toc` / `index.html` / `sitemap.xml` updates if applicable)
- Whether `initSlideDeck({ version })` was bumped (and why or why not)
- Any rare deliberate exceptions taken from strong defaults, plus any unrelated issues noticed elsewhere in the file (without silently altering them)
- For multi-fix review passes on an existing lesson: optionally include or save a concise **Πριν / Μετά** diff summary.
