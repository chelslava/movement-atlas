export const pluralForms = {
  parts: { one: 'деталь', few: 'детали', many: 'деталей' },
  models: { one: 'калибр', few: 'калибра', many: 'калибров' },
  triangles: { one: 'треугольник', few: 'треугольника', many: 'треугольников' },
  calls: { one: 'вызов отрисовки', few: 'вызова отрисовки', many: 'вызовов отрисовки' },
};

export function pluralRule(count) {
  const mod100 = Math.abs(count) % 100;
  const mod10 = mod100 % 10;
  if (mod100 > 10 && mod100 < 20) return 'many';
  if (mod10 === 1) return 'one';
  if (mod10 >= 2 && mod10 <= 4) return 'few';
  return 'many';
}

export default {
  'meta.catalogTitle': 'Атлас механизмов — интерактивные 3D-разборки калибров',
  'meta.catalogDescription': 'Интерактивные 3D-разборки механических часовых калибров в браузере: Слава 2414 с описанием и работой каждой детали.',
  'meta.modelTitle': '{title} — интерактивный разбор калибра',

  'loading.catalog': 'Загружаем атлас',
  'loading.catalogSubtitle': 'Локальные 3D-модели',
  'loading.model': 'Собираем {title}',
  'loading.modelSubtitle': '{parts} · локальная 3D-модель',

  'error.data': 'Не удалось загрузить данные',
  'error.retryHint': 'Проверьте соединение и попробуйте ещё раз.',
  'error.retry': 'Повторить',
  'error.manifestHttp': 'Каталог моделей: HTTP {status}',
  'error.manifestEmpty': 'В models.json нет ни одной модели',
  'error.partsHttp': 'Каталог деталей: HTTP {status}',
  'error.partsCount': 'Загружено {loaded} из {total} деталей калибра',

  'catalog.eyebrow': 'MOVEMENT ATLAS · АТЛАС МЕХАНИЗМОВ',
  'catalog.heroLead': 'Часовые механизмы',
  'catalog.heroEm': 'изнутри',
  'catalog.lead': 'Интерактивные 3D-разборки калибров: вращайте модель, разбирайте её по слоям, выбирайте детали и наблюдайте работу механизма.',
  'catalog.available': 'Доступные калибры',
  'catalog.modelsAria': 'Список доступных калибров',
  'catalog.defaultSubtitle': 'Интерактивный разбор калибра',
  'catalog.openModel': 'Открыть разборку',
  'catalog.imageAlt': '3D-модель калибра {title}',
  'catalog.missingModel': 'Калибр «{id}» не найден в каталоге. Выберите доступную модель ниже.',
  'catalog.footerOffline': 'Локальные 3D-модели · работа без внешних сервисов',
  'catalog.footerAccuracy': 'Визуальная и кинематическая реконструкция, не заводской CAD',
  'catalog.badge': '3D · {parts}',

  'brand.defaultOverline': 'МЕХАНИКА В ДЕТАЛЯХ',
  'brand.defaultTitle': 'Калибр',
  'brand.defaultSubtitle': 'Интерактивный разбор калибра',
  'brand.liveTitle': 'Состояние анимации',
  'brand.running': 'Механизм работает',
  'brand.stopped': 'Ход остановлен',

  'app.ariaLabel': 'Интерактивная трёхмерная реконструкция часового калибра',
  'canvas.ariaLabel': '3D-модель {title}: перетаскивайте для вращения, нажимайте на детали для выбора',

  'nav.ariaLabel': 'Ракурс модели и выбор калибра',
  'nav.caliber': 'Калибр',
  'nav.modelSelectAria': 'Выбор калибра',
  'nav.iso': 'Объём',
  'nav.top': 'Механизм',
  'nav.dial': 'Циферблат',
  'nav.side': 'Сбоку',
  'nav.catalog': 'Все калибры',
  'nav.about': 'О модели',

  'lang.label': 'Язык',
  'lang.selectAria': 'Язык интерфейса / Interface language',
  'lang.title': 'Язык интерфейса / Interface language',

  'filter.ariaLabel': 'Фильтр по узлам',
  'filter.title': 'УЗЛЫ МЕХАНИЗМА',
  'filter.all': 'Весь механизм',
  'filter.note': 'Остальные детали останутся полупрозрачными.',

  'inspector.ariaLabel': 'Каталог и описание деталей',
  'inspector.title': 'Устройство',
  'inspector.catalogCount': 'КАТАЛОГ · {parts}',
  'inspector.closeAria': 'Скрыть каталог',
  'inspector.open': 'Детали',
  'inspector.searchLabel': 'Найти деталь',
  'inspector.searchPlaceholder': 'Например, баланс',
  'inspector.listAria': 'Список деталей',
  'inspector.noResults': 'По вашему запросу ничего не найдено.',

  'selected.clear': 'Снять выбор',
  'selected.promptName': 'Выберите деталь',
  'selected.promptDesc': 'Нажмите на деталь модели или на её название в каталоге, чтобы увидеть описание и назначение.',
  'selected.focus': 'Приблизить деталь',
  'selected.source': '{src} · {triangles}',

  'readout.caption': 'визуальная реконструкция калибра',
  'readout.assembled': 'Собрано',
  'readout.fullExplode': 'Полная разборка',
  'readout.partialExplode': 'Разобрано на {percent}%',

  'deck.ariaLabel': 'Управление разборкой и ходом',
  'deck.assemble': 'Собрать',
  'deck.explode': 'Разобрать',
  'deck.sliderLeft': 'Сборка',
  'deck.sliderRight': 'Разборка',
  'deck.sliderAria': 'Степень разнесения механизма',
  'transport.pause': 'Пауза',
  'transport.resume': 'Продолжить',
  'transport.step': 'Один такт',
  'transport.date': 'Дата +1',
  'transport.dateTitle': 'Мгновенно переключить календарь на одно деление',
  'transport.day': 'День +1',
  'transport.dayTitle': 'Плавно переключить день недели',
  'toast.day': 'День недели меняется плавно — около 40 минут в реальном механизме',
  'transport.speed': 'Скорость',
  'transport.speed01': '0,1×',
  'transport.speed05': '0,5×',
  'transport.group': 'Узел',
  'transport.reset': 'Сбросить',
  'hint.rotate': 'Вращение — перетаскивание',
  'hint.zoom': 'Масштаб — колесо или щипок',
  'hint.select': 'Выбор — нажатие на деталь',

  'about.ariaLabel': 'Описание 3D-модели',
  'about.label': 'О 3D-МОДЕЛИ',
  'about.closeAria': 'Закрыть',
  'about.catalogSummary': 'В модели {parts}. Они объединены в функциональные узлы — фильтры доступны на панели узлов и в нижней панели управления.',
  'about.defaultHeading': '{title} — визуальная реконструкция',
  'about.renderStats': '{calls} вызовов отрисовки · {triangles}',

  'toast.selected': 'Выбрано: {name}',
  'toast.step': 'Механизм продвинут на один такт',
  'toast.date': 'Календарь мгновенно переключён на одно деление',
  'toast.speed': 'Скорость демонстрации: {speed}',
  'toast.reset': 'Модель возвращена к исходному виду',
  'toast.focus': 'Фокус: {name}',
};
