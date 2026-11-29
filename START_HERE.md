# Zone01Guides — Start Here

Οδηγός προσανατολισμού για ανθρώπους και LLMs που εργάζονται στο repository **Zone01Guides** (`https://guides01.devs.surf/`).

## Γρήγορος Χάρτης του Repository

- **Root `*.html` (`00-bash.html`, `01-go-01.html`, `02-go-02.html`, …)**: Τα αυτόνομα διαδραστικά μαθήματα και το κεντρικό [index.html](file:///C:/dev/Zone01Guides/index.html) + [sitemap.xml](file:///C:/dev/Zone01Guides/sitemap.xml).
- **[static/](file:///C:/dev/Zone01Guides/static)**: Το **ζωντανό (live) engine** που φορτώνουν όλα τα μαθήματα:
  - `script.js`, `highlighter.js`, `notify-progress.js`
  - `style.css`, `viz-style.css`, `present.css`, `theme-*.css`
  - `vizJS/` (`viz-common.js` + μεμονωμένα `viz-*.js` visualizers)
- **[AGENTS.md](file:///C:/dev/Zone01Guides/AGENTS.md)**: Το entry point που διαβάζουν αυτόματα τα coding LLMs. Περιέχει τους απαράβατους κανόνες και τον πίνακα δρομολόγησης.
- **[.agents/skills/zone01-guides/](file:///C:/dev/Zone01Guides/.agents/skills/zone01-guides/SKILL.md)**: Το modular local skill με αναλυτικές οδηγίες ανά είδος εργασίας (`references/`) και το εργαλείο επαλήθευσης (`scripts/verify_deck.py`).
- **[content-toc-go/](file:///C:/dev/Zone01Guides/content-toc-go/README.md)**: Το Go CLI (`extract_toc`) που εισάγει `id="@slug"` στα slides και παράγει το `<div id="toc-list">` snippet.
- **[lessontemplate/](file:///C:/dev/Zone01Guides/lessontemplate)**: Το πρωτότυπο αρχείο προδιαγραφών και ο HTML σκελετός ([sample.html](file:///C:/dev/Zone01Guides/lessontemplate/sample.html)).
  - **Σημαντικό**: Τα παλιά αντίγραφα `script.js`, `style.css`, `highlighter.js`, `viz-common.js`, `viz-sliding-window.js`, `viz-style.css` μέσα στο `lessontemplate/` είναι παλαιότερα snapshots και **δεν** χρησιμοποιούνται — η αλήθεια του κώδικα είναι στο `static/`.
  - Το `lessontemplate/_docs/template-inline-figures_specific-dontUse.json` **δεν** πρέπει να χρησιμοποιείται (αντικαταστάθηκε από το `template-inline-figures-updated.json` / `references/inline-figures.md`).

---

## Τι θέλεις να κάνεις; (Ευρετήριο Οδηγιών)

| Θέλω να... | Τι διαβάζει το LLM |
| :--- | :--- |
| **Γράψω ολόκληρο νέο μάθημα** | [SKILL.md](file:///C:/dev/Zone01Guides/.agents/skills/zone01-guides/SKILL.md) → `new-lesson-workflow.md` + `deck-architecture-and-api.md` + `pedagogy-and-greek-style.md` + `interactive-elements.md` + `toc-and-site-index.md` + `verification-and-delivery.md` |
| **Προσθέσω νέο κεφάλαιο / ενότητα σε υπάρχον μάθημα** | `new-chapter-workflow.md` + `pedagogy-and-greek-style.md` + `interactive-elements.md` + `toc-and-site-index.md` |
| **Διορθώσω / βελτιώσω υπάρχον μάθημα** | `edit-lesson-workflow.md` + `verification-and-delivery.md` |
| **Προσθέσω inline σχήμα (SVG ή CSS blocks)** | `inline-figures.md` |
| **Προσθέσω διαδραστικό visualization** | `visualizations.md` *(χωρίς καμία αλλαγή σε existing JS ή existing CSS κλάσεις)* |
| **Προσθέσω / αφαιρέσω / αλλάξω quiz, fill-blank, matching, spoiler, feedback** | `interactive-elements.md` (+ `edit-lesson-workflow.md` για `localStorage` & `version`) |
| **Ενημερώσω TOC, `#@slug`, JSON-LD, `index.html`, `sitemap.xml`** | `toc-and-site-index.md` |
| **Φτιάξω ή αλλάξω theme (`theme-*.css`), φόντο (`opts.bg`), projector mode** | `themes-and-backgrounds.md` |
| **Φτιάξω cheat sheet / workshop / exam checkpoint** | `non-standard-decks.md` + `deck-architecture-and-api.md` |

---

## Χρήσιμες Εντολές Ελέγχου & Build

### 1. Έλεγχος ποιότητας & σύνταξης μαθήματος (`verify_deck.py`)
```powershell
python .agents/skills/zone01-guides/scripts/verify_deck.py 02-go-02.html
```
Για σύγκριση counts πριν και μετά από edit (ώστε να μη χαθούν slides):
```powershell
python .agents/skills/zone01-guides/scripts/verify_deck.py 02-go-02.html --baseline backup.html
```

### 2. Δημιουργία `@slug` anchors & TOC (`extract_toc`)
```powershell
cd content-toc-go
go run . ../<file>.html
```
Για προεπισκόπηση χωρίς εγγραφή στο HTML:
```powershell
go run . -dry-run -mode=3 ../<file>.html
```
