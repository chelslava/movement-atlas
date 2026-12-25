import { formatModelCount, formatPartsCount, getLanguage, t } from './i18n/index.js';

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
  if (!response.ok) throw new Error(t('error.manifestHttp', { status: response.status }));
  const manifest = await response.json();
  if (!Array.isArray(manifest.models) || manifest.models.length === 0) {
    throw new Error(t('error.manifestEmpty'));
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

export function localizeModel(model, lang = getLanguage()) {
  const override = model.i18n?.[lang] || {};
  return {
    ...model,
    ...override,
    about: {
      ...(model.about || {}),
      ...(override.about || {}),
    },
  };
}

export function modelHref(id) {
  const url = new URL(location.href);
  url.search = '';
  url.hash = '';
  if (id) url.searchParams.set('model', id);
  url.searchParams.set('lang', getLanguage());
  return url.href;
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

  document.getElementById('catalog-models-count').textContent = formatModelCount(manifest.models.length);

  const notice = document.getElementById('catalog-notice');
  notice.hidden = true;
  if (missingModel) {
    notice.textContent = t('catalog.missingModel', { id: missingModel });
    notice.hidden = false;
  }

  const grid = document.getElementById('model-grid');
  grid.replaceChildren();
  manifest.models.forEach((model, index) => {
    const localized = localizeModel(model);
    const card = document.createElement('a');
    card.className = 'model-card';
    card.href = modelHref(model.id);
    card.dataset.modelCard = model.id;

    const media = document.createElement('div');
    media.className = 'model-card-media';
    const image = document.createElement('img');
    image.src = assetUrl(model.preview);
    image.alt = t('catalog.imageAlt', { title: localized.title });
    image.loading = index === 0 ? 'eager' : 'lazy';
    image.width = 960;
    image.height = 540;
    media.appendChild(image);
    appendTextElement(media, 'span', 'model-card-badge', t('catalog.badge', { parts: formatPartsCount(localized.partsCount || 0) }));

    const body = document.createElement('div');
    body.className = 'model-card-body';
    appendTextElement(body, 'p', 'model-card-overline', localized.subtitle || t('catalog.defaultSubtitle'));
    appendTextElement(body, 'h3', 'model-card-title', localized.title);
    appendTextElement(body, 'p', 'model-card-description', localized.description || '');

    const tags = document.createElement('div');
    tags.className = 'model-card-tags';
    for (const tag of localized.tags || []) {
      appendTextElement(tags, 'span', '', tag);
    }
    body.appendChild(tags);

    const action = appendTextElement(body, 'span', 'model-card-action', t('catalog.openModel'));
    const arrow = appendTextElement(action, 'span', 'model-card-arrow', '→');
    arrow.setAttribute('aria-hidden', 'true');

    card.append(media, body);
    grid.appendChild(card);
  });
}
