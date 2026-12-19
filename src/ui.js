const GROUPS = {
  all: 'Весь механизм',
  case: 'Платины и мосты',
  winding: 'Завод и барабаны',
  train: 'Колёсная система',
  escapement: 'Анкерный узел',
  balance: 'Баланс и спираль',
  hands: 'Циферблат и стрелки',
  calendar: 'Мгновенный календарь',
};

export class UI {
  constructor({ movement, explode, partNodes, picking, cameraAPI, getStats, onExplode }) {
    this.movement = movement;
    this.explode = explode;
    this.nodes = partNodes;
    this.picking = picking;
    this.cameraAPI = cameraAPI;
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
    document.getElementById('catalog-count').textContent = `КАТАЛОГ · ${this.nodes.size} ДЕТАЛЕЙ`;
    document.querySelector('#open-inspector span').textContent = String(this.nodes.size);
    document.getElementById('about-parts').textContent = String(this.nodes.size);
    document.getElementById('about-groups').textContent = String(Object.keys(GROUPS).length - 1);
    this.bindTransport();
    this.bindFilters();
    this.bindInspector();
    this.bindDialog();
    this.bindViews();

    this.explode.onChange = value => {
      const percent = Math.round(value * 100);
      this.explodeSlider.value = String(value);
      this.explodeSlider.style.setProperty('--range-progress', `${percent}%`);
      this.explodeValue.textContent = `${percent}%`;
      this.explodeButton.textContent = this.explode.target > 0.5 ? 'Собрать' : 'Разобрать';
      this.explodeButton.setAttribute('aria-pressed', String(this.explode.target > 0.5));
      document.getElementById('assembly-state').textContent = percent < 3
        ? 'Собрано'
        : percent > 97 ? 'Полная разборка' : `Разобрано на ${percent}%`;
      this.onExplode?.(value);
    };

    this.picking.onSelect = (canon, meta) => this.showSelection(canon, meta);
    this.picking.onClear = () => this.resetSelection();
    this.updatePlayButton();
    this.explode.set(0);
  }

  buildPartList() {
    const fragment = document.createDocumentFragment();
    for (const [canon, node] of this.nodes) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'part-item';
      button.dataset.canon = canon;
      button.dataset.group = node.meta.group;
      button.innerHTML = `<span>${node.meta.ru}</span><small>${node.meta.groupRu}</small>`;
      button.addEventListener('click', () => {
        this.picking.select(canon);
        this.toast(`Выбрано: ${node.meta.ru}`);
      });
      fragment.appendChild(button);
    }
    this.list.appendChild(fragment);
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
      this.toast('Механизм продвинут на один такт');
    });

    document.getElementById('date-step').addEventListener('click', () => {
      this.movement.advanceDate();
      this.toast('Календарь мгновенно переключён на одно деление');
    });

    document.getElementById('speed').addEventListener('change', event => {
      this.movement.setSpeed(Number(event.target.value));
      this.toast(`Скорость демонстрации: ${event.target.selectedOptions[0].textContent}`);
    });

    this.explodeSlider.addEventListener('input', event => {
      this.explode.set(Number(event.target.value));
    });

    this.explodeButton.addEventListener('click', () => {
      this.explode.setTarget(this.explode.target > 0.5 ? 0 : 1);
      this.explodeButton.textContent = this.explode.target > 0.5 ? 'Собрать' : 'Разобрать';
    });

    document.getElementById('reset').addEventListener('click', () => {
      this.explode.setTarget(0);
      this.movement.dateIndex = 0;
      this.movement.apply();
      this.search.value = '';
      this.filter('all');
      this.cameraAPI.setView('iso');
      this.toast('Модель возвращена к исходному виду');
    });
  }

  bindFilters() {
    for (const button of document.querySelectorAll('[data-group-filter]')) {
      const group = button.dataset.groupFilter;
      const count = group === 'all'
        ? this.nodes.size
        : [...this.nodes.values()].filter(node => node.meta.group === group).length;
      const counter = button.querySelector('b');
      if (counter) counter.textContent = String(count);
      button.addEventListener('click', () => this.filter(group));
    }
    this.mobileFilter.addEventListener('change', event => this.filter(event.target.value));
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
      const stats = this.getStats();
      document.getElementById('render-stats').textContent = `${stats.calls} вызовов отрисовки · ${stats.triangles.toLocaleString('ru-RU')} треугольников`;
      dialog.showModal();
    });
    dialog.querySelector('[data-close-dialog]').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {
      if (event.target === dialog) dialog.close();
    });
  }

  updatePlayButton() {
    this.playButton.textContent = this.movement.playing ? 'Пауза' : 'Продолжить';
    this.playButton.setAttribute('aria-pressed', String(!this.movement.playing));
    document.getElementById('movement-state').textContent = this.movement.playing ? 'Механизм работает' : 'Ход остановлен';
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
    for (const button of document.querySelectorAll('[data-group-filter]')) {
      const active = button.dataset.groupFilter === group;
      button.classList.toggle('on', active);
      button.setAttribute('aria-pressed', String(active));
    }
    this.mobileFilter.value = group;
    this.updateListVisibility();
  }

  updateListVisibility() {
    const query = this.search.value.trim().toLocaleLowerCase('ru');
    let shown = 0;
    for (const button of this.list.querySelectorAll('.part-item')) {
      const meta = this.nodes.get(button.dataset.canon).meta;
      const groupMatch = this.activeGroup === 'all' || meta.group === this.activeGroup;
      const textMatch = !query || `${meta.ru} ${meta.src} ${meta.groupRu}`.toLocaleLowerCase('ru').includes(query);
      button.hidden = !(groupMatch && textMatch);
      if (!button.hidden) shown += 1;
    }
    document.getElementById('no-results').hidden = shown !== 0;
  }

  showSelection(canon, meta) {
    this.selectedCanon = canon;
    document.getElementById('selected-group').textContent = meta.groupRu;
    document.getElementById('selected-name').textContent = meta.ru;
    document.getElementById('selected-desc').textContent = meta.desc;
    document.getElementById('selected-source').textContent = `${meta.src} · ${meta.tris.toLocaleString('ru-RU')} треугольников`;
    document.getElementById('selected-source').hidden = false;
    document.getElementById('clear-selection').hidden = false;
    document.getElementById('focus-selected').hidden = false;
    document.getElementById('selected-card').classList.add('has-selection');
    for (const button of this.list.querySelectorAll('.part-item')) {
      button.classList.toggle('selected', button.dataset.canon === canon);
      button.setAttribute('aria-pressed', String(button.dataset.canon === canon));
    }
  }

  resetSelection() {
    this.selectedCanon = null;
    document.getElementById('selected-group').textContent = GROUPS[this.activeGroup] || GROUPS.all;
    document.getElementById('selected-name').textContent = 'Выберите деталь';
    document.getElementById('selected-desc').textContent = 'Нажмите на деталь модели или на её название в каталоге, чтобы увидеть описание и назначение.';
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
