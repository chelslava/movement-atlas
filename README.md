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
> The user interface is currently **in Russian only**.

## Table of contents

- [Models](#models)
- [Features](#features)
- [Screenshots](#screenshots)
- [Quick start](#quick-start)
- [URL parameters](#url-parameters)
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

The scene can be configured through the query string, which is handy for deep links and screenshots.

| Parameter | Example | Effect |
| --- | --- | --- |
| `view` | `?view=top` | Camera preset: `iso`, `top`, `dial`, `side` |
| `explode` | `?explode=0.7` | Explode amount from `0` to `1` |
| `filter` | `?filter=escapement` | Group: `case`, `winding`, `train`, `escapement`, `balance`, `calendar`, `hands` |
| `select` | `?select=<part id>` | Select a part by its key from `slava2414_parts.json` |
| `speed` | `?speed=0.5` | Animation speed multiplier |
| `pause` | `?pause` | Start paused |
| `t` | `?t=1.3` | Seek the animation to time `t` (seconds) and render on demand |
| `capture` | `?capture` | Render on demand only (no animation loop), useful for automated screenshots |

Example: <code>?view=iso&amp;explode=0.8&amp;filter=balance</code>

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
│   ├── assets/
│   │   ├── slava2414.glb        # model geometry
│   │   ├── slava2414_parts.json # descriptions, centres, axes and motion of parts
│   │   ├── slava2414_dial.png   # dial texture
│   │   └── slava2414_date.png   # date ring texture
│   ├── draco/                   # local Draco decoder
│   └── fonts/                   # local Noto fonts
├── src/
│   ├── main.js                  # scene, asset loading, main loop
│   ├── movement.js              # movement kinematics
│   ├── explode.js               # exploded view
│   ├── picking.js               # object picking
│   ├── ui.js                    # UI controls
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

The ready-made model assets are already in `public/assets/`, so **Blender is not needed to build the site**. Regenerating the model is a separate task for a Blender environment with Pillow installed; it overwrites the GLB, JSON and textures in `public/assets/`.

## Adding more models

The current release is **single-model**: `src/main.js` loads Slava 2414 directly. To add a second model without duplicating the site, move models into a catalog with a manifest and add a model switcher to the UI.

Recommended layout:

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

Example `models.json`:

```json
{
  "models": [
    {
      "id": "slava-2414",
      "title": "Slava 2414",
      "model": "models/slava-2414/model.glb",
      "parts": "models/slava-2414/parts.json",
      "preview": "models/slava-2414/preview.webp"
    },
    {
      "id": "another-caliber",
      "title": "Another caliber",
      "model": "models/another-caliber/model.glb",
      "parts": "models/another-caliber/parts.json",
      "preview": "models/another-caliber/preview.webp"
    }
  ]
}
```

Manifest paths must be relative, without a leading `/`, and prefixed with the base URL at load time:

```js
const baseUrl = import.meta.env.BASE_URL;
const manifest = await fetch(`${baseUrl}models/models.json`).then(response => response.json());
const entry = manifest.models[0];
const modelUrl = `${baseUrl}${entry.model}`;
const partsUrl = `${baseUrl}${entry.parts}`;
```

### Requirements for a new model

1. **Matching names.** The name of every selectable GLB node must match a key in the `parts` object of the corresponding JSON.
2. **Part metadata.** The existing renderer needs the fields `ru`, `desc`, `material`, `group`, `groupRu`, `motion`, `center`, `axis`, `explodeRank`, `tris` and `size`. The JSON root contains `meta` and `parts`.
3. **Coordinates.** `center` is given in Three.js coordinates as `[x, y, z]`; the existing generator converts from Blender to Three.js as `[x, z, -y]`.
4. **Materials.** Use the existing material keys or extend `materialSettings` in `src/main.js`.
5. **Kinematics.** Supported motion types are `spin`, `osc`, `step`, `breathe`, `date` and `static`. New operating principles need their own logic.
6. **Self-contained.** The model, textures, descriptions and preview must live in the repository — no temporary links or resources that require authorization.
7. **Size.** Check GLB and texture sizes before committing. If the repository grows significantly, optimize geometry and images; GitHub Pages is not a file store for heavy source files.

After wiring a new model, verify the number of loaded parts, rotation centres, exploding, picking and that the console is free of errors. If the reconstruction accuracy differs, state that in the model metadata and in `CREDITS.md`.

## Roadmap

- [x] Slava 2414 — first model
- [ ] Next steps in [ROADMAP.md](ROADMAP.md): catalog infrastructure and English i18n ([#7](../../issues/7), [#8](../../issues/8)), then new calibers in order of fame and CAD availability — Слава 2428 ([#12](../../issues/12)), ETA/Unitas 6497 ([#9](../../issues/9)), ETA 2824-2 ([#10](../../issues/10)), Valjoux 7750 ([#11](../../issues/11)), Молния 3602 ([#13](../../issues/13)), Восток 2416 ([#14](../../issues/14)), Полёт 2609 ([#15](../../issues/15))

Suggestions for other calibers are welcome via an [issue](../../issues/new/choose).

## Pre-release checklist

```bash
npm ci
npm run build
npm run preview
```

Then check that:

- the model and all 88 parts load;
- camera rotation, exploding, part selection and animation controls work;
- DevTools shows no console errors and no 404 responses for the GLB, JSON, Draco or fonts;
- after publishing, the page survives a normal refresh at `/movement-atlas/`.

## Contributing

Bug reports, corrections to the movement's description and improvements are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the issue templates. If you have photographs or documentation that help improve the accuracy of the reconstruction, please open an issue.

## Credits and licenses

- Information sources, reconstruction limits and font licenses: [CREDITS.md](CREDITS.md).
- Fonts: Noto Sans and Noto Serif — [SIL Open Font License 1.1](https://openfontlicense.org/).
- 3D rendering: [Three.js](https://threejs.org/) (MIT); build tooling: [Vite](https://vite.dev/) (MIT); geometry compression: [Draco](https://google.github.io/draco/) (Apache-2.0).
- Brand names such as "Slava" are historical; Movement Atlas is an independent educational project and is not affiliated with any watch manufacturer.
