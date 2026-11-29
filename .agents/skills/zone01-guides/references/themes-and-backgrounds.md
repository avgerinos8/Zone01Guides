# Themes, Slide Backgrounds & Projector Mode

Reference verified against [static/style.css](file:///C:/dev/Zone01Guides/static/style.css), [static/theme-go-two.css](file:///C:/dev/Zone01Guides/static/theme-go-two.css), [static/present.css](file:///C:/dev/Zone01Guides/static/present.css), and [bg-image-options.html](file:///C:/dev/Zone01Guides/lessontemplate/bg-image-options.html).

---

## 1. The 5-Tone Theme System (`static/theme-*.css`)

**NEVER** copy `static/style.css` to tweak colors, and **NEVER** put gradients or hardcoded palette colors in lesson HTML. Every lesson loads `static/style.css` first, followed by one tiny `static/theme-<name>.css` file that overrides `:root` variables.

### Existing Theme Files in `static/`
`theme-bash.css`, `theme-brutalist.css`, `theme-burgundy.css`, `theme-cypress.css`, `theme-extra01.css`, `theme-go-first-week.css`, `theme-go-one.css`, `theme-go-third-week.css`, `theme-go-three.css`, `theme-go-two.css`, `theme-graphite.css`, `theme-js.css`, `theme-lemin.css`, `theme-oldburgundy.css`, `theme-royalblue.css`, `theme-sage.css`, `theme-strawberry.css`, `theme-valley.css`.

### Creating a New `static/theme-<name>.css`
Copy an existing theme (e.g. [theme-go-two.css](file:///C:/dev/Zone01Guides/static/theme-go-two.css)) and edit **only** the palette tokens:
- `--tone-1`..`--tone-5` and matching `--tone-1-rgb`..`--tone-5-rgb` (always keep `--tone-1`/`--tone-2` dark so dark-mode contrast and `#slide-bg-layer` overlays stay readable).
- `--tone-text` + `--tone-text-rgb` (light ink).
- `--code-bg` + `--code-bg-rgb`.
- `--h1-color`, `--h1-shadow`, `--h1-outline` (and `h1` text-shadow if customized).
- Semantic aliases (`--bg`, `--panel`, `--ink`, `--accent`, `--danger`, plus `-rgb`) resolve automatically from `--tone-*` inside `static/style.css`. `--correct` / `--wrong` and `--syn-*` syntax token colors stay outside the theme palette so code and grading stay consistent across all courses.

---

## 2. Per-Slide Background Images (`opts.bg`)

All 4 slide builders (`addContent`, `addQuiz`, `addFillBlank`, `addMatching`) accept the same background options in their `opts` object.
`script.js` updates a **single shared** `<div id="slide-bg-layer">` (sibling of `#deck`, `position: fixed`, never scrolls) on every `goTo()`.

```js
addContent(`...`, {
  bg: "./images/goroutines.jpg",      // Required to enable bg; omit on next slide to clear automatically
  overlayAlpha: 0.65,                 // 0..1 (default 0.5). Solid dark overlay for text legibility
  backgroundSize: "cover",            // "cover" | "contain" | "100% 100%" | "100% auto" | "auto" (default)
  backgroundRepeat: "no-repeat",      // "no-repeat" (default) | "repeat" | "repeat-x" | "repeat-y"
  backgroundPosition: "center center" // default "top left"; e.g. "center center", "50% 50%", "bottom right"
});
```

### Existing Assets
- **Icons (`./icons/`)**: `bash.png`, `cybersecurity.png`, `docker.png`, `go-one.png`, `go_two.png`, `go_three.png`, `goroutines.png`, `javascript.png`, `week2.png`, `week3.png`, `week4.png`.
- **Backgrounds (`./images/`)**: `blue.png`, `docker-bg.png`, `docker-container.jpg`, `favicon.png`, `goroutines.jpg`, `goroutines2.jpg`, `nQueens.jpg`, `zoneHaze.jpg`.

Common mistakes to avoid:
- Passing `overlayAlpha` / `backgroundSize` without `bg` (no-op).
- Using `"100% 100%"` on photos (distorts aspect ratio — prefer `"cover"`).
- Trying to manually clear a background on slide `N+1` (omitting `bg` clears it automatically).

---

## 3. Projector / Presentation Mode (`static/present.css`)

- Load `static/present.css` **LAST** in `<head>` (after `theme-*.css`), only when a deck is specifically styled for projector presentation (`Inter` display font, boosted weight/tracking/contrast/size without changing palette colors).
- Never edit `static/style.css` to achieve projector sizing.
