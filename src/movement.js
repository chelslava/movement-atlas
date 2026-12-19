import * as THREE from 'three';

export class Movement {
  constructor(partNodes) {
    this.nodes = partNodes;
    this.t = 0;
    this.speed = 1;
    this.playing = true;
    this.dateIndex = 0;
  }

  setSpeed(value) { this.speed = value; }
  toggle() { this.playing = !this.playing; return this.playing; }
  seek(value) {
    this.t = Number.isFinite(value) && value > 0 ? value : 0;
    this.apply();
  }
  stepOnce() { this.t += 0.2; this.apply(); }
  advanceDate() {
    this.dateIndex = (this.dateIndex + 1) % 31;
    this.apply();
    return this.dateIndex;
  }

  update(dt) {
    if (!this.playing) return;
    this.t += dt * this.speed;
    this.apply();
  }

  apply() {
    const t = this.t;
    for (const { pivot, meta } of this.nodes.values()) {
      const m = meta.motion;
      switch (m.type) {
        case 'spin':
          pivot.rotation.y = THREE.MathUtils.degToRad(m.rate * t);
          break;
        case 'osc':
          pivot.rotation.y = THREE.MathUtils.degToRad(m.shape === 'square'
            ? m.ampDeg * Math.tanh(6 * Math.sin(2 * Math.PI * m.freqHz * t))
            : m.ampDeg * Math.sin(2 * Math.PI * m.freqHz * t));
          break;
        case 'step': {
          const phase = t * m.stepsPerSec;
          const index = Math.floor(phase);
          const fraction = phase - index;
          const progress = Math.min(fraction / 0.25, 1);
          const eased = progress * progress * (3 - 2 * progress);
          pivot.rotation.y = THREE.MathUtils.degToRad(m.stepDeg * (index + eased));
          break;
        }
        case 'breathe': {
          const scale = 1 + m.amp * Math.sin(2 * Math.PI * m.freqHz * t);
          pivot.scale.set(scale, 1, scale);
          break;
        }
        case 'date':
          pivot.rotation.y = THREE.MathUtils.degToRad(-this.dateIndex * (360 / 31));
          break;
        default:
          break;
      }
    }
  }
}
