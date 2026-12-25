const rawBaseUrl = import.meta.env.BASE_URL || './';
const baseUrl = rawBaseUrl.endsWith('/') ? rawBaseUrl : `${rawBaseUrl}/`;

const LEGACY_SCENE_PARAMS = [
  'view', 'explode', 'filter', 'select', 'speed', 'pause', 't', 'capture',
];

export function assetUrl(path) {
  const relativePath = String(path).replace(/^(?:\.\/|\/)+/, '');
  return `${baseUrl}${relativePath}`;
}

export async function fetchManifest() {
  const response = await fetch(assetUrl('models/models.json'));
  if (!response.ok) throw new Error(`Каталог моделей: HTTP ${response.status}`);
  const manifest = await response.json();
  if (!Array.isArray(manifest.models) || manifest.models.length === 0) {
    throw new Error('В models.json нет ни одной модели');
  }
  return manifest;
}

export function resolveRoute(manifest, search = location.search) {
  const params = new URLSearchParams(search);
  if (params.has('model') && params.get('model')) {
    const id = params.get('model');
    const model = manifest.models.find(item => item.id === id);
    return model
      ? { mode: 'model', model }
      : { mode: 'catalog', missingModel: id };
  }
  if (LEGACY_SCENE_PARAMS.some(key => params.has(key))) {
    const fallbackId = manifest.defaultModel || 'slava-2414';
    const model = manifest.models.find(item => item.id === fallbackId) || manifest.models[0];
    return { mode: 'model', model, legacy: true };
  }
  return { mode: 'catalog' };
}

export function modelHref(id) {
  const url = new URL(location.href);
  url.search = '';
  url.hash = '';
  if (id) url.searchParams.set('model', id);
  return url.href;
}

export function pluralizeRu(count, forms) {
  const mod100 = Math.abs(count) % 100;
  const mod10 = mod100 % 10;
  const index = mod100 > 10 && mod100 < 20
    ? 2
    : mod10 === 1 ? 0 : mod10 >= 2 && mod10 <= 4 ? 1 : 2;
  return `${count} ${forms[index]}`;
}

export function formatPartsCount(count) {
  return pluralizeRu(count, ['деталь', 'детали', 'деталей']);
}

function appendTextElement(parent, tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.textContent = text;
  parent.appendChild(element);
  return element;
}

export function renderCatalog(manifest, missingModel = '') {
  document.body.classList.add('catalog-mode');
  document.body.dataset.route = 'catalog';
  const page = document.getElementById('catalog-page');
  page.hidden = false;

  const countLabel = pluralizeRu(manifest.models.length, ['калибр', 'калибра', 'калибров']);
  document.getElementById('catalog-models-count').textContent = countLabel;

  const notice = document.getElementById('catalog-notice');
  if (missingModel) {
    notice.textContent = `Калибр «${missingModel}» не найден в каталоге. Выберите доступную модель ниже.`;
    notice.hidden = false;
  }

  const grid = document.getElementById('model-grid');
  grid.replaceChildren();
  manifest.models.forEach((model, index) => {
    const card = document.createElement('a');
    card.className = 'model-card';
    card.href = modelHref(model.id);
    card.dataset.modelCard = model.id;

    const media = document.createElement('div');
    media.className = 'model-card-media';
    const image = document.createElement('img');
    image.src = assetUrl(model.preview);
    image.alt = `3D-модель калибра ${model.title}`;
    image.loading = index === 0 ? 'eager' : 'lazy';
    image.width = 960;
    image.height = 540;
    media.appendChild(image);
    appendTextElement(media, 'span', 'model-card-badge', `3D · ${formatPartsCount(model.partsCount || 0)}`);

    const body = document.createElement('div');
    body.className = 'model-card-body';
    appendTextElement(body, 'p', 'model-card-overline', model.subtitle || 'Интерактивный разбор калибра');
    appendTextElement(body, 'h3', 'model-card-title', model.title);
    appendTextElement(body, 'p', 'model-card-description', model.description || '');

    const tags = document.createElement('div');
    tags.className = 'model-card-tags';
    for (const tag of model.tags || []) {
      appendTextElement(tags, 'span', '', tag);
    }
    body.appendChild(tags);

    const action = appendTextElement(body, 'span', 'model-card-action', 'Открыть разборку');
    appendTextElement(action, 'span', 'model-card-arrow', '→');

    card.append(media, body);
    grid.appendChild(card);
  });
}
