# Contributing / Участие в проекте

**English** · [Русский](#русский)

---

## English

Thank you for your interest in Movement Atlas! Bug reports, corrections to part descriptions, accuracy improvements and code contributions are all welcome.

### Reporting problems

Use the [issue templates](../../issues/new/choose). For a bug please include your browser and OS, whether WebGL works on [get.webgl.org](https://get.webgl.org/), the page URL (including query parameters) and any console errors from DevTools.

### Improving accuracy

The model is a reconstruction (see [CREDITS.md](CREDITS.md)). If you have photographs, a kinematic diagram or documentation that contradicts a part's shape, tooth count or description, open an issue with a link or an attached image and name the part (its key from `public/models/slava-2414/parts.json`).

### Development setup

```bash
npm ci
npm run dev
```

Node.js 24 is recommended. Before opening a pull request, make sure the production build passes and the app works:

```bash
npm run build
npm run preview
```

### Pull request guidelines

- Keep a pull request focused on one change.
- Do not commit `dist/` or `node_modules/`.
- Keep the site self-contained: no external CDNs, fonts or runtime requests.
- Mind the repository size: check GLB and texture sizes before committing.
- Files in `public/models/<id>/` (`model.glb`, `parts.json`) should be generated rather than edited by hand. Regenerate them from the corresponding generator (`src/model_slava2414.py`, `src/model_slava2428.py` or `src/model_eta6497.py`) and include the generator change in the same pull request. Add the model card and paths to `public/models/models.json` using relative paths.
- Put UI strings in both `src/i18n/ru.js` and `src/i18n/en.js` with identical keys; provide `en`/`descEn`/`groupEn` metadata alongside `ru`/`desc`/`groupRu` for model parts. Update both `README.md` and `README.ru.md` when user-facing text or workflows change.

---

## Русский

Спасибо за интерес к «Атласу механизмов»! Приветствуются сообщения об ошибках, исправления описаний деталей, улучшения точности модели и изменения кода.

### Сообщения о проблемах

Используйте [шаблоны обращений](../../issues/new/choose). Для ошибки укажите браузер и ОС, работает ли WebGL на [get.webgl.org](https://get.webgl.org/), адрес страницы (с параметрами запроса) и ошибки из консоли DevTools.

### Повышение точности

Модель — реконструкция (см. [CREDITS.md](CREDITS.md)). Если у вас есть фотографии, кинематическая схема или документация, противоречащие форме детали, числу зубьев или описанию, создайте issue со ссылкой или изображением и назовите деталь (её ключ из `public/models/slava-2414/parts.json`).

### Настройка окружения

```bash
npm ci
npm run dev
```

Рекомендуется Node.js 24. Перед созданием pull request убедитесь, что production-сборка проходит и приложение работает:

```bash
npm run build
npm run preview
```

### Правила для pull request

- Один pull request — одно изменение.
- Не добавляйте в коммиты `dist/` и `node_modules/`.
- Сайт должен оставаться автономным: без внешних CDN, шрифтов и сетевых запросов во время работы.
- Следите за размером репозитория: проверяйте размер GLB и текстур до коммита.
- Файлы в `public/models/<id>/` (`model.glb`, `parts.json`) должны создаваться генератором, а не правиться вручную. Их пересоздают соответствующим генератором (`src/model_slava2414.py`, `src/model_slava2428.py` или `src/model_eta6497.py`), и изменение генератора должно быть в том же pull request. Карточку модели и пути добавляйте в `public/models/models.json`, используя относительные пути.
- Строки интерфейса добавляйте сразу в `src/i18n/ru.js` и `src/i18n/en.js` с одинаковыми ключами; для деталей модели заполняйте `en`/`descEn`/`groupEn` рядом с `ru`/`desc`/`groupRu`. При изменении видимых текстов или сценариев работы обновляйте `README.md` и `README.ru.md`.
