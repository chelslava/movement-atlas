# Roadmap / Дорожная карта

**English** · [Русский](#русский)

The atlas grows in phases: first the shared infrastructure, then new calibers in order of fame and CAD-reference availability. Every model is tracked as an issue; the phases below show the intended order. / Атлас развивается по фазам: сначала общая инфраструктура, затем новые калибры в порядке известности и наличия CAD-референсов.

## Phase 0 — First model ✅

- [x] **Slava 2414** — 88 parts, animated escapement, instant calendar ([live](https://chelslava.github.io/movement-atlas/))

## Phase 1 — Foundation (unlocks everything else)

- [x] [#7 Catalog infrastructure](https://github.com/chelslava/movement-atlas/issues/7) — `public/models/` layout, `models.json` manifest, model switcher, start page with previews, per-model deep links
- [x] [#8 i18n](https://github.com/chelslava/movement-atlas/issues/8) — English UI next to the Russian one, `?lang=` parameter, bilingual catalog descriptions, no external i18n dependencies

## Phase 2 — First new calibers, CAD-first

- [x] [#12 Слава 2428](https://github.com/chelslava/movement-atlas/issues/12) — cheapest meaningful add: the same platform as 2414; validates the catalog before the big calibers
- [x] [#9 ETA/Unitas 6497](https://github.com/chelslava/movement-atlas/issues/9) — the classic Swiss hand-wound caliber (schools, Panerai era, custom watches); rebuilt parametrically from the official ETA CT 6497-1 technical bulletin (`eta-6497`, small seconds at 9)
- [ ] [#10 ETA 2824-2](https://github.com/chelslava/movement-atlas/issues/10) — the most widespread Swiss automatic; open CAD reconstruction exists ([yepher/eta-2824-2-watch](https://github.com/yepher/eta-2824-2-watch), no license file — reference only)

## Phase 3 — Chronograph

- [ ] [#11 Valjoux/ETA 7750](https://github.com/chelslava/movement-atlas/issues/11) — the classic automatic chronograph; [GrabCAD references](https://grabcad.com/library/tag/7750); needs new motion types (clutch, heart-cam reset)

## Phase 4 — Soviet/Russian school

- [ ] [#13 Молния 3602](https://github.com/chelslava/movement-atlas/issues/13) — the Soviet pocket-watch legend; photo-based reconstruction
- [ ] [#14 Восток 2416](https://github.com/chelslava/movement-atlas/issues/14) — the Amphibia caliber; unique swinging-arm automatic winding
- [ ] [#15 Полёт 2609](https://github.com/chelslava/movement-atlas/issues/15) — the Sturmanskie/Gagarin caliber; first Soviet wrist chronometer platform

## Candidates / Кандидаты

Ракета 2609.НА · Заря 2009Б · Seiko NH35 · Miyota 9015 · Omega 321 (Lemania) · Patek Philippe 215. Suggest a caliber via an [issue](https://github.com/chelslava/movement-atlas/issues/new/choose).

## Model selection criteria

1. **Fame** — recognized worldwide and/or in Russia
2. **CAD reference** — published dimensions or CAD models speed up the reconstruction and improve accuracy
3. **Kinematic interest** — new motion types to animate (automatic winding, chronograph, different calendars)
4. **Diversity** — pocket, dive, chronograph, dress; USSR and Switzerland first

## CAD sourcing policy

- Third-party CAD (GrabCAD, Thingiverse, STLFinder, GitHub) is a **dimensional reference only**: licenses on such models almost never allow redistribution
- Geometry shipped in this repository is rebuilt parametrically (Blender generator, like `src/model_slava2414.py`) or reused only when the license explicitly permits it
- Sources and per-model accuracy notes are recorded in [CREDITS.md](CREDITS.md)

---

## Русский

Атлас растёт по фазам: сначала общая инфраструктура, потом новые калибры в порядке известности и наличия CAD-референса. Каждая модель ведётся как issue; фазы ниже задают порядок работ.

### Фаза 0 — Первая модель ✅

- [x] **Слава 2414** — 88 деталей, анимированный анкерный спуск, мгновенный календарь ([демо](https://chelslava.github.io/movement-atlas/))

### Фаза 1 — Фундамент (от него зависит всё остальное)

- [x] [#7 Инфраструктура каталога](https://github.com/chelslava/movement-atlas/issues/7) — схема `public/models/`, манифест `models.json`, переключатель моделей, стартовая страница с превью, постоянные ссылки на каждую модель
- [x] [#8 i18n](https://github.com/chelslava/movement-atlas/issues/8) — английский интерфейс рядом с русским, параметр `?lang=`, двуязычные описания деталей, без сторонних i18n-библиотек

### Фаза 2 — Первые новые калибры, сначала те, у которых есть CAD

- [x] [#12 Слава 2428](https://github.com/chelslava/movement-atlas/issues/12) — самое дешёвое расширение: та же платформа, что у 2414; проверяет каталог до больших калибров
- [x] [#9 ETA/Unitas 6497](https://github.com/chelslava/movement-atlas/issues/9) — классический швейцарский ручной калибр (часовые школы, эпоха Panerai, кастомные часы); параметрическая реконструкция по официальному бюллетеню ETA CT 6497-1 (`eta-6497`, малая секунда на 9 часах)
- [ ] [#10 ETA 2824-2](https://github.com/chelslava/movement-atlas/issues/10) — самый распространённый швейцарский автомат; есть открытая CAD-реконструкция (без файла лицензии — только как референс размеров)

### Фаза 3 — Хронограф

- [ ] [#11 Valjoux/ETA 7750](https://github.com/chelslava/movement-atlas/issues/11) — классический автоматический хронограф; референсы на GrabCAD; потребуются новые типы движения (муфта, сердечник сброса)

### Фаза 4 — Советская и российская школа

- [ ] [#13 Молния 3602](https://github.com/chelslava/movement-atlas/issues/13) — легенда советских карманных часов; реконструкция по фотографиям
- [ ] [#14 Восток 2416](https://github.com/chelslava/movement-atlas/issues/14) — калибр «Амфибии»; необычный автоподзавод качающейся вилкой
- [ ] [#15 Полёт 2609](https://github.com/chelslava/movement-atlas/issues/15) — калибр «Штурманска», часы Гагарина; первая советская платформа наручных хронометров

### Критерии выбора калибра

1. **Известность** — признан в мире и/или в России
2. **CAD-референс** — опубликованные размеры или CAD-модели ускоряют реконструкцию и повышают точность
3. **Кинематическая новизна** — новые типы движения для анимации (автоподзавод, хронограф, разные календари)
4. **Разнообразие** — карманные, дайверские, хронографы, классика; СССР и Швейцария первыми

### Правила работы с чужим CAD

- Чужой CAD (GrabCAD, Thingiverse, STLFinder, GitHub) — **только референс размеров**: лицензии таких моделей почти никогда не разрешают перераспространение
- Геометрия в репозитории перестраивается параметрически (генератор Blender, как `src/model_slava2414.py`) либо берётся целиком только при явно совместимой лицензии
- Источники и замечания о точности каждой модели фиксируются в [CREDITS.md](CREDITS.md)
