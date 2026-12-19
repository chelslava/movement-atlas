import * as THREE from 'three';

export class Picking {
  constructor(camera, partNodes, canvas) {
    this.camera = camera;
    this.nodes = partNodes;
    this.canvas = canvas;
    this.ray = new THREE.Raycaster();
    this.selected = null;
    this.onSelect = null;
    this.onClear = null;
  }

  pick(clientX, clientY) {
    const rect = this.canvas.getBoundingClientRect();
    const ndc = new THREE.Vector2(
      ((clientX - rect.left) / rect.width) * 2 - 1,
      -((clientY - rect.top) / rect.height) * 2 + 1,
    );
    this.ray.setFromCamera(ndc, this.camera);
    const meshes = [...this.nodes.values()]
      .flatMap(node => node.meshes || [node.mesh])
      .filter(mesh => !mesh.userData.dimmed);
    const hits = this.ray.intersectObjects(meshes, false);
    if (!hits.length) this.clear();
    else this.select(hits[0].object.userData.canon);
  }

  select(canon) {
    const node = this.nodes.get(canon);
    if (!node) return;
    this.clear(false);
    node.savedMaterials = (node.meshes || [node.mesh]).map(mesh => ({
      material: mesh.material,
      emissive: mesh.material.emissive.clone(),
      emissiveIntensity: mesh.material.emissiveIntensity,
    }));
    for (const { material } of node.savedMaterials) {
      material.emissive.set(0x8f261f);
      material.emissiveIntensity = 0.72;
    }
    this.selected = node;
    this.onSelect?.(canon, node.meta);
  }

  clear(notify = true) {
    if (this.selected) {
      for (const saved of this.selected.savedMaterials || []) {
        saved.material.emissive.copy(saved.emissive);
        saved.material.emissiveIntensity = saved.emissiveIntensity;
      }
      this.selected = null;
    }
    if (notify) this.onClear?.();
  }
}
