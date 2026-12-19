export class Explode {
  constructor(partNodes, spacing = 8.5, radial = 4.2) {
    this.nodes = partNodes;
    this.spacing = spacing;
    this.radial = radial;
    this.value = 0;
    this.target = 0;
    this.onChange = null;
    for (const node of partNodes.values()) {
      node.base = node.pivot.position.clone();
    }
  }

  set(value, notify = true) {
    this.value = Math.max(0, Math.min(1, value));
    this.target = this.value;
    this.apply();
    if (notify) this.onChange?.(this.value);
  }

  setTarget(value) {
    this.target = Math.max(0, Math.min(1, value));
    if (Math.abs(this.target - this.value) < 0.002) this.set(this.target);
  }

  update(dt) {
    if (Math.abs(this.target - this.value) < 0.0005) {
      if (this.value !== this.target) this.set(this.target);
      return;
    }
    this.value += (this.target - this.value) * (1 - Math.exp(-dt * 7));
    this.apply();
    this.onChange?.(this.value);
  }

  apply() {
    const v = this.value;
    for (const { pivot, meta, base } of this.nodes.values()) {
      const offsetY = v * this.spacing * meta.explodeRank;
      const [cx, , cz] = meta.center;
      const radius = Math.hypot(cx, cz);
      let rx = 0;
      let rz = 0;
      if (radius > 5) {
        const factor = (v * this.radial) / radius;
        rx = cx * factor;
        rz = cz * factor;
      }
      pivot.position.set(base.x + rx, base.y + offsetY, base.z + rz);
    }
  }
}
