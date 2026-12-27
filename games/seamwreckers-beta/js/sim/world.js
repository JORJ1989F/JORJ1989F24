// Seamwreckers Beta: the solid world. Ground, boxes, ramps and round things, with fast height, push and ray questions,
// and a map of where a car can drive. Produced by Jack Orville Rose Jr
import { clamp, lerp, hyp, PI } from '../core/math.js';
const CS = 8;
export const SURF = { // grip: how well tyres hold sideways. drag: what it costs. wet: splashes
  stone: { grip: 7.5, drag: 0, dust: 'dust' }, wood: { grip: 7.2, drag: 0, dust: 'dust' }, carpet: { grip: 9.5, drag: .10, dust: 'lint' }, ice: { grip: 1.15, drag: 0, dust: 'snow' },
  mud: { grip: 4.2, drag: .16, dust: 'mud' }, water: { grip: 4.6, drag: .34, dust: 'water' }, snow: { grip: 3.6, drag: .10, dust: 'snow' }, coal: { grip: 4.8, drag: .12, dust: 'soot' }, metal: { grip: 6, drag: 0, dust: 'spark' }, paper: { grip: 6.6, drag: .02, dust: 'dust' }, glue: { grip: 12, drag: 1.5, dust: 'glue' }, grass: { grip: 5.6, drag: .06, dust: 'leaf' }
};
let stamp = 1;
export class World {
  constructor(hx, hz) {
    this.hx = hx; this.hz = hz; this.S = []; this.mov = []; this.nx = Math.ceil(2 * hx / CS) + 2; this.nz = Math.ceil(2 * hz / CS) + 2; this.cells = Array.from({ length: this.nx * this.nz }, () => []);
    this.gres = 1; this.gw = Math.ceil(2 * hx / this.gres) + 9; this.gh = Math.ceil(2 * hz / this.gres) + 9; this.G = new Float32Array(this.gw * this.gh); this.mask = new Uint8Array(this.gw * this.gh); this.baseSurf = 'stone'; this.patches = []; this.void = -70; this.round = 0;
  }
  setGround(f) { const { gw, gh, G } = this; for (let j = 0; j < gh; j++)for (let i = 0; i < gw; i++)G[j * gw + i] = f((i - 4) * this.gres - this.hx, (j - 4) * this.gres - this.hz); }
  hole(x, z) { const i = Math.round((x + this.hx) / this.gres) + 4, j = Math.round((z + this.hz) / this.gres) + 4; return i >= 0 && j >= 0 && i < this.gw && j < this.gh && this.mask[j * this.gw + i] > 0; }
  ground(x, z) {
    if (this.hole(x, z)) return this.void; const u = (x + this.hx) / this.gres + 4, v = (z + this.hz) / this.gres + 4; const i = clamp(Math.floor(u), 0, this.gw - 2), j = clamp(Math.floor(v), 0, this.gh - 2), f = clamp(u - i), g = clamp(v - j), G = this.G, k = j * this.gw + i;
    return (G[k] * (1 - f) + G[k + 1] * f) * (1 - g) + (G[k + this.gw] * (1 - f) + G[k + this.gw + 1] * f) * g;
  }
  surfAt(x, z) { for (let i = this.patches.length - 1; i >= 0; i--) { const p = this.patches[i]; if (p.f ? p.f(x, z) : hyp(x - p.x, z - p.z) < p.r) return p.s; } return this.baseSurf; }
  // a solid: {t:'box',x,z,hx,hz,rot,y0,y1} with ya and yb for a slope (heights at the -z and +z ends) and th for a thin plank, or {t:'cyl',x,z,r,y0,y1}
  add(s) {
    s.id = this.S.length; s.st = 0; s.on = true; s.rot = s.rot || 0; s.c = Math.cos(s.rot); s.s = Math.sin(s.rot); s.y0 = s.y0 || 0; if (s.t === 'box' && s.ya !== undefined) { s.slope = true; s.y1 = Math.max(s.ya, s.yb); if (s.th) s.y0 = Math.min(s.ya, s.yb) - s.th; }
    s.R = s.t === 'cyl' ? s.r : hyp(s.hx, s.hz); this.S.push(s); if (s.mv) this.mov.push(s); else this.index(s); return s;
  }
  index(s) { const a = this.ci(s.x - s.R - 1), b = this.ci(s.x + s.R + 1), c = this.cj(s.z - s.R - 1), d = this.cj(s.z + s.R + 1); for (let j = c; j <= d; j++)for (let i = a; i <= b; i++)this.cells[j * this.nx + i].push(s); }
  ci(x) { return clamp(Math.floor((x + this.hx) / CS) + 1, 0, this.nx - 1); } cj(z) { return clamp(Math.floor((z + this.hz) / CS) + 1, 0, this.nz - 1); }
  near(x, z) { return this.cells[this.cj(z) * this.nx + this.ci(x)]; }
  topAt(s, lz) { return s.slope ? lerp(s.ya, s.yb, clamp((lz + s.hz) / (2 * s.hz))) : s.y1; }
  botAt(s, lz) { return s.th && s.slope ? this.topAt(s, lz) - s.th : s.y0; }
  inside(s, x, z, pad = 0) { const dx = x - s.x, dz = z - s.z; if (s.t === 'cyl') return dx * dx + dz * dz < (s.r + pad) * (s.r + pad); const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c; return Math.abs(lx) <= s.hx + pad && Math.abs(lz) <= s.hz + pad; }
  // the highest thing to stand on at (x,z) that is no higher than ymax. Writes into out
  support(x, z, ymax, out) {
    let h = this.ground(x, z), best = null; if (h > ymax + 3) h = Math.min(h, ymax + 3); const test = s => { if (!s.on || s.ghost || s.y0 > ymax || s.nodrive) return; const dx = x - s.x, dz = z - s.z; let t; if (s.t === 'cyl') { if (dx * dx + dz * dz > s.r * s.r) return; t = s.dome ? s.y1 - s.dome * (dx * dx + dz * dz) / (s.r * s.r) : s.y1; } else { const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c; if (Math.abs(lx) > s.hx || Math.abs(lz) > s.hz) return; t = this.topAt(s, lz); } if (t <= ymax && t > h) { h = t; best = s; } };
    const L = this.near(x, z); for (let i = 0; i < L.length; i++)test(L[i]); for (let i = 0; i < this.mov.length; i++)test(this.mov[i]); if (out) { out.h = h; out.s = best; } return h;
  }
  // push a circle out of every solid between ylo and yhi. cb(nx,nz,depth,solid)
  push(x, z, r, ylo, yhi, step, res) {
    res.x = x; res.z = z; res.n = 0; const test = s => {
      if (!s.on || s.ghost || s.y0 >= yhi || s.y1 <= ylo + step) return; const dx = res.x - s.x, dz = res.z - s.z; if (dx * dx + dz * dz > (s.R + r) * (s.R + r)) return; let nx, nz, d;
      if (s.t === 'cyl') { const l = hyp(dx, dz) || 1e-4; d = s.r + r - l; if (d <= 0) return; if (s.dome && s.y1 - s.dome * Math.min(1, l * l / (s.r * s.r)) <= ylo + step) return; nx = dx / l; nz = dz / l; }
      else {
        const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c, qx = clamp(lx, -s.hx, s.hx), qz = clamp(lz, -s.hz, s.hz); if (s.slope) { if (this.topAt(s, qz) <= ylo + step || this.botAt(s, qz) >= yhi) return; }
        let ax = lx - qx, az = lz - qz, l = hyp(ax, az); if (l >= r) return; if (l > 1e-5) { ax /= l; az /= l; d = r - l; } else { const px = s.hx - Math.abs(lx), pz = s.hz - Math.abs(lz); if (s.slope && s.ya !== s.yb ? px < pz + 2 : px < pz) { ax = lx < 0 ? -1 : 1; az = 0; d = px + r; } else { ax = 0; az = lz < 0 ? -1 : 1; d = pz + r; } }
        nx = ax * s.c + az * s.s; nz = -ax * s.s + az * s.c;
      }
      res.x += nx * d; res.z += nz * d; res.nx = nx; res.nz = nz; res.s = s; res.n++; if (res.cb) res.cb(nx, nz, d, s);
    };
    const L = this.near(x, z); for (let i = 0; i < L.length; i++)test(L[i]); for (let i = 0; i < this.mov.length; i++)test(this.mov[i]);
    // the edge of the world
    const cb = (nx, nz, d) => { res.x += nx * d; res.z += nz * d; res.nx = nx; res.nz = nz; res.s = null; res.n++; if (res.cb) res.cb(nx, nz, d, null); };
    if (this.round) { const l = hyp(res.x, res.z), m = this.round - r; if (l > m) cb(-res.x / l, -res.z / l, l - m); }
    else { if (res.x > this.hx - r) cb(-1, 0, res.x - this.hx + r); if (res.x < r - this.hx) cb(1, 0, r - this.hx - res.x); if (res.z > this.hz - r) cb(0, -1, res.z - this.hz + r); if (res.z < r - this.hz) cb(0, 1, r - this.hz - res.z); }
    return res;
  }
  // first thing a straight line meets. Returns the fraction along it (2 when clear) and fills hit
  ray(x0, y0, z0, x1, y1, z1, hit, skip) {
    const dx = x1 - x0, dy = y1 - y0, dz = z1 - z0, len = hyp(dx, dz); let best = 2; stamp++; const test = s => {
      if (!s.on || s.st === stamp || s === skip || s.pass || skip === 1 && (s.kind === 'glass' || s.noshade)) return; s.st = stamp; let ta = 0, tb = Math.min(1, best), nx = 0, ny = 0, nz = 0; const slab = (o, d, lo, hi, ax, ay, az) => { if (Math.abs(d) < 1e-9) return o >= lo && o <= hi; let a = (lo - o) / d, b = (hi - o) / d, sg = -1; if (a > b) { const t = a; a = b; b = t; sg = 1; } if (a > ta) { ta = a; nx = ax * sg; ny = ay * sg; nz = az * sg; } if (b < tb) tb = b; return ta <= tb; };
      if (!slab(y0, dy, s.y0, s.y1, 0, 1, 0)) return; const ox = x0 - s.x, oz = z0 - s.z;
      if (s.t === 'cyl') { const A = dx * dx + dz * dz, B = ox * dx + oz * dz, C = ox * ox + oz * oz - s.r * s.r; if (A < 1e-9) { if (C > 0) return; } else { const D = B * B - A * C; if (D < 0) return; const q = Math.sqrt(D), a = (-B - q) / A, b = (-B + q) / A; if (a > ta) { ta = a; nx = (ox + dx * a) / s.r; nz = (oz + dz * a) / s.r; ny = 0; } if (b < tb) tb = b; if (ta > tb) return; } }
      else {
        const lx = ox * s.c - oz * s.s, lz = ox * s.s + oz * s.c, ex = dx * s.c - dz * s.s, ez = dx * s.s + dz * s.c; if (!slab(lx, ex, -s.hx, s.hx, 1, 0, 0) || !slab(lz, ez, -s.hz, s.hz, 0, 0, 1)) return;
        if (s.slope) { let ok = false; const n = 10; for (let i = 0; i <= n; i++) { const t = lerp(ta, tb, i / n), y = y0 + dy * t, l = lz + ez * t; if (y <= this.topAt(s, l) && y >= this.botAt(s, l)) { ta = t; ok = true; nx = 0; ny = 1; nz = 0; break; } } if (!ok) return; }
        const a = nx * s.c + nz * s.s, b = -nx * s.s + nz * s.c; nx = a; nz = b;
      }
      if (ta < best) { best = ta; if (hit) { hit.s = s; hit.nx = nx; hit.ny = ny; hit.nz = nz; } }
    };
    const n = Math.max(1, Math.ceil(len / (CS * .5))); let lc = -1; for (let k = 0; k <= n; k++) { const t = k / n, c = this.cj(z0 + dz * t) * this.nx + this.ci(x0 + dx * t); if (c === lc) continue; lc = c; const L = this.cells[c]; for (let i = 0; i < L.length; i++)test(L[i]); if (best < t - CS / Math.max(len, 1)) break; } for (let i = 0; i < this.mov.length; i++)test(this.mov[i]);
    // the ground itself
    const gn = Math.max(1, Math.ceil(len / 2.5)); for (let k = 1; k <= gn; k++) { const t = k / gn; if (t > best) break; const g = this.ground(x0 + dx * t, z0 + dz * t); if (y0 + dy * t < g) { const p = (k - 1) / gn; best = lerp(p, t, .5); if (hit) { hit.s = null; hit.nx = 0; hit.ny = 1; hit.nz = 0; } break; } }
    return best;
  }
  clear(ax, ay, az, bx, by, bz) { return this.ray(ax, ay, az, bx, by, bz, null) > 1; }
  // moving solids: spin about a point, or follow a path. t is seconds since the start
  move(t, dt) { for (const s of this.mov) { const px = s.x, pz = s.z, pr = s.rot; s.mv(s, t, dt); s.c = Math.cos(s.rot); s.s = Math.sin(s.rot); s.vx = dt > 0 ? (s.x - px) / dt : 0; s.vz = dt > 0 ? (s.z - pz) / dt : 0; s.wr = dt > 0 ? (s.rot - pr) / dt : 0; } }
}

/* ---------- where a car can drive ---------- */
const NC = 2.5;
export class Nav {
  constructor(w) {
    this.w = w; this.nx = Math.ceil(2 * w.hx / NC); this.nz = Math.ceil(2 * w.hz / NC); this.at = Array.from({ length: this.nx * this.nz }, () => null); const N = this.N = []; const out = {}, res = {}; const tops = [];
    for (let j = 0; j < this.nz; j++)for (let i = 0; i < this.nx; i++) {
      const x = (i + .5) * NC - w.hx, z = (j + .5) * NC - w.hz; if (w.round && hyp(x, z) > w.round - 2.5) continue; tops.length = 0; tops.push(w.ground(x, z)); for (const s of w.near(x, z)) if (!s.ghost && !s.nodrive && !s.brk && w.inside(s, x, z)) { const dx = x - s.x, dz = z - s.z, lz = dx * s.s + dz * s.c; tops.push(s.t === 'cyl' ? (s.dome ? s.y1 - s.dome * (dx * dx + dz * dz) / (s.r * s.r) : s.y1) : w.topAt(s, lz)); }
      let list = null; tops.sort((a, b) => a - b); let last = -99; for (const h of tops) { if (h < -20 || h - last < .3) continue; w.support(x, z, h + .3, out); if (out.h > h + .05) { continue; } res.cb = null; let blocked = false, brk = null; for (const s of w.near(x, z)) { if (!s.on || s.ghost || s.y0 >= h + 2.3 || s.y1 <= h + .8) continue; if (this.touch(s, x, z, 1.75, h)) { if (s.brk) brk = s; else { blocked = true; break; } } } if (blocked) continue; last = h; const n = { i: N.length, x, y: h, z, e: [], pen: brk ? 5 : 0, on: true, g: 0, f: 0, st: 0, p: null, h: -1 }; N.push(n); (list || (list = [])).push(n); }
      this.at[j * this.nx + i] = list;
    }
    for (let j = 0; j < this.nz; j++)for (let i = 0; i < this.nx; i++) { const L = this.at[j * this.nx + i]; if (!L) continue; for (const a of L) { let miss = 0; for (let dj = -1; dj <= 1; dj++)for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const ii = i + di, jj = j + dj; const M = ii < 0 || jj < 0 || ii >= this.nx || jj >= this.nz ? null : this.at[jj * this.nx + ii]; let ok = false; if (M) for (const b of M) { const dh = b.y - a.y, d = (di && dj ? 1.414 : 1) * NC; if (dh < d * .72 && dh > -9) { if (dh > d * .5 && !this.slopeOK(a, b)) continue; if (di && dj) { const m1 = this.at[j * this.nx + ii], m2 = this.at[jj * this.nx + i]; if (!m1 || !m2) continue; } a.e.push([b, d * (1 + Math.max(0, dh) * .25) + (dh < -1.2 ? 2 : 0)]); if (Math.abs(dh) < 1.2) ok = true; } } if (!ok) miss++; } a.pen += miss * .35; } }
    this.stamp = 0; this.heap = [];
  }
  slopeOK(a, b) { const w = this.w, m = w.support((a.x + b.x) / 2, (a.z + b.z) / 2, b.y + .4); return Math.abs(m - (a.y + b.y) / 2) < .55; }
  touch(s, x, z, r, h) { const w = this.w, dx = x - s.x, dz = z - s.z; if (s.t === 'cyl') { const l = hyp(dx, dz); if (l > s.r + r) return false; if (s.dome && s.y1 - s.dome * Math.min(1, l * l / (s.r * s.r)) <= h + .8) return false; return true; } const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c, qx = clamp(lx, -s.hx, s.hx), qz = clamp(lz, -s.hz, s.hz); if (hyp(lx - qx, lz - qz) > r) return false; if (s.slope) { const q = clamp(lz, -s.hz, s.hz); if (w.topAt(s, q) <= h + 1.15 || w.botAt(s, q) >= h + 2.3) return false; } return true; }
  node(x, y, z) { const ci = Math.floor((x + this.w.hx) / NC), cj = Math.floor((z + this.w.hz) / NC); let b = null, bd = 1e9; for (let r = 0; r < 5; r++) { for (let j = cj - r; j <= cj + r; j++)for (let i = ci - r; i <= ci + r; i++) { if (Math.max(Math.abs(i - ci), Math.abs(j - cj)) !== r || i < 0 || j < 0 || i >= this.nx || j >= this.nz) continue; const L = this.at[j * this.nx + i]; if (L) for (const n of L) { if (!n.on) continue; const dy = n.y - y, d = hyp(n.x - x, n.z - z) + (dy > .9 ? dy * 6 : -dy * .7); if (d < bd) { bd = d; b = n; } } } if (b && bd < (r + 1) * NC) break; } return b; }
  // called when floor falls away
  cut(x, z, r) { for (const n of this.N) if (n.on && this.w.ground(n.x, n.z) < -20 && this.w.support(n.x, n.z, n.y + .3) < n.y - 1) n.on = false; }
  path(a, b, cost) {
    if (!a || !b) return null; const st = ++this.stamp, H = this.heap; H.length = 0; const push = n => { let i = H.length; H.push(n); while (i > 0) { const p = (i - 1) >> 1; if (H[p].f <= n.f) break; H[i] = H[p]; i = p; } H[i] = n; }, pop = () => { const t = H[0], n = H.pop(); if (H.length) { let i = 0; for (; ;) { let c = 2 * i + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1].f < H[c].f) c++; if (H[c].f >= n.f) break; H[i] = H[c]; i = c; } H[i] = n; } return t; };
    a.g = 0; a.p = null; a.st = st; a.cl = 0; a.f = hyp(a.x - b.x, a.z - b.z); push(a); let it = 0, near = a, nd = a.f; while (H.length && it++ < 9000) { const n = pop(); if (n.cl === st) continue; n.cl = st; if (n === b) { near = b; break; } const hd = hyp(n.x - b.x, n.z - b.z) + Math.abs(n.y - b.y); if (hd < nd) { nd = hd; near = n; } for (const [m, d] of n.e) { if (!m.on || m.cl === st) continue; const g = n.g + d + m.pen + (cost ? cost(m) : 0); if (m.st !== st || g < m.g) { m.g = g; m.f = g + hyp(m.x - b.x, m.z - b.z) + Math.abs(m.y - b.y) * .5; m.p = n; m.st = st; push(m); } } }
    const P = []; for (let n = near; n; n = n.p)P.push(n); P.reverse(); P.full = near === b; return P;
  }
  // how much of the arena can be reached from here: used by the tests
  flood(a) { const seen = new Set([a]), q = [a]; while (q.length) { const n = q.pop(); for (const [m] of n.e) if (m.on && !seen.has(m)) { seen.add(m); q.push(m); } } return seen; }
}
