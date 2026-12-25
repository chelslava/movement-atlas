<div align="center">

# Movement Atlas

**Interactive 3D exploded views of mechanical watch movements — a growing, fully static atlas that runs in the browser. The first model: the Soviet/Russian _Slava 2414_ with 88 selectable parts, an animated escapement and an instant-change calendar.**

**English** · [Русский](README.ru.md)

[![Deploy to GitHub Pages](https://github.com/chelslava/movement-atlas/actions/workflows/deploy.yml/badge.svg)](https://github.com/chelslava/movement-atlas/actions/workflows/deploy.yml)
[![Live demo](https://img.shields.io/badge/demo-GitHub%20Pages-2ea44f?logo=github)](https://chelslava.github.io/movement-atlas/)
![Three.js](https://img.shields.io/badge/Three.js-0.180-black?logo=threedotjs)
![Vite](https://img.shields.io/badge/Vite-7-646CFF?logo=vite&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-24-5FA04E?logo=nodedotjs&logoColor=white)
![No backend](https://img.shields.io/badge/backend-none-lightgrey)

<img src="docs/images/hero-exploded.png" alt="Movement Atlas: the Slava 2414 movement in the exploded view: dial, main plate, balance and escapement" width="900">

[**▶ Open the live demo**](https://chelslava.github.io/movement-atlas/)

</div>

> [!IMPORTANT]
> This is a **visual and kinematic reconstruction** based on photographs and technical descriptions — **not** factory CAD, production documentation or a repair dimension chain. Some dimensions, tooth counts and demo speeds are engineering assumptions. See [CREDITS.md](CREDITS.md) for sources and limitations.
>
> The user interface and the 88 part descriptions are **bilingual — Russian and English**. Switch with the **RU/EN** selector or `?lang=ru` / `?lang=en`.

## Table of contents

- [Models](#models)
- [Features](#features)
- [Screenshots](#screenshots)
- [Quick start](#quick-start)
- [URL parameters](#url-parameters)
- [Languages and dictionaries](#languages-and-dictionaries)
- [Deploy to GitHub Pages](#deploy-to-github-pages)
- [Project structure](#project-structure)
- [Adding more models](#adding-more-models)
- [Roadmap](#roadmap)
- [Pre-release checklist](#pre-release-checklist)
- [Contributing](#contributing)
- [Credits and licenses](#credits-and-licenses)

## Models

| Model | Status | Parts | Notes |
| --- | --- | :---: | --- |
| **Slava 2414** | ✅ Available | 88 | 24 mm, 21 jewels, 2.5 Hz, two barrels, instant calendar |
| _More calibers_ | 🛠 Planned | — | See [Adding more models](#adding-more-models) and the [roadmap](#roadmap) |

Every model is a reconstruction with its own accuracy notes — see [CREDITS.md](CREDITS.md).

## Features

The features below are described for Slava 2414, the first model in the atlas.

- **88 selectable objects** in 7 functional groups: plates and bridges (20), winding and barrels (21), gear train (14), escapement (8), balance and hairspring (10), instant calendar (11), dial and hands (4).
- **Model catalog**: a start page with model cards and previews, a model switcher in the 3D view and shareable `?model=<id>` links.
- **Russian and English UI**: runtime switcher with no reload, `?lang=` deep links, `localStorage` persistence, browser-language default and bilingual names/descriptions for all 88 parts.
- **Exploded view** with a smooth slider from fully assembled to fully disassembled.
- **Orbit camera**: rotate, zoom, four preset views (volume, movement, dial, side).
- **Part catalog** with search, descriptions, materials and triangle counts; click a part in the scene or in the list, then focus the camera on it.
- **Group filter**: highlight one assembly while the rest turns translucent.
- **Working kinematics**: balance and lever at 2.5 Hz (18,000 beats per hour), escape wheel advancing 12° five times a second, centre seconds hand at 6°/s.
- **Instant calendar** with 31 positions and a "Date +1" button.
- **Fully offline-capable**: local GLB model, JSON catalog, Draco decoder and Noto fonts — no CDN required.
- **Responsive**: works on desktop and on mobile (pinch-to-zoom, compact layout).
- **No backend, no database, no server-side rendering** — just static files.

## Screenshots

| Assembled | Movement (top view) |
| :---: | :---: |
| <img src="docs/images/hero-assembled.png" alt="Assembled movement, dial side" width="420"> | <img src="docs/images/movement-top.png" alt="Top view of the movement with bridges, barrels and balance" width="420"> |

| Part selected | Escapement group |
| :---: | :---: |
| <img src="docs/images/part-selected.png" alt="Balance wheel selected in the exploded view" width="420"> | <img src="docs/images/escapement.png" alt="Escapement group highlighted" width="420"> |

<p align="center"><img src="docs/images/mobile.png" alt="Mobile layout" width="220"></p>

## Quick start

**Requirements:** Node.js 24 is recommended (`package-lock.json` is included, so installs are reproducible).

```bash
npm ci
npm run dev
```

Open the address printed by Vite, usually <http://localhost:5173/>.

### Production build

```bash
npm run build     # output goes to dist/
npm run preview   # serves dist/ on http://127.0.0.1:4173/
```

`dist/` contains generated files only. It is already listed in `.gitignore` and must not be committed.

| Script | Description |
| --- | --- |
| `npm run dev` | Vite dev server with hot reload |
| `npm run build` | Production build into `dist/` |
| `npm run preview` | Local preview of the production build |

## URL parameters

Opening `/` (or `/movement-atlas/` on GitHub Pages) shows the start page with model previews. Opening `?model=<id>` loads a specific caliber; its 3D view also has a model selector and an **All calibres / Все калибры** link back to the start page. Both screens have a **RU/EN** language selector.

The scene can be configured through the query string, which is handy for deep links and screenshots.

| Parameter | Example | Effect |
| --- | --- | --- |
| `lang` | `?model=slava-2414&lang=en` | UI language: `ru` or `en` (also accepts tags such as `en-GB` / `ru-RU`) |
| `model` | `?model=slava-2414` | Model ID from `public/models/models.json`; omit to open the start page |
| `view` | `?model=slava-2414&view=top` | Camera preset: `iso`, `top`, `dial`, `side` |
| `explode` | `?model=slava-2414&explode=0.7` | Explode amount from `0` to `1` |
| `filter` | `?model=slava-2414&filter=escapement` | Group ID from the model's `parts.json` (`case`, `winding`, `train`, `escapement`, `balance`, `calendar`, `hands` for Slava) |
| `select` | `?model=slava-2414&select=<part id>` | Select a part by its key from the model's `parts.json` |
| `speed` | `?model=slava-2414&speed=0.5` | Animation speed multiplier |
| `pause` | `?model=slava-2414&pause` | Start paused |
| `t` | `?model=slava-2414&t=1.3` | Seek the animation to time `t` (seconds) and render on demand |
| `capture` | `?model=slava-2414&capture` | Render on demand only (no animation loop), useful for automated screenshots |

Example: <code>?model=slava-2414&amp;lang=en&amp;view=iso&amp;explode=0.8&amp;filter=balance</code>

**Backward compatibility.** Older Slava 2414 links without `model` still open the model directly whenever the query contains any scene parameter (`view`, `explode`, `filter`, `select`, `speed`, `pause`, `t`, `capture`). For example, `?view=top&explode=0.5` opens Slava 2414. An unknown `model` value shows the start page with a notice instead of failing silently. Query-based routing works on static hosting such as GitHub Pages without server rewrite rules.

## Languages and dictionaries

The UI is bilingual (**Russian** and **English**) with **no external i18n dependency**.

### How the initial language is chosen

In priority order:

1. **`?lang=` URL parameter** — `ru` or `en` (`ru-RU`, `en-GB` etc. also normalize to `ru`/`en`).
2. **Saved choice in `localStorage`** under key `movement-atlas.lang`.
3. **`navigator.language`** — Russian locales choose Russian, English locales choose English; unsupported browser locales fall back to English.
4. Fallback: **English** (`en`).

### Runtime switcher and URLs

The **RU**/**EN** `<select>` is available on the start page and in the 3D view. Changing it:

- switches text, `aria-label`, `placeholder`, `<html lang>`, document title, model metadata, group labels, all part names/descriptions and the **About** dialog immediately;
- keeps the current WebGL scene, selected part, active group filter, explode amount and playback state — no page reload;
- saves the language to `localStorage` and updates `?lang=` in the current address via `history.replaceState`, preserving `model` and scene query parameters.

Cards on the start page, the model selector and the **All calibres** link build their `href` with the active `lang`, so navigation and shared links keep the chosen language. If a translation field is missing on a model, the UI falls back to that field's Russian base value instead of rendering `undefined`.

### Files and dictionaries

- `src/i18n/ru.js` and `src/i18n/en.js` — flat dictionaries of UI strings (currently **100 keys each**, kept identical) plus plural forms and `pluralRule(count)` for number strings.
- `src/i18n/index.js` — language resolution, `setLanguage()`, `t(key, params)`, plural/unit formatting, part metadata helpers, `data-i18n` and `data-i18n-attr` bindings and language-change subscriptions.
- `public/models/models.json` — model-level translations in `entry.i18n.<lang>` (`title`, `shortTitle`, `overline`, `subtitle`, `description`, `tags`, `about`). `localizeModel()` merges these over the base entry; `about` is merged shallowly, so an override array such as `sections` or `links` replaces the base array.
- `public/models/<id>/parts.json` — Russian base fields `ru` (name), `desc` (description), `groupRu` and matching English fields `en`, `descEn`, `groupEn`. For collector-standard terms the English name keeps the Russian original in parentheses where helpful (for example `Pallet fork (анкерная вилка)`). Search matches both Russian and English names/groups in either UI language.

In HTML use `data-i18n="key"` for text content and `data-i18n-attr="aria-label:key;title:otherKey"` for attributes. In JavaScript use `t('key', { param })` and subscribe with `subscribeLanguage(listener)` for model-specific DOM content.

### Adding another language later

For example, to add French (`fr`) without a library:

1. Copy `src/i18n/ru.js` to `src/i18n/fr.js`, translate every string and adapt `pluralForms` and `pluralRule(count)` (the rule must return keys that exist in `pluralForms`).
2. In `src/i18n/index.js` import `fr` and its plural exports, add them to `dictionaries`, `pluralForms` and `pluralRules`, and append `{ id: 'fr', shortLabel: 'FR', label: 'Français' }` to `SUPPORTED_LANGUAGES`. `normalizeLanguage()` and the language selectors pick it up automatically.
3. Add `"fr": { ... }` to each model's `i18n` in `models.json` (including translated `about`) and add `fr`, `descFr`, `groupFr` (or nested `i18n.fr` with `name`/`desc`/`group`) to part metadata in its generator. Part helpers look up these fields by language code automatically and fall back to Russian where omitted.
4. Add French `README.fr.md` only if you want a third documentation language; always keep `README.md` and `README.ru.md` current.

## Deploy to GitHub Pages

1. **Create a repository** on GitHub, e.g. `movement-atlas`. Put the **contents** of the project folder in the repository root — `package.json`, `index.html`, `src/`, `public/` and `.github/` must be at the top level, not inside a nested folder.
2. **Push the sources** (replace `USERNAME`):

   ```bash
   git init
   git add .
   git commit -m "Initial commit: Movement Atlas with Slava 2414"
   git branch -M main
   git remote add origin https://github.com/USERNAME/movement-atlas.git
   git push -u origin main
   ```

3. **Enable Pages:** *Settings → Pages → Build and deployment → Source → GitHub Actions*.

The [deploy workflow](.github/workflows/deploy.yml) then runs on every push to `main`: it installs dependencies with `npm ci`, builds the site and publishes `dist/` to GitHub Pages. You can also trigger it manually from *Actions → Deploy to GitHub Pages → Run workflow*. When it finishes, the site is available at:

```text
https://USERNAME.github.io/movement-atlas/
```

Sub-path hosting is supported out of the box: assets are loaded through `import.meta.env.BASE_URL` and Vite uses a portable `base: './'`, so no configuration changes are needed for your repository name.

> [!TIP]
> After the first deployment, replace `USERNAME/movement-atlas` in the badges and demo links at the top of this README (and in [README.ru.md](README.ru.md)), and add the live URL to the repository's *About* section. A ready-to-use [social preview image](docs/images/social-preview.png) is included — upload it in *Settings → General → Social preview*.

## Project structure

```text
.
├── .github/
│   ├── workflows/
│   │   ├── deploy.yml           # build and publish to GitHub Pages
│   │   └── ci.yml               # build check for pull requests
│   ├── ISSUE_TEMPLATE/          # bug / feature templates (EN + RU)
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── dependabot.yml           # automatic dependency updates
├── docs/
│   └── images/                  # screenshots and social preview
├── public/
│   ├── models/
│   │   ├── models.json          # catalog manifest (relative paths)
│   │   └── slava-2414/
│   │       ├── model.glb        # model geometry (textures embedded)
│   │       ├── parts.json       # descriptions, centres, axes and motion of parts
│   │       └── preview.webp     # model card preview
│   ├── draco/                   # local Draco decoder
│   └── fonts/                   # local Noto fonts
├── src/
│   ├── main.js                  # scene, asset loading, main loop
│   ├── catalog.js               # manifest, routing, relative URLs, start page
│   ├── movement.js              # movement kinematics
│   ├── explode.js               # exploded view
│   ├── picking.js               # object picking
│   ├── ui.js                    # UI controls
│   ├── i18n/
│   │   ├── index.js             # language resolution, runtime switching, formatting
│   │   ├── ru.js                # Russian UI dictionary
│   │   ├── en.js                # English UI dictionary
│   │   └── slava2414_parts_en.json # English part names/descriptions for the generator
│   ├── style.css                # styles
│   └── model_slava2414.py       # parametric model generator (Blender)
├── index.html
├── package.json
├── package-lock.json
├── vite.config.js
├── CONTRIBUTING.md
├── CREDITS.md
├── ROADMAP.md                  # phased plan: catalog, i18n, new calibers
├── README.md                    # English
└── README.ru.md                 # Русский
```

The ready-made model assets are already in `public/models/`, so **Blender is not needed to build the site**. Regenerating Slava 2414 is a separate task for a Blender environment with Pillow installed: `src/model_slava2414.py` writes `public/models/slava-2414/model.glb` and `parts.json` (textures are created in a temporary directory, embedded in the GLB and removed).

## Adding more models

The site is driven by `public/models/models.json`. Adding a caliber means adding a folder under `public/models/` and one entry to the manifest — the start page card, the model switcher, the route `?model=<id>`, the group filters and the **About** dialog are built from that entry and `parts.json`.

Layout:

```text
public/models/
├── models.json
├── slava-2414/
│   ├── model.glb
│   ├── parts.json
│   └── preview.webp
└── another-caliber/
    ├── model.glb
    ├── parts.json
    └── preview.webp
```

Example `models.json` entry (the `models` array holds every model; `defaultModel` receives legacy Slava 2414 links):

```json
{
  "version": 1,
  "defaultModel": "slava-2414",
  "models": [
    {
      "id": "another-caliber",
      "title": "Another caliber",
      "shortTitle": "AC 100",
      "overline": "ANOTHER · MECHANICS IN DETAIL",
      "subtitle": "Interactive movement breakdown",
      "description": "Short description for the start-page card.",
      "model": "models/another-caliber/model.glb",
      "parts": "models/another-caliber/parts.json",
      "preview": "models/another-caliber/preview.webp",
      "partsCount": 100,
      "tags": ["28 mm", "25 jewels", "Automatic"],
      "about": {
        "heading": "Another caliber — visual reconstruction",
        "summary": "Overview shown at the top of the About dialog.",
        "facts": [{ "value": "28 mm", "label": "movement diameter" }],
        "sections": [{ "title": "Accuracy", "text": "Sources, assumptions and kinematics notes." }],
        "links": [{ "label": "Reference", "url": "https://example.org/reference" }]
      },
      "i18n": {
        "en": {
          "title": "Another caliber",
          "subtitle": "Interactive movement breakdown",
          "description": "English version of the card description."
        }
      }
    }
  ]
}
```

- **Required manifest fields:** `id` (unique URL-safe slug), `title`, `model`, `parts`, `preview`. The other fields are optional presentation metadata (`partsCount` is also used for the loading/card counters). `about.facts`, `about.sections` and `about.links` may be omitted or left empty. Put Russian strings in the base fields and add `i18n.en` (and future `i18n.<lang>`) overrides for translated titles, descriptions, tags and `about`.
- **Paths and `BASE_URL`:** paths in `models.json` are relative to the site root and must not start with `/`. `assetUrl()` in `src/catalog.js` prefixes them with `import.meta.env.BASE_URL` (including the Draco decoder and preview images). Do not hard-code `/models/...` or `public/...` URLs in JavaScript.
- **Routing:** `?model=<id>` opens a model and preserves scene parameters such as `view`, `explode`, `filter`, `select`, `speed`, `pause`, `t` and `capture` in shared links. The start-page links and the model `<select>` navigate to a clean `?model=<id>&lang=<lang>` URL (without part-specific scene parameters) so a part key from one caliber is never applied to another and the language stays selected. Switching models performs a normal page navigation, keeping WebGL state clean and browser Back/Forward working on static hosting.
- **Filters and controls:** functional groups are read from `group` with `groupRu`/`groupEn` in `parts.json` (common group IDs keep their usual order; new groups follow). The **Date +1** button appears automatically only when at least one part has motion type `date`.

### Requirements for a new model

1. **Matching names.** The name of every selectable GLB node must match a key in the `parts` object of the corresponding JSON.
2. **Part metadata.** The renderer needs `ru`, `desc`, `material`, `group`, `groupRu`, `motion`, `center`, `axis`, `explodeRank`, `tris` and `size`. For the bilingual catalog also provide `en`, `descEn` and `groupEn` (missing fields fall back to Russian). The JSON root contains `meta` and `parts`. Generate GLB and JSON with a script rather than editing generated files by hand; for Slava 2414 `src/model_slava2414.py` merges English fields from `src/i18n/slava2414_parts_en.json` into `parts.json` (its key set is checked against `PARTS`).
3. **Coordinates.** `center` is given in Three.js coordinates as `[x, y, z]`; the existing generator converts from Blender to Three.js as `[x, z, -y]`.
4. **Materials.** Use the existing material keys or extend `materialSettings` in `src/main.js`.
5. **Kinematics.** Supported motion types are `spin`, `osc`, `step`, `breathe`, `date` and `static`. New operating principles need their own logic.
6. **Preview.** Save a clean render (no UI panels needed, 16:9 such as 960×540) as `preview.webp` in the model folder; it is loaded from the manifest just like the GLB.
7. **Self-contained.** The model, textures, descriptions and preview must live in the repository — no temporary links or resources that require authorization.
8. **Size.** Check GLB and texture sizes before committing. If the repository grows significantly, optimize geometry and images; GitHub Pages is not a file store for heavy source files.

After wiring a new model, verify its card preview, `?model=<id>` deep link, model switcher, number of loaded parts, rotation centres, exploding, picking and that the console is free of errors. If the reconstruction accuracy differs, state that in the model metadata and in `CREDITS.md`.

## Roadmap

- [x] Slava 2414 — first model
- [x] Catalog infrastructure ([#7](../../issues/7)) — `public/models/`, manifest, start page, switcher and model links
- [x] English and Russian i18n ([#8](../../issues/8)) — locale dictionaries, switcher, `?lang=`, bilingual parts and manifest
- [ ] Next steps in [ROADMAP.md](ROADMAP.md): new calibers in order of fame and CAD availability — Слава 2428 ([#12](../../issues/12)), ETA/Unitas 6497 ([#9](../../issues/9)), ETA 2824-2 ([#10](../../issues/10)), Valjoux 7750 ([#11](../../issues/11)), Молния 3602 ([#13](../../issues/13)), Восток 2416 ([#14](../../issues/14)), Полёт 2609 ([#15](../../issues/15))

Suggestions for other calibers are welcome via an [issue](../../issues/new/choose).

## Pre-release checklist

```bash
npm ci
npm run build
npm run preview
```

Then check that:

- the start page shows model previews, and cards open `?model=slava-2414`;
- the model and all 88 parts load; the model selector and **Все калибры** link work;
- legacy links such as `/?view=top&explode=0.5` still open Slava 2414;
- `?lang=en` and `?lang=ru` open the corresponding language, the **RU/EN** selector switches without reloading or losing selection, and a clean URL afterwards respects the saved `localStorage` language;
- all 88 parts have non-empty English names, descriptions and group labels, and the language persists when navigating between catalog and model;
- camera rotation, exploding, part selection and animation controls work;
- DevTools shows no console errors and no 404 responses for the manifest, preview, GLB, JSON, Draco or fonts;
- after publishing, both `/movement-atlas/` and `/movement-atlas/?model=slava-2414` survive a normal refresh.

## Contributing

Bug reports, corrections to the movement's description and improvements are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the issue templates. If you have photographs or documentation that help improve the accuracy of the reconstruction, please open an issue.

## Credits and licenses

- Information sources, reconstruction limits and font licenses: [CREDITS.md](CREDITS.md).
- Fonts: Noto Sans and Noto Serif — [SIL Open Font License 1.1](https://openfontlicense.org/).
- 3D rendering: [Three.js](https://threejs.org/) (MIT); build tooling: [Vite](https://vite.dev/) (MIT); geometry compression: [Draco](https://google.github.io/draco/) (Apache-2.0).
- Brand names such as "Slava" are historical; Movement Atlas is an independent educational project and is not affiliated with any watch manufacturer.
