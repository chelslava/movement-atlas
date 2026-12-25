import './style.css';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Movement } from './movement.js';
import { Explode } from './explode.js';
import { Picking } from './picking.js';
import { UI } from './ui.js';
import { assetUrl, fetchManifest, localizeModel, renderCatalog, resolveRoute } from './catalog.js';
import {
  formatPartsCount,
  getLanguage,
  initI18n,
  partName,
  subscribeLanguage,
  t,
} from './i18n/index.js';

initI18n();

const query = new URLSearchParams(location.search);
const captureMode = query.has('capture') || query.has('t');

function applyCatalogChrome() {
  document.title = t('meta.catalogTitle');
  document.querySelector('meta[name="description"]').setAttribute('content', t('meta.catalogDescription'));
}

async function bootstrap() {
  const manifest = await fetchManifest();
  const route = resolveRoute(manifest);
  const loading = document.getElementById('loading');

  if (route.mode === 'catalog') {
    applyCatalogChrome();
    renderCatalog(manifest, route.missingModel);
    subscribeLanguage(() => {
      applyCatalogChrome();
      renderCatalog(manifest, route.missingModel);
    });
    loading.remove();
    window.__manifest = manifest;
    window.__ready = true;
    window.__CATALOG_READY__ = true;
    return;
  }

  const modelEntry = route.model;
  document.body.dataset.route = 'model';
  document.body.dataset.model = modelEntry.id;
  let modelCanvas = null;
  const updateModelChrome = () => {
    const localized = localizeModel(modelEntry, getLanguage());
    document.title = t('meta.modelTitle', { title: localized.title });
    document.querySelector('meta[name="description"]').setAttribute('content', localized.description || document.title);
    document.getElementById('brand-overline').textContent = localized.overline || t('brand.defaultOverline');
    document.getElementById('brand-title').textContent = localized.shortTitle || localized.title;
    document.getElementById('brand-subtitle').textContent = localized.subtitle || t('brand.defaultSubtitle');
    const loadingTitle = document.getElementById('loading-title');
    const loadingSubtitle = document.getElementById('loading-subtitle');
    if (loadingTitle) loadingTitle.textContent = t('loading.model', { title: localized.title });
    if (loadingSubtitle) {
      loadingSubtitle.textContent = modelEntry.partsCount
        ? t('loading.modelSubtitle', { parts: formatPartsCount(modelEntry.partsCount) })
        : t('loading.catalogSubtitle');
    }
    modelCanvas?.setAttribute('aria-label', t('canvas.ariaLabel', { title: localized.title }));
  };
  updateModelChrome();
  subscribeLanguage(updateModelChrome);

  const app = document.getElementById('app');
  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    preserveDrawingBuffer: true,
    powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  renderer.setSize(innerWidth, innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.82;
  app.appendChild(renderer.domElement);
  modelCanvas = renderer.domElement;
  modelCanvas.setAttribute('aria-label', t('canvas.ariaLabel', { title: localizeModel(modelEntry).title }));

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b1211);
  scene.fog = new THREE.Fog(0x0b1211, 360, 1050);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const environment = pmrem.fromScene(new RoomEnvironment(), 0.035);
  scene.environment = environment.texture;

  const camera = new THREE.PerspectiveCamera(36, innerWidth / innerHeight, 0.3, 2400);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.minDistance = 18;
  controls.maxDistance = 1100;
  controls.maxPolarAngle = Math.PI * 0.96;

  scene.add(new THREE.HemisphereLight(0xe8eee4, 0x17231f, 0.65));
  const key = new THREE.DirectionalLight(0xfff0d8, 1.35);
  key.position.set(120, 190, 100);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x9db7b1, 1.1);
  rim.position.set(-130, 80, -100);
  scene.add(rim);
  const redFill = new THREE.PointLight(0xa84437, 28, 300, 2);
  redFill.position.set(-80, 20, 80);
  scene.add(redFill);

  const ground = new THREE.Mesh(
    new THREE.CircleGeometry(700, 96).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0x14211c, toneMapped: false }),
  );
  ground.position.y = -34;
  scene.add(ground);

  const grid = new THREE.PolarGridHelper(94, 16, 7, 96, 0x53675d, 0x34473e);
  grid.position.y = -33.8;
  grid.material.transparent = true;
  grid.material.opacity = 0.2;
  scene.add(grid);

  const shadowCanvas = document.createElement('canvas');
  shadowCanvas.width = shadowCanvas.height = 256;
  const shadowContext = shadowCanvas.getContext('2d');
  const gradient = shadowContext.createRadialGradient(128, 128, 10, 128, 128, 128);
  gradient.addColorStop(0, 'rgba(0,0,0,0.72)');
  gradient.addColorStop(0.45, 'rgba(0,0,0,0.38)');
  gradient.addColorStop(1, 'rgba(0,0,0,0)');
  shadowContext.fillStyle = gradient;
  shadowContext.fillRect(0, 0, 256, 256);
  const contactShadow = new THREE.Mesh(
    new THREE.PlaneGeometry(155, 155).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(shadowCanvas), transparent: true, depthWrite: false }),
  );
  contactShadow.position.y = -33.5;
  scene.add(contactShadow);

  const [partsResponse, gltf] = await Promise.all([
    fetch(assetUrl(modelEntry.parts)),
    new Promise((resolve, reject) => {
      const draco = new DRACOLoader().setDecoderPath(assetUrl('draco/'));
      const loader = new GLTFLoader().setDRACOLoader(draco);
      loader.load(assetUrl(modelEntry.model), result => {
        draco.dispose();
        resolve(result);
      }, undefined, reject);
    }),
  ]);
  if (!partsResponse.ok) throw Error(t('error.partsHttp', { status: partsResponse.status }));
  const partsMap = await partsResponse.json();

  function createBrushedTexture() {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 256;
    const context = canvas.getContext('2d');
    for (let y = 0; y < 256; y += 1) {
      const value = Math.round(190 + 26 * Math.sin(y * 1.71) + 14 * Math.sin(y * 0.23));
      context.fillStyle = `rgb(${value},${value},${value})`;
      context.fillRect(0, y, 256, 1);
    }
    const texture = new THREE.CanvasTexture(canvas);
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.repeat.set(2, 3);
    return texture;
  }

  const brushed = createBrushedTexture();
  const materialSettings = {
    plate: { color: 0x737f79, metalness: 0.9, roughness: 0.38 },
    bridge: { color: 0x8a938c, metalness: 0.86, roughness: 0.33 },
    steel: { color: 0x77837f, metalness: 0.94, roughness: 0.3 },
    brass: { color: 0x9c783d, metalness: 0.9, roughness: 0.33 },
    gold: { color: 0xae853a, metalness: 0.91, roughness: 0.28 },
    blued: { color: 0x183b52, metalness: 0.88, roughness: 0.24 },
    ruby: { color: 0x760e30, metalness: 0.25, roughness: 0.2 },
    dark: { color: 0x111816, metalness: 0.35, roughness: 0.45 },
    hands: { color: 0x17201f, metalness: 0.8, roughness: 0.25 },
  };
  const materials = {};
  for (const [name, settings] of Object.entries(materialSettings)) {
    materials[name] = new THREE.MeshStandardMaterial({
      ...settings,
      roughnessMap: name === 'plate' || name === 'steel' || name === 'bridge' ? brushed : null,
      envMapIntensity: 0.85,
      emissive: 0x000000,
      emissiveIntensity: 0,
    });
  }

  const root = new THREE.Group();
  root.scale.y = 1;
  root.rotation.y = 0;
  scene.add(root);

  const partNodes = new Map();
  const partObjects = [];
  gltf.scene.traverse(object => {
    if (partsMap.parts[object.name]) partObjects.push(object);
  });
  for (const object of partObjects) {
    const canon = object.name;
    const meta = partsMap.parts[canon];
    const partMeshes = [];
    object.traverse(child => { if (child.isMesh) partMeshes.push(child); });
    for (const mesh of partMeshes) {
      const sourceMaterial = mesh.material;
      if (sourceMaterial.map) {
        mesh.material = sourceMaterial.clone();
        mesh.material.envMapIntensity = 0.72;
        sourceMaterial.map.anisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), 8);
      } else {
        mesh.material = (materials[sourceMaterial.name] || materials[meta.material] || materials.steel).clone();
      }
      mesh.userData.canon = canon;
    }
    const pivot = new THREE.Group();
    pivot.name = `pivot_${canon}`;
    const [cx, cy, cz] = meta.center;
    pivot.position.set(cx, cy, cz);
    object.position.set(-cx, -cy, -cz);
    pivot.add(object);
    root.add(pivot);
    partNodes.set(canon, { pivot, mesh: partMeshes[0], meshes: partMeshes, meta });
  }
  if (partNodes.size !== Object.keys(partsMap.parts).length) {
    throw Error(t('error.partsCount', { loaded: partNodes.size, total: Object.keys(partsMap.parts).length }));
  }

  const axisGeometry = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, -115, 0),
    new THREE.Vector3(0, 135, 0),
  ]);
  const axis = new THREE.Line(axisGeometry, new THREE.LineDashedMaterial({
    color: 0x8a9a8f,
    transparent: true,
    opacity: 0,
    dashSize: 2,
    gapSize: 3,
  }));
  axis.computeLineDistances();
  scene.add(axis);

  root.updateMatrixWorld(true);
  const bounds = new THREE.Box3().setFromObject(root);
  const center = bounds.getCenter(new THREE.Vector3());
  center.y -= 5;
  const radius = bounds.getSize(new THREE.Vector3()).length() / 2;
  camera.near = Math.max(0.1, radius / 180);
  camera.far = Math.max(1600, radius * 24);
  camera.updateProjectionMatrix();

  const movement = new Movement(partNodes);
  const explode = new Explode(partNodes);
  const picking = new Picking(camera, partNodes, renderer.domElement);
  let ui;
  let currentView = 'iso';
  let baseDistance = radius * 2.85;
  const viewDirections = {
    iso: new THREE.Vector3(1, -1.12, 1.35).normalize(),
    top: new THREE.Vector3(0, 1, 0.055).normalize(),
    dial: new THREE.Vector3(0, -1, 0.055).normalize(),
    side: new THREE.Vector3(1, 0.09, 0.06).normalize(),
  };

  const distanceFor = value => baseDistance * (1 + 0.56 * value);
  const cameraAPI = {
    setView(view) {
      currentView = view;
      const direction = viewDirections[view] || viewDirections.iso;
      controls.target.copy(center);
      camera.position.copy(center).addScaledVector(direction, distanceFor(explode.value));
      controls.update();
      ui?.setViewActive(view);
      if (captureMode) draw();
    },
    focusPart(canon) {
      const node = partNodes.get(canon);
      if (!node) return;
      const box = new THREE.Box3().setFromObject(node.pivot);
      const focus = box.getCenter(new THREE.Vector3());
      const size = box.getSize(new THREE.Vector3()).length();
      const direction = camera.position.clone().sub(controls.target).normalize();
      controls.target.copy(focus);
      camera.position.copy(focus).addScaledVector(direction, Math.max(28, size * 2.2));
      controls.update();
      ui?.setViewActive('');
      ui?.toast(t('toast.focus', { name: partName(node.meta) }));
      if (captureMode) draw();
    },
  };

  function updateExplodeCamera(value) {
    axis.material.opacity = value * 0.23;
    axis.visible = value > 0.015;
    ground.position.y = -34 - value * 58;
    grid.position.y = -33.8 - value * 58;
    contactShadow.position.y = -33.5 - value * 58;
    const direction = camera.position.clone().sub(controls.target).normalize();
    controls.target.copy(center);
    camera.position.copy(center).addScaledVector(direction, distanceFor(value));
    controls.update();
    if (captureMode) draw();
  }

  if (innerWidth < 1100) document.body.classList.add('inspector-hidden');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) movement.playing = false;

  const performanceStats = { fps: 0 };
  let frames = 0;
  let fpsStart = performance.now();
  let drawing = false;

  const groupIds = [...new Set([...partNodes.values()].map(node => node.meta.group))];
  const preferredGroupOrder = ['case', 'winding', 'train', 'escapement', 'balance', 'calendar', 'hands'];
  const orderedGroupIds = groupIds.sort((a, b) => {
    const ai = preferredGroupOrder.indexOf(a);
    const bi = preferredGroupOrder.indexOf(b);
    return (ai === -1 ? preferredGroupOrder.length : ai) - (bi === -1 ? preferredGroupOrder.length : bi);
  });
  const groups = [{ id: 'all' }, ...orderedGroupIds.map(id => ({ id }))];

  ui = new UI({
    movement,
    explode,
    partNodes,
    picking,
    cameraAPI,
    manifest,
    model: modelEntry,
    groups,
    onExplode: updateExplodeCamera,
    getStats: () => ({
      calls: renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
      fps: performanceStats.fps,
    }),
  });

  controls.addEventListener('start', () => ui.setViewActive(''));

  let downX = 0;
  let downY = 0;
  renderer.domElement.addEventListener('pointerdown', event => {
    downX = event.clientX;
    downY = event.clientY;
  });
  renderer.domElement.addEventListener('pointerup', event => {
    if (Math.hypot(event.clientX - downX, event.clientY - downY) < 5) {
      picking.pick(event.clientX, event.clientY);
    }
  });

  if (query.has('speed')) ui.setSpeed(Number(query.get('speed')) || 1);
  if (query.has('explode')) explode.set(Number(query.get('explode')) || 0);
  if (query.has('filter') && [...partNodes.values()].some(node => node.meta.group === query.get('filter'))) {
    ui.filter(query.get('filter'));
  }
  cameraAPI.setView(query.get('view') || 'iso');
  if (query.has('select')) picking.select(query.get('select'));
  if (query.has('pause') || captureMode) {
    movement.playing = false;
    ui.updatePlayButton();
  }
  if (query.has('t')) movement.seek(Number(query.get('t')) || 0);

  function draw() {
    if (drawing) return;
    drawing = true;
    controls.update();
    renderer.render(scene, camera);
    frames += 1;
    const now = performance.now();
    if (now - fpsStart > 1000) {
      performanceStats.fps = Math.round(frames * 1000 / (now - fpsStart));
      frames = 0;
      fpsStart = now;
    }
    drawing = false;
  }

  const clock = new THREE.Clock();
  const STEP = 1 / 60;
  let accumulator = 0;
  if (!captureMode) {
    renderer.setAnimationLoop(() => {
      const dt = Math.min(clock.getDelta(), 0.06);
      accumulator += dt;
      while (accumulator >= STEP) {
        movement.update(STEP);
        accumulator -= STEP;
      }
      explode.update(dt);
      draw();
    });
  } else {
    controls.addEventListener('change', draw);
  }

  window.__seek = value => {
    movement.playing = false;
    movement.seek(Number(value));
    ui.updatePlayButton();
    draw();
  };
  window.__play = () => {
    movement.playing = true;
    ui.updatePlayButton();
    clock.getDelta();
  };
  window.__setExplode = value => explode.set(Number(value));
  window.__selectPart = canon => picking.select(canon);
  window.__advanceDate = () => {
    const index = movement.advanceDate();
    draw();
    return index;
  };
  window.__advanceDay = () => {
    const index = movement.advanceDay();
    movement.finishTransitions();
    draw();
    return index;
  };
  window.__parts = partNodes;
  window.__movement = movement;
  window.__explode = explode;
  window.__stats = () => ({ ...performanceStats, ...renderer.info.render });
  window.__ready = true;

  let compactLayout = innerWidth < 1100;
  addEventListener('resize', () => {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    renderer.setSize(innerWidth, innerHeight);
    baseDistance = radius * 2.85 * (innerWidth < 700 ? 2.05 : innerWidth < 1100 ? 1.18 : 1);
    const nextCompactLayout = innerWidth < 1100;
    if (nextCompactLayout !== compactLayout) {
      compactLayout = nextCompactLayout;
      document.body.classList.toggle('inspector-hidden', compactLayout);
    }
    if (captureMode) draw();
  });
  baseDistance = radius * 2.85 * (innerWidth < 700 ? 2.05 : innerWidth < 1100 ? 1.18 : 1);
  cameraAPI.setView(query.get('view') || 'iso');

  draw();
  window.__manifest = manifest;
  window.__model = modelEntry;
  loading.style.opacity = '0';
  setTimeout(() => loading.remove(), 320);
  window.__SCENE_READY__ = true;
}

bootstrap().catch(error => {
  console.error(error);
  const loading = document.getElementById('loading');
  loading.style.opacity = '1';
  loading.replaceChildren();
  const title = document.createElement('p');
  title.textContent = t('error.data');
  const detail = document.createElement('div');
  detail.id = 'load-error';
  detail.textContent = t('error.retryHint');
  const retry = document.createElement('button');
  retry.type = 'button';
  retry.id = 'retry-load';
  retry.textContent = t('error.retry');
  retry.addEventListener('click', () => location.reload());
  loading.append(title, detail, retry);
});
