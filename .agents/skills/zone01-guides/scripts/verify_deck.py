#!/usr/bin/env python3
"""
verify_deck.py — Automated verification for Zone01Guides HTML slide decks.

Usage:
  python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html>
  python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html> --nonstandard
  python .agents/skills/zone01-guides/scripts/verify_deck.py <lesson.html> --baseline <old.html>
"""

import argparse
import html as html_lib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter

SUPPORTED_LANGS = {
    "go", "js", "html", "css", "bash", "docker", "yml", "json", "generic"
}

FORCED_TERMINOLOGY = [
    (r"\bσυνάρτηση(?:ς|ν)?\b|\bσυναρτήσεις\b|\bσυναρτήσεων\b|\bσυναρτησιακ(?:ός|ή|ό|οί|ές|ά)\b",
     "Use 'function' instead of 'συνάρτηση / συναρτησιακός'"),
    (r"\bδιάσχισ(?:η|ης|εις|εων)\b|\bδιασχίζ(?:ω|εις|ει|ουμε|ετε|ουν|οντας)\b",
     "Use 'iteration / κάνω iterate / traversal' instead of 'διάσχιση / διασχίζω'"),
    (r"\bλούπ(?:α|ας|ες|ων)\b",
     "Use 'loop' instead of 'λούπα'"),
]

BANNED_EXPRESSIONS = [
    (r"\bμισεύ(?:ει|ουν|οντας)\b", "υποδιπλασιάζει / κόβει στη μέση"),
    (r"\bξεστοιβάζ(?:ει|εται|ουν|ονται)\b", "αφαιρεί από τη στοίβα / ολοκληρώνονται με την αντίστροφη σειρά"),
    (r"\bδιπλογράφεται\b", "καταγράφεται δύο φορές"),
    (r"\bδιπλομετρά(?:ει|νε)\b", "μετράει δύο φορές"),
    (r"\b(?:ξε)?μαρκάρ(?:ω|εις|ει|ουμε|ουν)\b|\bμαρκάρισμα\b", "σημειώνω / αναιρώ τη σήμανση"),
    (r"\bδωρεάν\b", "χωρίς επιπλέον δουλειά / έχει το δικό του κόστος"),
    (r"\bεκρήγνυται\b", "μεγαλώνει ανεξέλεγκτα / πολλαπλασιάζεται"),
    (r"\bαγγίζ(?:ει|ουν)\b|\bπρωτοαγγίξει\b", "περνάει από / επεξεργάζεται / φτάσει για πρώτη φορά"),
    (r"\bβούτηξε βαθιά\b", "προχώρησε όσο πιο βαθιά μπορούσε"),
    (r"\bτο πρόγραμμα πεθαίνει\b", "το πρόγραμμα τερματίζει βίαια"),
    (r"\bσκάει\b|\bθα σκάσει\b", "καταρρέει / θα προκαλέσει panic"),
    (r"\bθα παγώσει\b", "θα μείνει απασχολημένος"),
    (r"\bυφαίνει\b", "ενώνει"),
    (r"\bφουσκώνει την ουρά\b", "μεγαλώνει άσκοπα την ουρά"),
    (r"\bδεν σπάει θορυβωδώς\b", "δεν αποτυγχάνει με εμφανή τρόπο"),
    (r"\bκαταρρίπτει\b", "συρρικνώνει"),
    (r"\bταξιδεύει προς τα πάνω\b", "μεταδίδεται προς τα πάνω"),
    (r"\bδικαιώνει το όνομά του\b", "φαίνεται γιατί ονομάζεται έτσι"),
    (r"\bμολύνει\b", "μεταφέρεται"),
    (r"\bξεδιπλώνεται πίσω\b", "επιστρέφει πίσω"),
    (r"\bκολλητά\b", "δίπλα-δίπλα"),
    (r"\bμέχρι αύριο\b", "θα χρειαζόταν ώρες"),
    (r"\bμαγικός αριθμός\b", "αυθαίρετο σύμβολο / δεν προκύπτει από πουθενά"),
    (r"\bσπάει (?:χαζά|έξυπνα)\b", "χωρίζει με τον απλούστερο / με έξυπνο τρόπο"),
    (r"\bθα καθίσει δίπλα\b|\bθα ακουμπούσε\b", "θα βρεθεί δίπλα / θα βρισκόταν δίπλα"),
    (r"\bέχει κλειδώσει\b", "έχει μπει στη θέση του"),
    (r"\bκόλπο\b", "τέχνασμα / τεχνική / ιδέα"),
    (r"\bζουν όλοι οι\b", "σε αυτή την κατηγορία ανήκουν όλοι οι"),
    (r"\bμοιάζει με ζαβολιά\b", "μοιάζει με τέχνασμα"),
    (r"\bακούγεται σαν απάτη\b", "ακούγεται σαν να κλέβεις"),
    (r"\bλάθη που θα σε φάνε\b", "λάθη που κάνουν σχεδόν όλοι"),
    (r"\bεφιάλτης με λούπες\b", "με λούπες γίνεται πολύ δύσκολο"),
    (r"\bμέχρι να ησυχάσουν\b", "μέχρι να μη χρειάζεται καμία αλλαγή"),
    (r"\bπιάνει τις περιπτώσεις\b", "καλύπτει τις περιπτώσεις"),
    (r"\brabbit hole\b", "θέμα για να ασχοληθείς μόνος σου"),
]

GRAMMAR_HEURISTICS = [
    (r"\b(Μετάφρασε|Δοκίμασε|Πρόσεξε|Σκέψου|Κοίταξε|Άνοιξε|Διάβασε|Έλεγξε)\s+(το|τον|την|τα|τους|τις)\b(?!\s+[α-ωάέήίόύώA-Za-z0-9_])",
     "Possible missing enclitic double accent on imperative + clitic pronoun (e.g. 'Δοκίμασέ το')"),
    (r"\bένα\s+λαβύρινθο\b", "Masculine accusative takes 'έναν λαβύρινθο'"),
    (r"\bπόσα\s+\S+\s+υπάρχει\b", "Check plural agreement ('πόσα X υπάρχουν')"),
]

ALLOWED_INNER_CODE_TAG_RE = re.compile(
    r"</?(?:span(?:\s+class=[\"'](?:ln-[^\"']+|tok-[^\"']+|cm)[\"'])?|b|strong|em|i|u|mark)\s*/?>",
    re.IGNORECASE,
)


def extract_deck_script(html_text: str):
    """Find the inline <script> containing slide authoring calls / initSlideDeck."""
    script_re = re.compile(r"<script(?P<attrs>[^>]*)>(?P<body>[\s\S]*?)</script>", re.IGNORECASE)
    candidates = []
    for m in script_re.finditer(html_text):
        attrs = m.group("attrs")
        if re.search(r"\bsrc\s*=", attrs, re.IGNORECASE):
            continue
        if re.search(r"\btype\s*=\s*[\"']application/ld\+json[\"']", attrs, re.IGNORECASE):
            continue
        body = m.group("body")
        if "initSlideDeck" in body or "addContent" in body:
            candidates.append(body)
    if not candidates:
        return None
    return candidates[-1]


def count_top_level_calls_and_backticks(js_src: str):
    """Scan JS cleanly skipping comments, quotes, and template literals."""
    i = 0
    n = len(js_src)
    unclosed_template = False
    raw_backtick_count = 0
    in_line_comment = False
    in_block_comment = False
    quote = None
    in_template = False
    brace_depth_stack = []

    while i < n:
        c = js_src[i]
        nxt = js_src[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if c == "\n":
                in_line_comment = False
            i += 1
            continue

        if in_block_comment:
            if c == "*" and nxt == "/":
                in_block_comment = False
                i += 2
            else:
                i += 1
            continue

        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue

        if in_template:
            if c == "\\":
                i += 2
                continue
            if c == "`":
                raw_backtick_count += 1
                in_template = False
                i += 1
                continue
            if c == "$" and nxt == "{":
                brace_depth_stack.append(1)
                in_template = False
                i += 2
                continue
            i += 1
            continue

        if c == "/" and nxt == "/":
            in_line_comment = True
            i += 2
            continue
        if c == "/" and nxt == "*":
            in_block_comment = True
            i += 2
            continue
        if c in ("'", '"'):
            quote = c
            i += 1
            continue
        if c == "`":
            raw_backtick_count += 1
            in_template = True
            i += 1
            continue

        if brace_depth_stack:
            if c == "{":
                brace_depth_stack[-1] += 1
            elif c == "}":
                brace_depth_stack[-1] -= 1
                if brace_depth_stack[-1] == 0:
                    brace_depth_stack.pop()
                    in_template = True
        i += 1

    if in_template or brace_depth_stack:
        unclosed_template = True

    return {
        "backticks": raw_backtick_count,
        "unclosed_template": unclosed_template,
    }


def run_node_extract(script_body: str):
    """Syntax-check and execute the inline deck script in Node to extract slides JSON."""
    harness = (
        "const __slides = [];\n"
        "let __initConfig = null;\n"
        "let __initCalls = 0;\n"
        "function addContent(html, opts) { __slides.push({ type: 'content', html: String(html), opts: opts || {} }); }\n"
        "function addQuiz(qOrArray, opts) { __slides.push({ type: 'quiz', data: Array.isArray(qOrArray) ? qOrArray : [qOrArray], opts: opts || {} }); }\n"
        "function addFillBlank(itemOrArray, opts) { __slides.push({ type: 'fillblank', data: Array.isArray(itemOrArray) ? itemOrArray : [itemOrArray], opts: opts || {} }); }\n"
        "function addMatching(setsOrPairs, opts) {\n"
        "  const sets = Array.isArray(setsOrPairs) && Array.isArray(setsOrPairs[0]) ? setsOrPairs : [setsOrPairs];\n"
        "  __slides.push({ type: 'matching', data: sets, opts: opts || {} });\n"
        "}\n"
        "function initSlideDeck(cfg) { __initCalls++; __initConfig = cfg || {}; }\n"
        "const window = { addEventListener() {}, location: { pathname: '/', search: '', hash: '' } };\n"
        "const document = { getElementById() { return null; }, querySelector() { return null; }, querySelectorAll() { return []; }, addEventListener() {} };\n"
        + script_body
        + "\nprocess.stdout.write(JSON.stringify({ slides: __slides, initConfig: __initConfig, initCalls: __initCalls }));\n"
    )

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(harness)
        tmp_path = tf.name

    try:
        chk = subprocess.run(["node", "--check", tmp_path], capture_output=True, text=True, encoding="utf-8")
        if chk.returncode != 0:
            return None, f"node --check failed:\n{chk.stderr.strip()}"

        res = subprocess.run(["node", tmp_path], capture_output=True, text=True, encoding="utf-8")
        if res.returncode != 0:
            return None, f"node execution failed:\n{res.stderr.strip()}"

        return json.loads(res.stdout), None
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass


def strip_non_prose(html_str: str) -> str:
    """Remove pre/code/svg/style/tags for Greek prose & terminology scanning."""
    s = re.sub(r"<pre\b[^>]*>[\s\S]*?</pre>", " ", html_str, flags=re.IGNORECASE)
    s = re.sub(r"<code\b[^>]*>[\s\S]*?</code>", " ", s, flags=re.IGNORECASE)
    s = re.sub(r"<svg\b[^>]*>[\s\S]*?</svg>", " ", s, flags=re.IGNORECASE)
    s = re.sub(r"<style\b[^>]*>[\s\S]*?</style>", " ", s, flags=re.IGNORECASE)
    s = re.sub(r"<[^>]+>", " ", s)
    return html_lib.unescape(s)


def verify_file(path: str, nonstandard: bool = False, baseline_path: str = None):
    with open(path, encoding="utf-8") as f:
        html_text = f.read()

    errors = []
    warnings = []
    notes = []

    # 1. Extract inline deck script first so non-deck HTML pages are identified cleanly
    script_body = extract_deck_script(html_text)
    if script_body is None:
        notes.append("No inline slide-deck script found (page does not appear to use static/script.js).")
        if not nonstandard:
            errors.append("[script] Could not locate inline deck <script> containing addContent/initSlideDeck")
        return errors, warnings, notes, {}

    # 2. HTML scaffold checks
    scaffold_checks = [
        ("window.__initialHash", "Missing inline __initialHash capture script in <head>"),
        ("window.__pageInitialized", "Missing inline pre-init error fallback script in <head>"),
        ('id="slide-bg-layer"', "Missing <div id=\"slide-bg-layer\">"),
        ('id="deck"', "Missing <div id=\"deck\">"),
        ('id="toc-list"', "Missing <div id=\"toc-list\">"),
        ("static/style.css", "Missing static/style.css link"),
        ("static/script.js", "Missing static/script.js script"),
        ("static/highlighter.js", "Missing static/highlighter.js script"),
    ]
    for needle, msg in scaffold_checks:
        if needle not in html_text:
            errors.append(f"[scaffold] {msg}")

    if "static/viz-common.js" in html_text and "static/vizJS/viz-common.js" not in html_text:
        errors.append("[scaffold] Broken script path 'static/viz-common.js' — use 'static/vizJS/viz-common.js'")

    lex = count_top_level_calls_and_backticks(script_body)
    if lex["backticks"] % 2 != 0 or lex["unclosed_template"]:
        errors.append(
            f"[syntax] Unbalanced backticks / template literal in inline script (backticks={lex['backticks']})"
        )

    parsed, node_err = run_node_extract(script_body)
    if node_err:
        errors.append(f"[syntax] {node_err}")
        return errors, warnings, notes, {}

    slides = parsed["slides"]
    init_calls = parsed["initCalls"]
    if init_calls != 1:
        errors.append(f"[structure] Expected exactly 1 initSlideDeck() call, found {init_calls}")

    counts = Counter(s["type"] for s in slides)

    # 3. Inspect slides
    all_ids = Counter()
    seen_stems = {}
    has_final_score = False
    manual_tok_slides = []
    plain_code_slides = []
    missing_fb_lang = []
    quiz_correct_not_zero = []
    quiz_longest_correct = []
    quiz_missing_longer_band = []
    quiz_too_many_longer_band = []
    quiz_length_exceptions = 0

    for idx, s in enumerate(slides):
        stype = s["type"]
        slide_num = idx + 1

        if stype == "content":
            content = s["html"]
            if 'id="final-score"' in content or "id='final-score'" in content:
                has_final_score = True
            if "${" in content:
                warnings.append(f"[slide {slide_num}] Contains literal '${{' in rendered HTML (check if intentional)")
            if re.search(r"//\s*──[^\n]*⊃", content):
                errors.append(f"[slide {slide_num}] Dev separator '// ── ... ⊃' leaked inside slide HTML")

            # Collect IDs for duplicate detection
            for idm in re.finditer(r'\bid\s*=\s*["\']([^"\']+)["\']', content):
                all_ids[idm.group(1)] += 1

            # Check code blocks
            if 'class="tok-' in content or "class='tok-" in content or 'class="cm"' in content or "class='cm'" in content:
                manual_tok_slides.append(slide_num)

            raw_angle_code_slides = []
            for cm in re.finditer(r"<pre\b[^>]*>\s*<code(?P<cattrs>[^>]*)>(?P<cbody>[\s\S]*?)</code>\s*</pre>", content, re.IGNORECASE):
                cattrs = cm.group("cattrs")
                cbody = cm.group("cbody")
                lang_m = re.search(r'\blang-([a-zA-Z0-9_-]+)\b', cattrs)
                if lang_m:
                    lang_id = lang_m.group(1)
                    if lang_id not in SUPPORTED_LANGS:
                        errors.append(f"[slide {slide_num}] Unsupported code class 'lang-{lang_id}' (supported: {sorted(SUPPORTED_LANGS)})")
                else:
                    if 'class="tok-' not in cbody and "class='tok-" not in cbody:
                        plain_code_slides.append(slide_num)

                # Strip safe line/token spans before checking for unescaped < > &&
                cleaned = ALLOWED_INNER_CODE_TAG_RE.sub("", cbody)
                if re.search(r"<[a-zA-Z!/]", cleaned):
                    errors.append(f"[slide {slide_num}] Unescaped '<tag>' inside <pre><code> (browser will swallow as HTML — use &lt; / &gt;)")
                elif "<" in cleaned or ">" in cleaned or "&&" in cleaned:
                    raw_angle_code_slides.append(slide_num)

            if raw_angle_code_slides:
                warnings.append(
                    f"[slide {slide_num}] Unescaped '<', '>', or '&&' inside <pre><code> (recommended: escape as &lt;, &gt;, &amp;&amp;)"
                )

            # Check inline SVGs and inline style hex colors
            # Strip .card containers briefly to distinguish full-width standalone SVGs from card-bounded SVGs
            card_svg_spans = set()
            for cm_card in re.finditer(r'<div\b[^>]*class=["\'][^"\']*\bcard\b[^"\']*["\'][^>]*>[\s\S]*?</div>', content, re.IGNORECASE):
                card_svg_spans.add((cm_card.start(), cm_card.end()))

            for svm in re.finditer(r"<svg\b(?P<sattrs>[^>]*)>(?P<sbody>[\s\S]*?)</svg>", content, re.IGNORECASE):
                sattrs = svm.group("sattrs")
                sbody = svm.group("sbody")
                style_m = re.search(r'\bstyle\s*=\s*["\']([^"\']*)["\']', sattrs, re.IGNORECASE)
                has_max_w = bool(style_m and "max-width" in style_m.group(1).lower())
                has_fixed_px_w = bool(re.search(r'\bwidth\s*=\s*["\']\d+(?:px)?["\']', sattrs, re.IGNORECASE))
                in_card = any(a <= svm.start() <= b for a, b in card_svg_spans)
                if not has_max_w and not has_fixed_px_w:
                    if in_card:
                        notes.append(f"[slide {slide_num}] Card-bounded <svg> relies on .card grid width (no explicit max-width)")
                    else:
                        errors.append(f"[slide {slide_num}] Inline <svg> missing max-width in style attribute")
                if re.search(r"#[0-9a-fA-F]{3,8}\b", sattrs + sbody):
                    errors.append(f"[slide {slide_num}] Hardcoded hex color inside inline <svg> (use CSS variables / currentColor)")

            for stm in re.finditer(r'\bstyle\s*=\s*["\']([^"\']*)["\']', content, re.IGNORECASE):
                if re.search(r"#[0-9a-fA-F]{3,8}\b", stm.group(1)):
                    warnings.append(f"[slide {slide_num}] Hardcoded hex color in inline style='{stm.group(1)[:40]}...'")

            # Sequential HINT labels inside .spoiler-lock headers
            lock_texts = re.findall(r'class=["\'][^"\']*\bspoiler-lock\b[^"\']*["\'][^>]*>([\s\S]*?)</div>', content, re.IGNORECASE)
            hints = [int(h) for lt in lock_texts for h in re.findall(r"HINT\s+(\d+)", lt)]
            if hints and hints != list(range(1, len(hints) + 1)):
                errors.append(f"[slide {slide_num}] Non-sequential HINT labels in spoiler locks: {hints}")

            # Prose checks
            prose = strip_non_prose(content)
            for pat, msg in FORCED_TERMINOLOGY:
                if re.search(pat, prose, re.IGNORECASE):
                    warnings.append(f"[slide {slide_num} prose] {msg}")
            for pat, rep in BANNED_EXPRESSIONS:
                if re.search(pat, prose, re.IGNORECASE):
                    warnings.append(f"[slide {slide_num} prose] Banned expression matching /{pat}/ -> '{rep}'")
            for pat, msg in GRAMMAR_HEURISTICS:
                if re.search(pat, prose):
                    warnings.append(f"[slide {slide_num} grammar] {msg}")

        elif stype == "quiz":
            for q_idx, q in enumerate(s["data"]):
                q_label = f"slide {slide_num} Q{q_idx + 1}"
                stem = (q.get("q") or "").strip()
                opts = q.get("options") or []
                correct = q.get("correct")
                explain = (q.get("explain") or "").strip()

                if not stem:
                    errors.append(f"[{q_label}] Missing question text 'q'")
                elif re.search(r"<(?:br|code|pre|strong|em|div|p|span)\b", stem, re.IGNORECASE):
                    errors.append(f"[{q_label}] HTML tag inside addQuiz 'q' (q is plain text only; use q.code for code)")

                norm_stem = re.sub(r"\s+", " ", stem.lower())
                if norm_stem in seen_stems:
                    errors.append(f"[{q_label}] Duplicate quiz stem (already seen at {seen_stems[norm_stem]})")
                else:
                    seen_stems[norm_stem] = q_label

                if not isinstance(opts, list) or len(opts) < 2:
                    errors.append(f"[{q_label}] Invalid options array")
                    continue
                if len(opts) != 4:
                    warnings.append(f"[{q_label}] Has {len(opts)} options (standard is 4)")

                for o_idx, opt in enumerate(opts):
                    if re.search(r"<(?:br|code|pre|strong|em|div|p|span)\b", str(opt), re.IGNORECASE):
                        errors.append(f"[{q_label} opt {o_idx}] HTML tag inside addQuiz option (options[] are plain text only)")

                if len(set(o.strip() for o in opts)) != len(opts):
                    errors.append(f"[{q_label}] Duplicate option strings")

                if not isinstance(correct, int) or correct < 0 or correct >= len(opts):
                    errors.append(f"[{q_label}] 'correct' index {correct!r} out of range 0..{len(opts) - 1}")
                    continue

                if correct != 0:
                    quiz_correct_not_zero.append(f"{q_label}(correct={correct})")

                if "alsoCorrect" in q:
                    warnings.append(f"[{q_label}] Uses 'alsoCorrect' — confirm single defensible answer isn't preferable")

                if not explain:
                    errors.append(f"[{q_label}] Missing 'explain'")

                if q.get("lang") and q["lang"] not in SUPPORTED_LANGS:
                    errors.append(f"[{q_label}] Unsupported q.lang '{q['lang']}'")

                # Distractor length rule
                word_counts = [len(str(o).split()) for o in opts]
                c_wc = word_counts[correct]
                max_wc = max(word_counts)
                all_short = all(wc < 5 for wc in word_counts)
                if c_wc <= 3 or all_short:
                    quiz_length_exceptions += 1
                else:
                    if c_wc == max_wc and word_counts.count(max_wc) == 1:
                        quiz_longest_correct.append(q_label)
                    diffs = [wc - c_wc for i2, wc in enumerate(word_counts) if i2 != correct]
                    in_band = sum(1 for d in diffs if 2 <= d <= 8)
                    if in_band == 0:
                        quiz_missing_longer_band.append(q_label)
                    elif in_band >= 3:
                        quiz_too_many_longer_band.append(q_label)

                prose_q = stem + " " + " ".join(str(o) for o in opts) + " " + strip_non_prose(explain)
                for pat, msg in FORCED_TERMINOLOGY:
                    if re.search(pat, prose_q, re.IGNORECASE):
                        warnings.append(f"[{q_label}] {msg}")
                for pat, rep in BANNED_EXPRESSIONS:
                    if re.search(pat, prose_q, re.IGNORECASE):
                        warnings.append(f"[{q_label}] Banned expression matching /{pat}/ -> '{rep}'")

        elif stype == "fillblank":
            for f_idx, item in enumerate(s["data"]):
                fb_label = f"slide {slide_num} FB{f_idx + 1}"
                code = item.get("code") or ""
                blanks = item.get("blanks") or []
                if not item.get("explain"):
                    errors.append(f"[{fb_label}] Missing 'explain'")

                lang = item.get("lang")
                if not lang:
                    missing_fb_lang.append(fb_label)
                elif lang not in SUPPORTED_LANGS:
                    errors.append(f"[{fb_label}] Unsupported item.lang '{lang}'")

                bad_markers = re.findall(r"__([a-zA-Z0-9_-]*[_-][a-zA-Z0-9_-]*)__", code)
                if bad_markers:
                    errors.append(f"[{fb_label}] Blank IDs must be alphanumeric [a-zA-Z0-9]+ only (found {bad_markers})")

                code_ids = set(re.findall(r"__([a-zA-Z0-9]+)__", code))
                blank_ids = [b.get("id") for b in blanks]
                if len(blank_ids) != len(set(blank_ids)):
                    errors.append(f"[{fb_label}] Duplicate blank id in blanks[]")
                blank_set = set(blank_ids)

                if code_ids != blank_set:
                    errors.append(
                        f"[{fb_label}] Blank mismatch: in code={sorted(code_ids)} vs in blanks[]={sorted(blank_set)}"
                    )
                if len(blanks) <= 1:
                    warnings.append(f"[{fb_label}] Only {len(blanks)} blank(s) — hint button disables to '[Time to Guess]'")

        elif stype == "matching":
            allow_html = bool((s.get("opts") or {}).get("allowHTML"))
            for set_idx, pair_set in enumerate(s["data"]):
                m_label = f"slide {slide_num} Set{set_idx + 1}"
                if not isinstance(pair_set, list) or not pair_set:
                    errors.append(f"[{m_label}] Empty matching set")
                    continue
                for p_idx, pair in enumerate(pair_set):
                    term = str(pair.get("term", ""))
                    defn = str(pair.get("def", ""))
                    if not term or not defn:
                        errors.append(f"[{m_label} pair {p_idx + 1}] Missing term or def")
                    if not allow_html and (
                        re.search(r"<(?:br|code|pre|strong|em|span|div)\b", term, re.IGNORECASE)
                        or re.search(r"<(?:br|code|pre|strong|em|span|div)\b", defn, re.IGNORECASE)
                    ):
                        errors.append(f"[{m_label} pair {p_idx + 1}] HTML tag in term/def without opts.allowHTML: true")

    # Duplicate IDs across deck
    dup_ids = {k: v for k, v in all_ids.items() if v > 1}
    if dup_ids:
        errors.append(f"[dom] Duplicate id attributes across deck: {dup_ids}")

    if not nonstandard and not has_final_score:
        errors.append("[structure] Missing <div id=\"final-score\"></div> in deck content")

    # Summary warnings/notes
    if manual_tok_slides:
        warnings.append(
            f"[highlighting] Manual 'tok-*' spans found on slide(s) {manual_tok_slides} — prefer class='lang-*' unless exceptional"
        )
    if plain_code_slides:
        notes.append(f"Slides with unclassed <pre><code> (verify if intentional plain output): {plain_code_slides}")
    if missing_fb_lang:
        warnings.append(
            f"[highlighting] addFillBlank omitted item.lang on {missing_fb_lang} (defaults silently to 'go' in static/script.js)"
        )
    if quiz_correct_not_zero:
        notes.append(f"Quizzes with source correct != 0 (v2 prefers index 0 + client shuffle): {len(quiz_correct_not_zero)} question(s)")
    if quiz_longest_correct:
        warnings.append(f"[quiz-length] Correct answer is strictly longest option in {len(quiz_longest_correct)} question(s): {quiz_longest_correct}")
    if quiz_missing_longer_band:
        notes.append(f"Questions without a +2..8 word distractor (may be mechanical output exceptions): {quiz_missing_longer_band}")
    if quiz_too_many_longer_band:
        warnings.append(f"[quiz-length] 3+ distractors in +2..8 word band: {quiz_too_many_longer_band}")
    if quiz_length_exceptions:
        notes.append(f"Quiz length rule skipped on {quiz_length_exceptions} short-answer/short-options question(s)")

    # Baseline comparison
    if baseline_path:
        with open(baseline_path, encoding="utf-8") as bf:
            b_script = extract_deck_script(bf.read())
        if b_script:
            b_parsed, b_err = run_node_extract(b_script)
            if not b_err:
                b_counts = Counter(s["type"] for s in b_parsed["slides"])
                for t in ("content", "quiz", "fillblank", "matching"):
                    if counts[t] < b_counts[t]:
                        warnings.append(
                            f"[baseline] Slide count for '{t}' dropped from {b_counts[t]} -> {counts[t]}"
                        )
                notes.append(
                    f"Baseline counts -> content:{b_counts['content']}->{counts['content']}, "
                    f"quiz:{b_counts['quiz']}->{counts['quiz']}, "
                    f"fillblank:{b_counts['fillblank']}->{counts['fillblank']}, "
                    f"matching:{b_counts['matching']}->{counts['matching']}"
                )

    return errors, warnings, notes, dict(counts)


def main():
    parser = argparse.ArgumentParser(description="Verify a Zone01Guides lesson HTML file.")
    parser.add_argument("file", help="Path to lesson HTML file")
    parser.add_argument("--nonstandard", action="store_true", help="Relax standard-course structure checks (e.g. #final-score)")
    parser.add_argument("--baseline", help="Optional baseline HTML file to compare structural slide counts against")
    args = parser.parse_args()

    errors, warnings, notes, counts = verify_file(args.file, args.nonstandard, args.baseline)

    print(f"=== Zone01Guides Verification: {args.file} ===")
    if counts:
        total = sum(counts.values())
        print(
            f"Slides: {total} total "
            f"(content={counts.get('content', 0)}, quiz={counts.get('quiz', 0)}, "
            f"fillblank={counts.get('fillblank', 0)}, matching={counts.get('matching', 0)})"
        )

    if notes:
        print("\nNotes:")
        for n in notes:
            print(f"  - {n}")

    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            print(f"  [WARN] {w}")

    if errors:
        print(f"\nErrors ({len(errors)}):")
        for e in errors:
            print(f"  [ERR]  {e}")
        sys.exit(1)

    print("\nPASS (0 errors)")
    sys.exit(0)


if __name__ == "__main__":
    main()
