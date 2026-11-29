# Interactive Elements: Quizzes, Fill-in-the-Blank, Matching, Spoilers & Feedback

Authoritative spec verified against [static/script.js](file:///C:/dev/Zone01Guides/static/script.js) and [static/notify-progress.js](file:///C:/dev/Zone01Guides/static/notify-progress.js).

---

## 1. `addQuiz(questionOrArray, opts?)`

Stacks 1 or more multiple-choice questions on a single slide (`storeKey`: `idx + "_" + qIdx`).

### Data Shape
```js
addQuiz([
  {
    q: "Plain text question only (NO HTML tags)",
    code: "func main() {\n  fmt.Println(1 < 2)\n}", // OPTIONAL plain text (do NOT escape < > &)
    lang: "go",                                      // OPTIONAL: go|js|html|css|bash|docker|yml|json|generic
    options: [
      "Correct answer (conventionally at index 0 in source)",
      "Plausible distractor matching length/tone",
      "Plausible distractor ~2-8 words longer encoding a real misconception",
      "Plausible distractor matching length/tone"
    ],
    correct: 0,
    explain: "Raw HTML <strong>supported here</strong> — explain why right is right AND why the tempting wrong one fails."
  }
], {
  label: "Έλεγχος — Ενότητα N",   // OPTIONAL header override (default: "Quiz Checkpoint")
  note: "Σύντομη οδηγία στα ελληνικά.", // OPTIONAL italic lede under header
  bg: "./images/...",               // OPTIONAL background opts
  overlayAlpha: 0.6
});
```

### Critical Rules
- **NO `opts.allowHTML` on `addQuiz`**: `q` and every string in `options[]` are rendered via `.textContent` — HTML tags render literally as `<br>`/`<code>`.
- **Code in questions**: Put snippets in `q.code` + `q.lang` (renders in `<pre class="quiz-code-block">` between `q` and `options`). Do NOT HTML-escape `< > &` in `q.code`.
- **`q.explain` IS HTML (`innerHTML`)**: `<br>`, `<code>`, `<strong>` work directly; escape non-tag `< > &` inside `explain`.
- **`correct: 0` convention**: `initSlideDeck` deterministically shuffles options via `shuffleSeed()` (and re-shuffles on reset). Writing the right answer at index `0` in source is the v2 convention (legacy files sometimes varied `correct` manually — either works technically as long as `0 <= correct < options.length`, though `correct: 0` is preferred for consistency and easy review).
- **Single defensible answer**: Avoid `q.alsoCorrect` (supported in `script.js` only as a last resort); rewrite ambiguous options instead.
- **No duplicate stems or duplicate options**: Never repeat an identical question stem across the deck (reword for final cumulative reviews).

### Distractor Quality & Length Rule (Strong Default)
- **Length trap defense**: Make sure the correct answer is **NOT** systematically the longest option.
  - Strong default: include **at least 1** (and at most 2) plausible wrong option(s) **2–8 words longer** than the correct option, extending it with a genuine misconception clause (not filler).
  - Skip this length check automatically when: the correct answer is `<= 3` words, all options are `< 5` words, or it's a mechanical output/value question.
  - In rare cases where forcing length harms clarity, prioritize clear, plausible distractors and note it.

---

## 2. `addFillBlank(itemOrArray, opts?)`

Stacks 1 or more code-completion exercises on one slide (`storeKey`: `idx + "_fb_" + itemIdx`).

### Data Shape
```js
addFillBlank([
  {
    code:
`for i := 0; i __cmp__ len(s); i++ {
    if s[i] __eq__ target {
        return i
    }
}`,
    blanks: [
      { id: "cmp", answer: "<" },
      { id: "eq", answer: "==" }
    ],
    explain: "HTML supported here: εξήγηση για κάθε κενό.",
    lang: "go" // ALWAYS specify explicitly!
  }
], { label: "Άσκηση — ...", note: "Συμπλήρωσε τα κενά." });
```

### Critical Rules
- **Blank syntax**: `__id__` where `id` matches `^[a-zA-Z0-9]+$` (alphanumeric only — `script.js` splits on `/__([a-zA-Z0-9]+)__/g`, so underscores or hyphens inside `id` will NOT parse!).
- **Every `__id__` must exist in `blanks[]` and vice versa**.
- **Do NOT HTML-escape `code`**: `Zone01Highlight(lang, parts[i])` / `createTextNode` handles raw code text safely. Write `<`, `>`, `&` literally.
- **ALWAYS set `item.lang` explicitly**: In `static/script.js` (`const lang = item.lang || "go"`), omitting `item.lang` silently highlights the snippet as **Go**. Always specify `"go"`, `"js"`, `"bash"`, `"html"`, `"css"`, `"docker"`, `"yml"`, `"json"`, or `"generic"`.
- **Target decisions, not trivial syntax**: Blank out boundary operators, seed values, index arithmetic, shrink/undo steps, channel directions — not `for`/`if`/`return` already taught long ago.
- **2–4 blanks per item** (strong default): `script.js` disables the hint button (`[Time to Guess]`) when `blanks.length <= 1`. Only use 1 blank if genuinely isolated and necessary.
- **Grading & persistence**: Case-insensitive trimmed exact match. Score = `100` (all right, 0 hints), `50` (all right, >=1 hint revealed), `0` (any wrong). Keyed by blank `id` string (safe against reordering).

---

## 3. `addMatching(setsOrPairs, opts?)`

Click-to-match pairs game (`storeKey`: `idx + "_match_" + setIdx`).

### Data Shape
```js
addMatching([
  [ // Set 1 (e.g. Concept -> Definition)
    { term: "Stack", def: "LIFO: τελευταίο μπαίνει, πρώτο βγαίνει" },
    { term: "Queue", def: "FIFO: πρώτο μπαίνει, πρώτο βγαίνει" }
  ],
  [ // Set 2 (e.g. Problem signal -> Structure)
    { term: "Αντιστοίχιση <code>()</code>", def: "Stack" }
  ]
], {
  label: "Ταίριασμα Εννοιών",
  note: "Επίλεξε όρο αριστερά και ορισμό δεξιά.",
  allowHTML: true // OPTIONAL: addMatching ONLY! Applies to ALL sets in this call
});
```

### Critical Rules
- **1 to 3 independent sets**: Pass `[{term, def}, ...]` for 1 set, or `[[...], [...]]` for 2–3 stacked sets (each gets automatic `Set N / M` label and independent scoring).
- **`opts.allowHTML` (ONLY here)**: Defaults to `false` (`textContent`). Set `allowHTML: true` only when `term` or `def` genuinely needs `<br>`, `<code>`, or `<pre><code class="lang-...">...</code></pre>` (auto-highlighted by `highlighter.js` — prefer that over manual `tok-*` spans!). Remember to escape non-tag `< > &` when `allowHTML: true`.
- **Distinct sets**: When stacking 2 sets, test genuinely different groupings (`concept -> definition`, `problem signal -> technique`, `technique -> cost`, `symptom -> cause`), not reworded duplicates.
- **Mobile layout**: Columns stay side-by-side even `<=900px` automatically — keep terms and definitions concise.

---

## 4. `.spoiler` & `VSCode Challenge` Slides

### Drag-to-Reveal Spoiler
Unlocks ONLY on horizontal drag past ~40% width (click/tap does nothing; wired automatically by `decorateSpoilers()`):
```html
<div class="spoiler">
  <div class="spoiler-lock"><span>HINT 1 — Drag to reveal →</span></div>
  <p>Κείμενο ή επεξήγηση...</p>
</div>
```
Or wrapping code (prefer `class="lang-..."` inside `<pre><code>`):
```html
<div class="spoiler">
  <div class="spoiler-lock"><span>Λύση — Drag to reveal →</span></div>
  <pre><code class="lang-go">// Complete solution
...</code></pre>
</div>
```
*(Known limitation: spoiler reveal state resets on page reload — do not try to work around this.)*

### Standard VSCode Challenge Anatomy
- Eyebrow: `<div class="eyebrow">VSCode Challenge — Κλείνοντας την Ενότητα N</div>` *(triggers `.dot-dim` diamond grouping automatically!)*
- `<h2>Η αποστολή</h2>` + problem statement (do NOT leak exact function signature/parameter names) + concrete input and expected answer for self-checking.
- Optional `<div class="callout">` warning about the trap the learner is about to hit.
- 1–3 hint spoilers (`HINT 1 — Drag to reveal →`, `HINT 2 — ...`, separated by `<br>`) — **verify sequential numbering matches contents**.
- `<h2>Λύση</h2>` + `<p>Δοκίμασέ το πρώτα μόνος σου. Σύρε παρακάτω μόνο όταν έχεις κολλήσει ή θέλεις να συγκρίνεις.</p>` + final `.spoiler` with complete solution.
- `<div class="callout good">...</div>` summarizing what the exercise taught + optional extension ideas (`Αν θες να πας παρακάτω`).
- Keep difficulty accessible (prefer extending a lesson example by 1 rule over inventing an unrelated hard puzzle).

---

## 5. Feedback Form (`static/notify-progress.js`)

Placed on the closing slide when `static/notify-progress.js` is loaded and `notifyUrl` is configured in `initSlideDeck`:
```html
<div class="feedback-box">
  <span class="tag">Feedback</span>
  <p>Πες μου προαιρετικά τη γνώμη σου για το guide...</p>
  <form id="feedback-form" class="feedback-form">
    <input type="text" id="feedback-username" class="feedback-input" placeholder="Το όνομά σου (προαιρετικό)" autocomplete="off" maxlength="120">
    <textarea id="feedback-text" class="feedback-textarea" placeholder="Τα σχόλιά σου..." rows="4" maxlength="24000"></textarea>
    <button type="submit" id="feedback-submit-btn" class="nav-btn feedback-submit-btn">Αποστολή feedback</button>
    <div id="feedback-status" class="feedback-status"></div>
  </form>
</div>
```

---

## 6. Impact on `localStorage` When Adding/Removing/Reordering Interactive Elements

- `script.js` persists quiz & matching answers by **array index** and `storeKey` = `<slideIdx>_<itemIdx>`.
- **Safe without `version` bump**: fixing typos in `q`, `explain`, `note`, or `blanks` hints/explanations without changing indices or slide order.
- **Requires `version` bump in `initSlideDeck({ version })`**:
  - Adding/removing/reordering **slides** before any interactive slide (shifts `slideIdx`!).
  - Reordering/removing options in `addQuiz` or pairs in `addMatching` on a published guide (note: `renderMatching` filters out-of-bounds indices so it won't crash, but shifted indices still match the wrong pairs unless `version` is bumped!).
