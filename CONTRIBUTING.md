# Contributing / Участие в проекте

**English** · [Русский](#русский)

---

## English

Thank you for your interest in Movement Atlas! Bug reports, corrections to part descriptions, accuracy improvements and code contributions are all welcome.

### Reporting problems

Use the [issue templates](../../issues/new/choose). For a bug please include your browser and OS, whether WebGL works on [get.webgl.org](https://get.webgl.org/), the page URL (including query parameters) and any console errors from DevTools.

### Improving accuracy

The model is a reconstruction (see [CREDITS.md](CREDITS.md)). If you have photographs, a kinematic diagram or documentation that contradicts a part's shape, tooth count or description, open an issue with a link or an attached image and name the part (its key from `public/assets/slava2414_parts.json`).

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
- Changes to `public/assets/` (GLB, JSON, textures) should be regenerated from `src/model_slava2414.py` rather than edited by hand, and the generator change should be part of the same pull request.
- If you change visible text, update both languages in the documentation (`README.md` and `README.ru.md`).

---

## Русский

Спасибо за интерес к «Атласу механизмов»! Приветствуются сообщения об ошибках, исправления описаний деталей, улучшения точности модели и изменения кода.

### Сообщения о проблемах

Используйте [шаблоны обращений](../../issues/new/choose). Для ошибки укажите браузер и ОС, работает ли WebGL на [get.webgl.org](https://get.webgl.org/), адрес страницы (с параметрами запроса) и ошибки из консоли DevTools.

### Повышение точности

Модель — реконструкция (см. [CREDITS.md](CREDITS.md)). Если у вас есть фотографии, кинематическая схема или документация, противоречащие форме детали, числу зубьев или описанию, создайте issue со ссылкой или изображением и назовите деталь (её ключ из `public/assets/slava2414_parts.json`).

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
- Файлы в `public/assets/` (GLB, JSON, текстуры) следует пересоздавать из `src/model_slava2414.py`, а не править вручную; изменение генератора должно быть в том же pull request.
- При изменении видимых текстов обновляйте документацию на обоих языках (`README.md` и `README.ru.md`).
