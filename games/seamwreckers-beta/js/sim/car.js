// Seamwreckers Beta: how a car drives, jumps, slides and hits things. Produced by Jack Orville Rose Jr
import { clamp, lerp, damp, hyp, angd, sign, PI, TAU } from '../core/math.js';
import { CARS } from './data.js';
import { SURF } from './world.js';
export const G = 30, STEP = .62;
const out = {}, res = {};
export class Car {
  constructor(m, id, o = {}) {
    this.m = m; this.id = id; const d = this.d = CARS[id]; this.i = 0; this.team = 0; this.human = -1; this.name = d.name; Object.assign(this, o);
    this.maxhp = d.hp * 1.45 * (o.hpk || 1); this.r = d.wid + .28; this.rw = this.r * (o.scale > 1 ? 1.55 : 1); this.off = d.len - .75; this.scale = o.scale || 1; this.ammo = {}; this.sel = null; this.stat = { dmg: 0, wrecks: 0, out: 0, thread: 0, shots: 0, hits: 0, time: 0 }; this.spares = o.spares || 0; this.thread = 0; this.ck = 0;
    this.x = this.y = this.z = this.yaw = 0; this.reset(0, 0, 0, 0);
  }
  reset(x, y, z, yaw) {
    Object.assign(this, { x, y, z, yaw, px: x, py: y, pz: z, vx: 0, vy: 0, vz: 0, yr: 0, pitch: 0, roll: 0, gnd: true, air: 0, st: 0, thr: 0, on: null, drift: 0, slip: 0, vf: 0, vl: 0, wheel: 0, sq: 0, sqv: 0, hp: this.maxhp, alive: true, lights: true, inv: 2.2, frozen: 0, glued: 0, asleep: 0, stun: 0, shield: 0, ironT: 0, turboT: 0, turbo: 100, boosting: false, spc: .35, hopT: 0, pinT: 0, wepT: 0, gone: 0, dark: 0, hidden: 0, hurtT: 9, hurtBy: null, mothsT: 0, mothsBy: null, spinT: 0, dirge: 0, stormT: 0, lastHit: null, surf: 'stone', fell: 0, tether: null, wall: 0, deadT: 0 });
  }
  get fx() { return Math.sin(this.yaw); } get fz() { return Math.cos(this.yaw); }
  get speed() { return hyp(this.vx, this.vz); }
  step(dt, inp) {
    const w = this.m.w, d = this.d; this.px = this.x; this.py = this.y; this.pz = this.z; for (const k of ['inv', 'frozen', 'glued', 'asleep', 'stun', 'shield', 'ironT', 'hopT', 'pinT', 'wepT', 'spinT', 'hidden', 'dirge', 'stormT']) if (this[k] > 0) this[k] = Math.max(0, this[k] - dt); this.hurtT += dt;
    let steer = clamp(inp.steer, -1, 1), gas = clamp(inp.gas), brake = clamp(inp.brake), hand = inp.hand; const helpless = this.frozen > 0 || this.stun > 0 || this.hidden > 0; if (helpless) { gas = brake = 0; steer = 0; hand = false; } if (this.asleep > 0) { steer = steer * .35 + .6 * Math.sin(this.m.t * 2.1 + this.i); gas *= .45; }
    this.st = damp(this.st, steer, 11, dt);
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw); let vf = this.vx * s + this.vz * c, vl = this.vx * c - this.vz * s; const sf = SURF[this.glued > 0 ? 'glue' : this.surf] || SURF.stone;
    // turbo burns the wick
    this.boosting = inp.turbo && this.turbo > 0 && gas > .1 && !helpless && this.glued <= 0; if (this.boosting) this.turbo = Math.max(0, this.turbo - 26 * dt); else this.turbo = Math.min(100, this.turbo + 3.2 * dt); if (this.turbo <= 0 && inp.turbo) this.boosting = false;
    const iron = this.ironT > 0, top = d.top * (iron ? 1.75 : this.boosting ? 1.48 : 1) * (this.thread > 0 ? 1 - .012 * Math.min(10, this.thread) : 1), acc = d.acc * (iron ? 3 : this.boosting ? 1.9 : 1); if (iron) gas = 1;
    if (this.gnd) {
      const hold = this.frozen > 0 ? .12 : 1; if (gas > 0 && vf < top) vf += acc * gas * (vf < 0 ? 2 : 1 - Math.pow(clamp(vf / top), 2.2) * .82) * dt; if (brake > 0) { if (vf > .5) vf -= 46 * brake * dt; else vf = Math.max(-top * .5, vf - acc * .85 * brake * dt); }
      const roll = (gas > 0 || brake > 0 ? .25 : 5.2) + (hand ? 9 : 0) + (this.frozen > 0 ? 2 : 0); vf -= sign(vf) * Math.min(Math.abs(vf), roll * dt); vf -= vf * sf.drag * 1.5 * dt; if (vf > top) vf = damp(vf, top, 1.6, dt);
      const grip = sf.grip * (hand ? .26 : 1) * hold * (this.spinT > 0 ? .15 : 1) * (this.boosting ? .9 : 1); vl *= Math.exp(-grip * dt); this.drift = damp(this.drift, hand && Math.abs(vf) > 9 ? 1 : 0, 8, dt);
      const a = Math.abs(vf), k = clamp(a / 7), turn = d.turn * lerp(1.12, .74, clamp(a / d.top)) * (hand ? 1.42 : 1) * (this.glued > 0 ? .35 : 1) * (sf.grip < 2 ? .8 : 1); let want = this.st * turn * k * sign(vf || 1); if (this.spinT > 0) want = 9 * (this.spinDir || 1); this.yr = damp(this.yr, want, sf.grip < 2 ? 4 : 12, dt);
    } else { this.yr = damp(this.yr, this.st * d.turn * .55, 2.4, dt); vf += acc * .12 * gas * dt; }
    this.vf = vf; this.vl = vl; this.slip = Math.abs(vl); this.vx = vf * s + vl * c; this.vz = vf * c - vl * s; const y0 = this.yaw; this.yaw += this.yr * dt; if (this.yaw > PI) this.yaw -= TAU; else if (this.yaw < -PI) this.yaw += TAU; this.wheel += vf * dt / .46;
    if (this.kx) { this.vx += this.kx; this.vz += this.kz; this.kx = this.kz = 0; }
    // standing on something that moves
    if (this.gnd && this.on && this.on.mv) { const o = this.on, dx = this.x - o.x, dz = this.z - o.z; this.x += (o.vx + o.wr * dz) * dt; this.z += (o.vz - o.wr * dx) * dt; this.yaw += o.wr * dt; }
    if (this.gnd && this.m.belts) for (const b of this.m.belts) if (this.on === b.s || (!b.s && this.on === null && w.inside(b, this.x, this.z))) { this.x += b.vx * dt; this.z += b.vz * dt; }
    let nx = this.x + this.vx * dt, nz = this.z + this.vz * dt;
    // up and down
    const len = d.len * .78, wid = d.wid * .72, sy = Math.sin(this.yaw), cy = Math.cos(this.yaw); const at = (l, r) => { const X = nx + sy * l + cy * r, Z = nz + cy * l - sy * r, e = this.y + Math.sin(-this.pitch) * l * (this.gnd ? 1 : 0) + (this.gnd ? STEP + .5 : .15) - Math.min(0, this.vy * dt); return w.support(X, Z, e, out); };
    const hc = w.support(nx, nz, this.y + STEP + (this.gnd ? .25 : 0) - Math.min(0, this.vy * dt), out), on = out.s; const f = Math.max(hc - 1.3, Math.min(hc + 1.3, at(len, 0))), b = Math.max(hc - 1.3, Math.min(hc + 1.3, at(-len, 0))), rr = Math.max(hc - 1, Math.min(hc + 1, at(0, wid))), ll = Math.max(hc - 1, Math.min(hc + 1, at(0, -wid)));
    let h = hc * .4 + (f + b) * .3; if (hc < w.void + 5) h = hc; const hov = d.hover ? .25 : 0; h += hov; this.drop = 0;
    if (this.gnd) {
      const pred = this.y + this.vy * dt - G * dt * dt, stick = this.vy > 3.2 ? .05 : .16 + Math.abs(vf) * dt * .75; if (h >= pred - stick) { const v = clamp((h - this.y) / dt, -40, 26); this.vy = damp(this.vy, v, 30, dt); this.y = h - this.y > .5 ? damp(this.y, h, 26, dt) : h; } else { this.gnd = false; this.air = 0; this.vy = Math.min(this.vy, 17); }
    }
    if (!this.gnd) {
      this.vy -= G * dt; this.y += this.vy * dt; this.air += dt; if (this.y <= h && this.vy <= 2) { const hard = -this.vy; this.y = h; this.gnd = true; if (this.air > .22 && hard > 5) { this.sqv -= Math.min(6, hard * .28); this.m.emit('land', this, { k: clamp(hard / 22) }); } this.vy = 0; }
      if (this.y < w.void + 24) this.m.fell(this);
    }
    if (inp.hop && this.gnd && this.hopT <= 0 && !helpless && this.glued <= 0) { this.gnd = false; this.air = 0; this.vy = Math.max(this.vy, 0) + 12.6; this.y += .1; this.hopT = 1.15; this.sqv += 3; this.m.emit('hop', this); }
    this.on = this.gnd ? on : null; if (this.gnd) this.surf = this.on ? (this.on.surf || 'wood') : w.surfAt(nx, nz);
    // tilt to match the ground
    if (this.gnd) { this.pitch = damp(this.pitch, -Math.atan2(f - b, 2 * len), 14, dt); this.roll = damp(this.roll, Math.atan2(rr - ll, 2 * wid) - clamp(vf * this.yr * .0016, -.13, .13), 12, dt); } else { this.pitch = damp(this.pitch, clamp(-this.vy * .02, -.3, .5), 2.2, dt); this.roll = damp(this.roll, 0, 2.4, dt); }
    // walls
    this.wall = 0; res.cb = (ax, az, dep, so) => { const vn = this.vx * ax + this.vz * az; if (vn < 0) { const hit = -vn; this.wall = Math.max(this.wall, hit); const e = hit > 12 ? .32 : .08; this.vx -= ax * vn * (1 + e); this.vz -= az * vn * (1 + e); const tx = -az, tz = ax, vt = this.vx * tx + this.vz * tz; this.vx -= tx * vt * .012; this.vz -= tz * vt * .012; if (hit > 9) { this.m.bump(this, so, hit, ax, az); } const turn = ax * cy - az * sy; if (hit > 4 && Math.abs(vf) > 6) this.yaw += turn * Math.min(.05, hit * .0022) * sign(vf); } };
    for (const o of [this.off, -this.off, 0]) { const X = nx + sy * o, Z = nz + cy * o; w.push(X, Z, this.rw * (o ? .92 : 1), this.y, this.y + 1.7, STEP + (this.gnd ? .12 : .2), res); nx += res.x - X; nz += res.z - Z; }
    this.x = nx; this.z = nz;
    // springs
    const acf = clamp((vf - (this.vfo || 0)) / dt * .006, -.5, .5); this.vfo = vf; this.sqv += (-this.sq * 170 - this.sqv * 13) * dt; this.sq = clamp(this.sq + this.sqv * dt, -.5, .4); this.lean = damp(this.lean || 0, acf, 9, dt);
  }
  aim(o) { return angd(this.yaw, Math.atan2(o.x - this.x, o.z - this.z)); }
  give(k, n) { const W = this.m.WEAPONS[k]; this.ammo[k] = Math.min(9, (this.ammo[k] || 0) + (n || W.n)); if (!this.sel || !this.ammo[this.sel]) this.sel = k; }
  cycle(dir) { const L = this.m.WLIST.filter(k => this.ammo[k] > 0); if (!L.length) { this.sel = null; return; } let i = L.indexOf(this.sel); this.sel = L[(i + dir + L.length * 2) % L.length]; this.m.emit('cycle', this); }
}
// two cars meeting: each is two circles, front and back
export function carHit(a, b, m) {
  if (Math.abs(a.y - b.y) > 2.1 || a.hidden > 0 || b.hidden > 0) return; const rr = a.r * a.scale + b.r * b.scale, D = hyp(a.x - b.x, a.z - b.z); if (D > rr + a.off * a.scale + b.off * b.scale) return; let best = 0, nx = 0, nz = 0;
  for (const i of [1, -1]) for (const j of [1, -1]) { const dx = a.x + a.fx * a.off * a.scale * i - b.x - b.fx * b.off * b.scale * j, dz = a.z + a.fz * a.off * a.scale * i - b.z - b.fz * b.off * b.scale * j, l = hyp(dx, dz) || .01, d = rr - l; if (d > best) { best = d; nx = dx / l; nz = dz / l; } } if (best <= 0) return;
  const ma = a.d.mass * a.scale ** 2 * (a.ironT > 0 ? 3 : 1), mb = b.d.mass * b.scale ** 2 * (b.ironT > 0 ? 3 : 1), t = ma + mb, ka = a.anchor ? 0 : b.anchor ? 1 : mb / t, kb = 1 - ka; a.x += nx * best * ka; a.z += nz * best * ka; b.x -= nx * best * kb; b.z -= nz * best * kb; const rel = (a.vx - b.vx) * nx + (a.vz - b.vz) * nz; if (rel >= 0) return; const im = -rel * 1.28; a.vx += nx * im * ka; a.vz += nz * im * ka; b.vx -= nx * im * kb; b.vz -= nz * im * kb; m.ram(a, b, -rel, nx, nz);
}
