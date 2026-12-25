import ru, { pluralForms as ruPlural, pluralRule as ruPluralRule } from './ru.js';
import en, { pluralForms as enPlural, pluralRule as enPluralRule } from './en.js';

export const LANGUAGE_STORAGE_KEY = 'movement-atlas.lang';
export const SUPPORTED_LANGUAGES = [
  { id: 'ru', shortLabel: 'RU', label: 'Русский' },
  { id: 'en', shortLabel: 'EN', label: 'English' },
];

const dictionaries = { ru, en };
const pluralForms = { ru: ruPlural, en: enPlural };
const pluralRules = { ru: ruPluralRule, en: enPluralRule };
const listeners = new Set();
let currentLanguage = 'ru';
let initialized = false;

export function normalizeLanguage(value) {
  if (typeof value !== 'string') return null;
  const base = value.trim().toLowerCase().split(/[-_]/)[0];
  return dictionaries[base] ? base : null;
}

function readStorage(storage) {
  try {
    return storage?.getItem(LANGUAGE_STORAGE_KEY) || null;
  } catch {
    return null;
  }
}

function writeStorage(value) {
  try {
    localStorage.setItem(LANGUAGE_STORAGE_KEY, value);
  } catch {
  }
}

export function resolveInitialLanguage({
  search = location.search,
  browserLanguages = [navigator.language],
  storage,
} = {}) {
  const paramLang = normalizeLanguage(new URLSearchParams(search).get('lang'));
  if (paramLang) return paramLang;

  const storedLang = normalizeLanguage(readStorage(storage ?? (typeof localStorage === 'undefined' ? null : localStorage)));
  if (storedLang) return storedLang;

  for (const candidate of browserLanguages || []) {
    const browserLang = normalizeLanguage(candidate);
    if (browserLang) return browserLang;
  }
  return 'en';
}

export function getLanguage() {
  return currentLanguage;
}

export function t(key, params = {}) {
  const template = dictionaries[currentLanguage][key] ?? dictionaries.ru[key] ?? key;
  if (typeof template !== 'string') return template;
  return template.replace(/\{(\w+)\}/g, (_, name) => String(params[name] ?? `{${name}}`));
}

function pluralForm(type, count) {
  return pluralForms[currentLanguage][type][pluralRules[currentLanguage](count)];
}

export function formatNumber(value) {
  return Number(value).toLocaleString(currentLanguage === 'ru' ? 'ru-RU' : 'en-US');
}

export function formatUnit(type, count) {
  return `${formatNumber(count)} ${pluralForm(type, count)}`;
}

export function formatPartsCount(count) {
  return formatUnit('parts', count);
}

export function formatModelCount(count) {
  return formatUnit('models', count);
}

export function formatTriangles(count) {
  return formatUnit('triangles', count);
}

function languageSuffix(lang) {
  return lang.charAt(0).toUpperCase() + lang.slice(1);
}

export function partName(meta, lang = currentLanguage) {
  if (lang === 'ru') return meta.ru;
  return meta.i18n?.[lang]?.name || meta[lang] || meta.ru;
}

export function partDescription(meta, lang = currentLanguage) {
  if (lang === 'ru') return meta.desc;
  return meta.i18n?.[lang]?.desc || meta[`desc${languageSuffix(lang)}`] || meta.desc;
}

export function groupName(meta, lang = currentLanguage) {
  if (lang === 'ru') return meta.groupRu;
  return meta.i18n?.[lang]?.group || meta[`group${languageSuffix(lang)}`] || meta.groupRu;
}

export function applyStaticTranslations(root = document) {
  document.documentElement.lang = currentLanguage;
  for (const element of root.querySelectorAll('[data-i18n]')) {
    element.textContent = t(element.dataset.i18n);
  }
  for (const element of root.querySelectorAll('[data-i18n-attr]')) {
    for (const binding of element.dataset.i18nAttr.split(';')) {
      const separator = binding.indexOf(':');
      if (separator === -1) continue;
      const attribute = binding.slice(0, separator).trim();
      const key = binding.slice(separator + 1).trim();
      if (attribute && key) element.setAttribute(attribute, t(key));
    }
  }
  for (const select of document.querySelectorAll('[data-language-select]')) {
    select.value = currentLanguage;
  }
}

export function subscribeLanguage(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function setLanguage(lang, { updateUrl = true, persist = true } = {}) {
  const normalized = normalizeLanguage(lang);
  if (!normalized) return false;
  currentLanguage = normalized;
  if (persist) writeStorage(normalized);
  if (updateUrl && typeof location !== 'undefined' && typeof history !== 'undefined') {
    const url = new URL(location.href);
    url.searchParams.set('lang', normalized);
    history.replaceState(history.state, '', url.href);
  }
  applyStaticTranslations();
  for (const listener of listeners) listener(normalized);
  return true;
}

export function initI18n() {
  if (!initialized) {
    currentLanguage = resolveInitialLanguage();
    writeStorage(currentLanguage);
    for (const select of document.querySelectorAll('[data-language-select]')) {
      if (select.dataset.languageBound === 'true') continue;
      select.dataset.languageBound = 'true';
      for (const language of SUPPORTED_LANGUAGES) {
        const option = document.createElement('option');
        option.value = language.id;
        option.textContent = language.shortLabel;
        option.title = language.label;
        select.appendChild(option);
      }
      select.value = currentLanguage;
      select.addEventListener('change', () => setLanguage(select.value));
    }
    initialized = true;
  }
  applyStaticTranslations();
}
