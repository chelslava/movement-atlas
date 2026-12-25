import {
  formatPartsCount,
  formatTriangles,
  formatUnit,
  getLanguage,
  groupName,
  partDescription,
  partName,
  subscribeLanguage,
  t,
} from './i18n/index.js';
import { localizeModel, modelHref } from './catalog.js';

export class UI {
  constructor({ movement, explode, partNodes, picking, cameraAPI, manifest, model, groups, getStats, onExplode }) {
    this.movement = movement;
    this.explode = explode;
    this.nodes = partNodes;
    this.picking = picking;
    this.cameraAPI = cameraAPI;
    this.manifest = manifest || { models: [model] };
    this.model = model;
    this.groups = groups || [{ id: 'all' }];
    this.groupLabels = new Map();
    this.groupButtons = new Map();
    this.groupOptions = new Map();
    this.getStats = getStats;
    this.onExplode = onExplode;
    this.activeGroup = 'all';
    this.selectedCanon = null;

    this.playButton = document.getElementById('play');
    this.explodeSlider = document.getElementById('explode');
    this.explodeValue = document.getElementById('explode-value');
    this.explodeButton = document.getElementById('toggle-explode');
    this.search = document.getElementById('part-search');
    this.list = document.getElementById('parts-list');
    this.mobileFilter = document.getElementById('mobile-filter');
    this.toastTimer = null;

    this.buildPartList();
    this.buildGroupFilters();
    this.configureModel();
    const hasDate = [...this.nodes.values()].some(node => node.meta.motion?.type === 'date');
    document.getElementById('date-step').hidden = !hasDate;
    const hasDay = [...this.nodes.values()].some(node => node.meta.motion?.type === 'day');
    document.getElementById('day-step').hidden = !hasDay;
    this.bindTransport();
    this.bindInspector();
    this.bindDialog();
    this.bindViews();

    this.explode.onChange = value => this.renderExplodeState(value);
    this.picking.onSelect = (canon, meta) => this.showSelection(canon, meta);
    this.picking.onClear = () => this.resetSelection();
    this.unsubscribeLanguage = subscribeLanguage(() => this.refreshLanguage());

    this.refreshLanguage();
    this.explode.set(0);
  }

  groupLabel(group) {
    if (group.id === 'all') return t('filter.all');
    const sample = [...this.nodes.values()].find(node => node.meta.group === group.id);
    return sample ? groupName(sample.meta) : group.id;
  }

  configureModel() {
    const modelSelect = document.getElementById('model-select');
    modelSelect.replaceChildren();
    for (const entry of this.manifest.models) {
      const option = document.createElement('option');
      option.value = entry.id;
      modelSelect.appendChild(option);
    }
    modelSelect.value = this.model.id;
    modelSelect.addEventListener('change', () => {
      if (modelSelect.value && modelSelect.value !== this.model.id) {
        location.assign(modelHref(modelSelect.value));
      }
    });
    this.refreshModelControls();
  }

  refreshModelControls() {
    const modelSelect = document.getElementById('model-select');
    for (const option of modelSelect.options) {
      const entry = this.manifest.models.find(item => item.id === option.value);
      if (entry) option.textContent = localizeModel(entry).title;
    }
    modelSelect.value = this.model.id;
    document.getElementById('catalog-link').href = modelHref(null);
  }

  renderAbout() {
    const localized = localizeModel(this.model);
    const about = localized.about || {};
    document.getElementById('about-title').textContent = about.heading || t('about.defaultHeading', { title: localized.title });
    document.getElementById('about-summary').textContent = about.summary || localized.description || '';

    const facts = document.getElementById('about-facts');
    facts.replaceChildren();
    facts.hidden = !(about.facts || []).length;
    for (const fact of about.facts || []) {
      const item = document.createElement('div');
      const value = document.createElement('strong');
      const label = document.createElement('span');
      value.textContent = fact.value;
      label.textContent = fact.label;
      item.append(value, label);
      facts.appendChild(item);
    }

    document.getElementById('about-catalog-summary').textContent = t('about.catalogSummary', {
      parts: formatPartsCount(this.nodes.size),
    });

    const sections = document.getElementById('about-sections');
    sections.replaceChildren();
    for (const section of about.sections || []) {
      const block = document.createElement('section');
      block.className = 'about-section';
      const heading = document.createElement('h3');
      const text = document.createElement('p');
      heading.textContent = section.title;
      text.textContent = section.text;
      block.append(heading, text);
      sections.appendChild(block);
    }

    const links = document.getElementById('about-links');
    links.replaceChildren();
    links.hidden = !(about.links || []).length;
    for (const link of about.links || []) {
      const anchor = document.createElement('a');
      anchor.href = link.url;
      anchor.target = '_blank';
      anchor.rel = 'noreferrer';
      anchor.textContent = link.label;
      links.appendChild(anchor);
    }
  }

  buildGroupFilters() {
    const list = document.getElementById('filter-list');
    list.replaceChildren();
    this.mobileFilter.replaceChildren();
    this.groupButtons.clear();
    this.groupOptions.clear();

    for (const group of this.groups) {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.groupFilter = group.id;
      const label = document.createElement('span');
      const count = document.createElement('b');
      button.append(label, count);
      button.addEventListener('click', () => this.filter(group.id));
      list.appendChild(button);
      this.groupButtons.set(group.id, button);

      const option = document.createElement('option');
      option.value = group.id;
      this.mobileFilter.appendChild(option);
      this.groupOptions.set(group.id, option);
    }
    this.mobileFilter.addEventListener('change', event => this.filter(event.target.value));
    this.refreshGroupFilters();
  }

  refreshGroupFilters() {
    for (const group of this.groups) {
      const label = this.groupLabel(group);
      this.groupLabels.set(group.id, label);
      const button = this.groupButtons.get(group.id);
      const count = group.id === 'all'
        ? this.nodes.size
        : [...this.nodes.values()].filter(node => node.meta.group === group.id).length;
      button.querySelector('span').textContent = label;
      button.querySelector('b').textContent = String(count);
      button.classList.toggle('on', group.id === this.activeGroup);
      button.setAttribute('aria-pressed', String(group.id === this.activeGroup));
      this.groupOptions.get(group.id).textContent = label;
    }
    this.mobileFilter.value = this.activeGroup;
  }

  buildPartList() {
    const fragment = document.createDocumentFragment();
    this.list.replaceChildren();
    for (const [canon, node] of this.nodes) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'part-item';
      button.dataset.canon = canon;
      button.dataset.group = node.meta.group;
      const name = document.createElement('span');
      name.className = 'part-item-name';
      const group = document.createElement('small');
      group.className = 'part-item-group';
      button.append(name, group);
      button.addEventListener('click', () => {
        this.picking.select(canon);
        this.toast(t('toast.selected', { name: partName(node.meta) }));
      });
      fragment.appendChild(button);
    }
    this.list.appendChild(fragment);
    this.refreshPartList();
  }

  refreshPartList() {
    for (const button of this.list.querySelectorAll('.part-item')) {
      const meta = this.nodes.get(button.dataset.canon).meta;
      button.querySelector('.part-item-name').textContent = partName(meta);
      button.querySelector('.part-item-group').textContent = this.groupLabels.get(meta.group) || groupName(meta);
      const selected = button.dataset.canon === this.selectedCanon;
      button.classList.toggle('selected', selected);
      button.setAttribute('aria-pressed', String(selected));
    }
  }

  updateCatalogCounts() {
    document.getElementById('catalog-count').textContent = t('inspector.catalogCount', {
      parts: formatPartsCount(this.nodes.size).toUpperCase(),
    });
    document.getElementById('open-inspector-count').textContent = String(this.nodes.size);
  }

  refreshLanguage() {
    this.refreshModelControls();
    this.renderAbout();
    this.refreshGroupFilters();
    this.refreshPartList();
    this.updateCatalogCounts();
    this.updatePlayButton();
    this.renderExplodeState(this.explode.value);
    if (this.selectedCanon && this.nodes.has(this.selectedCanon)) {
      this.renderSelection(this.nodes.get(this.selectedCanon).meta);
    } else {
      this.resetSelection();
    }
    this.updateListVisibility();
    if (document.getElementById('about-dialog').open) this.updateRenderStats();
  }

  bindTransport() {
    this.playButton.addEventListener('click', () => {
      this.movement.toggle();
      this.updatePlayButton();
    });

    document.getElementById('step').addEventListener('click', () => {
      this.movement.playing = false;
      this.movement.stepOnce();
      this.updatePlayButton();
      this.toast(t('toast.step'));
    });

    document.getElementById('date-step').addEventListener('click', () => {
      this.movement.advanceDate();
      this.toast(t('toast.date'));
    });

    document.getElementById('day-step').addEventListener('click', () => {
      this.movement.advanceDay();
      this.toast(t('toast.day'));
    });

    document.getElementById('speed').addEventListener('change', event => {
      this.movement.setSpeed(Number(event.target.value));
      this.toast(t('toast.speed', { speed: event.target.selectedOptions[0].textContent }));
    });

    this.explodeSlider.addEventListener('input', event => {
      this.explode.set(Number(event.target.value));
    });

    this.explodeButton.addEventListener('click', () => {
      this.explode.setTarget(this.explode.target > 0.5 ? 0 : 1);
      this.explodeButton.textContent = this.explode.target > 0.5 ? t('deck.assemble') : t('deck.explode');
    });

    document.getElementById('reset').addEventListener('click', () => {
      this.explode.setTarget(0);
      this.movement.resetCalendar();
      this.search.value = '';
      this.filter('all');
      this.cameraAPI.setView('iso');
      this.toast(t('toast.reset'));
    });
  }

  bindViews() {
    for (const button of document.querySelectorAll('[data-view]')) {
      button.addEventListener('click', () => this.cameraAPI.setView(button.dataset.view));
    }
  }

  bindInspector() {
    this.search.addEventListener('input', () => this.updateListVisibility());
    document.getElementById('clear-selection').addEventListener('click', () => this.picking.clear());
    document.getElementById('focus-selected').addEventListener('click', () => {
      if (this.selectedCanon) this.cameraAPI.focusPart(this.selectedCanon);
    });
    document.getElementById('close-inspector').addEventListener('click', () => {
      document.body.classList.add('inspector-hidden');
      document.getElementById('open-inspector').focus();
    });
    document.getElementById('open-inspector').addEventListener('click', () => {
      document.body.classList.remove('inspector-hidden');
      this.search.focus();
    });
  }

  bindDialog() {
    const dialog = document.getElementById('about-dialog');
    document.getElementById('about-button').addEventListener('click', () => {
      this.updateRenderStats();
      dialog.showModal();
    });
    dialog.querySelector('[data-close-dialog]').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {
      if (event.target === dialog) dialog.close();
    });
  }

  updateRenderStats() {
    const stats = this.getStats();
    document.getElementById('render-stats').textContent = t('about.renderStats', {
      calls: formatUnit('calls', stats.calls),
      triangles: formatTriangles(stats.triangles),
    });
  }

  renderExplodeState(value) {
    const percent = Math.round(value * 100);
    this.explodeSlider.value = String(value);
    this.explodeSlider.style.setProperty('--range-progress', `${percent}%`);
    this.explodeValue.textContent = `${percent}%`;
    const isExploded = this.explode.target > 0.5;
    this.explodeButton.textContent = isExploded ? t('deck.assemble') : t('deck.explode');
    this.explodeButton.setAttribute('aria-pressed', String(isExploded));
    document.getElementById('assembly-state').textContent = percent < 3
      ? t('readout.assembled')
      : percent > 97 ? t('readout.fullExplode') : t('readout.partialExplode', { percent });
    this.onExplode?.(value);
  }

  updatePlayButton() {
    this.playButton.textContent = this.movement.playing ? t('transport.pause') : t('transport.resume');
    this.playButton.setAttribute('aria-pressed', String(!this.movement.playing));
    document.getElementById('movement-state').textContent = this.movement.playing ? t('brand.running') : t('brand.stopped');
    document.getElementById('movement-dot').classList.toggle('paused', !this.movement.playing);
  }

  setSpeed(value) {
    this.movement.setSpeed(value);
    document.getElementById('speed').value = String(value);
  }

  setViewActive(view) {
    for (const button of document.querySelectorAll('[data-view]')) {
      const active = button.dataset.view === view;
      button.classList.toggle('on', active);
      button.setAttribute('aria-pressed', String(active));
    }
  }

  filter(group) {
    this.activeGroup = group;
    this.picking.clear();
    for (const { mesh, meshes, meta } of this.nodes.values()) {
      const visible = group === 'all' || meta.group === group;
      for (const partMesh of meshes || [mesh]) {
        const material = partMesh.material;
        partMesh.userData.dimmed = !visible;
        material.transparent = !visible;
        material.opacity = visible ? 1 : 0.055;
        material.depthWrite = visible;
        material.needsUpdate = true;
      }
    }
    for (const [id, button] of this.groupButtons) {
      const active = id === group;
      button.classList.toggle('on', active);
      button.setAttribute('aria-pressed', String(active));
    }
    this.mobileFilter.value = group;
    if (!this.selectedCanon) {
      document.getElementById('selected-group').textContent = this.groupLabels.get(group) || t('filter.all');
    }
    this.updateListVisibility();
  }

  updateListVisibility() {
    const query = this.search.value.trim().toLocaleLowerCase(getLanguage());
    let shown = 0;
    for (const button of this.list.querySelectorAll('.part-item')) {
      const meta = this.nodes.get(button.dataset.canon).meta;
      const groupMatch = this.activeGroup === 'all' || meta.group === this.activeGroup;
      const haystack = `${meta.ru} ${meta.en || ''} ${meta.src} ${meta.groupRu} ${meta.groupEn || ''}`;
      const textMatch = !query || haystack.toLocaleLowerCase(getLanguage()).includes(query);
      button.hidden = !(groupMatch && textMatch);
      if (!button.hidden) shown += 1;
    }
    document.getElementById('no-results').hidden = shown !== 0;
  }

  showSelection(canon, meta) {
    this.selectedCanon = canon;
    this.renderSelection(meta);
    for (const button of this.list.querySelectorAll('.part-item')) {
      const selected = button.dataset.canon === canon;
      button.classList.toggle('selected', selected);
      button.setAttribute('aria-pressed', String(selected));
    }
  }

  renderSelection(meta) {
    document.getElementById('selected-group').textContent = this.groupLabels.get(meta.group) || groupName(meta);
    document.getElementById('selected-name').textContent = partName(meta);
    document.getElementById('selected-desc').textContent = partDescription(meta);
    document.getElementById('selected-source').textContent = t('selected.source', {
      src: meta.src,
      triangles: formatTriangles(meta.tris),
    });
    document.getElementById('selected-source').hidden = false;
    document.getElementById('clear-selection').hidden = false;
    document.getElementById('focus-selected').hidden = false;
    document.getElementById('selected-card').classList.add('has-selection');
  }

  resetSelection() {
    this.selectedCanon = null;
    document.getElementById('selected-group').textContent = this.groupLabels.get(this.activeGroup) || t('filter.all');
    document.getElementById('selected-name').textContent = t('selected.promptName');
    document.getElementById('selected-desc').textContent = t('selected.promptDesc');
    document.getElementById('selected-source').hidden = true;
    document.getElementById('clear-selection').hidden = true;
    document.getElementById('focus-selected').hidden = true;
    document.getElementById('selected-card').classList.remove('has-selection');
    for (const button of this.list.querySelectorAll('.part-item')) {
      button.classList.remove('selected');
      button.setAttribute('aria-pressed', 'false');
    }
  }

  toast(message) {
    const element = document.getElementById('toast');
    element.textContent = message;
    element.classList.add('visible');
    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => element.classList.remove('visible'), 1800);
  }
}
