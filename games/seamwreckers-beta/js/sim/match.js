// Seamwreckers Beta: one match. Who is hurt, what is lying about, the lamps, the floor, the moving light, and who has won.
// Nothing here draws or makes a sound: it leaves notes in ev and the rest of the game reads them. Produced by Jack Orville Rose Jr
import { clamp, lerp, hyp, hyp3, angd, rng, damp, TAU } from '../core/math.js';
import { World, Nav } from './world.js';
import { Car, carHit } from './car.js';
import { WEAPONS, WLIST, ITEMS, DIFF, CARS, GAMES } from './data.js';
import { pins, fire, special, stepWeapons, zone } from './weapons.js';
import { Brain } from './ai.js';
import { BOSSES } from './bosses.js';
export const DT = 1 / 60;
const hit = {};
export class Match {
  // o: {game, land (built arena), players:[{id, human, team, spares}], rivals:[ids], diff, seed, boss, target, time}
  constructor(o) {
    this.o = o; this.seed = o.seed || 1; const R = rng(this.seed); this.rnd = R; this.rpick = R.pick; this.D = DIFF[o.diff ?? 1]; this.WEAPONS = WEAPONS; this.WLIST = WLIST; this.game = o.game; const L = this.land = o.land; this.w = L.w; this.nav = L.nav || (L.nav = new Nav(L.w)); this.belts = L.belts;
    this.t = 0; this.ev = []; this.shots = []; this.zones = []; this.rings = []; this.jaws = []; this.links = []; this.decoys = []; this.cars = []; this.targets = []; this.state = 'intro'; this.count = 3.4; this.over = 0; this.feed = [];
    this.lamps = L.lamps.map((l, i) => ({ ...l, i, on: l.on !== false, hp: 46, k: l.on === false ? 0 : 1, isLamp: true })); this.lint = []; this.lintT = 6;
    this.items = L.items.map((p, i) => ({ ...p, i, y: p.y ?? this.w.support(p.x, p.z, 60), up: true, t: 0, k: null })); this.items.forEach(p => this.stock(p));
    const spots = L.spawns.slice(); const n = o.players.length + o.rivals.length; let si = 0; const put = c => { const s = spots[si++ % spots.length]; const y = this.w.support(s.x, s.z, s.y !== undefined ? s.y + 1 : 40); c.reset(s.x, y, s.z, s.a); c.inv = 3.5; c.i = this.cars.length; this.cars.push(c); return c; };
    for (const p of o.players) put(new Car(this, p.id, { human: p.human, team: p.team || 0, spares: p.spares || 0, name: p.name || CARS[p.id].name, hpk: p.hpk || 1 }));
    for (const r of o.rivals) { const c = put(new Car(this, r.id || r, { team: r.team || 0, spares: o.rivalSpares || 0, hpk: o.rivalHp || 1 })); c.brain = new Brain(c, this); }
    this.rules = o.boss ? BOSSES[o.boss](this) : RULES[GAMES[o.game].id](this); this.humans = this.cars.filter(c => c.human >= 0); if (this.rules.init) this.rules.init();
  }
  // a rival that turns up in the middle of a fight
  join(id) { const c = new Car(this, id, { hpk: .55 }), s = this.spot(c); c.reset(s.x, this.w.support(s.x, s.z, (s.y || 0) + 3), s.z, s.a); c.i = this.cars.length; c.brain = new Brain(c, this); c.helper = true; this.cars.push(c); this.emit('join', c); return c; }
  emit(t, c, x) { this.ev.push(Object.assign({ t, c }, x)); }
  say(text, k) { this.emit('say', null, { text, k }); }
  stock(p) { const R = this.rnd, g = this.game; if (p.fix) { p.k = p.fix; return; } const L = []; for (const k of WLIST) if (WEAPONS[k].from <= g) for (let i = 0; i < WEAPONS[k].w + (WEAPONS[k].from === g && g ? 4 : 0); i++)L.push(k); for (const k in ITEMS) for (let i = 0; i < ITEMS[k].w * 1.6; i++)L.push(k); p.k = R.pick(L); }
  start() { this.state = 'play'; this.emit('go'); }
  // ---------- questions ----------
  foes(c) { const own = c.own || c, T = []; for (const o of this.cars) if (o !== own && o.alive && !(own.team && o.team === own.team)) T.push(o); for (const o of this.targets) if (o.alive && o.own !== own && !(own.boss && o.boss)) T.push(o); return T; }
  things(c) { const T = []; for (const o of this.cars) if (o !== c && o.alive && o.hidden <= 0 && !(c && c.team && o.team === c.team)) T.push(o); for (const o of this.targets) if (o.alive && !(c && c.boss && o.boss)) T.push(o); if (this.rules.lampsBreak) for (const l of this.lamps) if (l.on && l.hit !== false) T.push(l); return T; }
  nearest(c, max, own) { let b = null, d = max; for (const o of this.foes(own || c)) { if (o.hidden > 0) continue; const q = hyp(o.x - c.x, o.z - c.z) + Math.abs(o.y - c.y) * .8; if (q < d) { d = q; b = o; } } return b; }
  see(a, b) { return this.w.clear(a.x, a.y + 1.3, a.z, b.x, b.y + (b.ch || 1.2), b.z); }
  // the target in front of a car: near the middle of the view, not too far, and in sight
  lock(c, max, cone) { let b = null, bs = 1e9; for (const o of this.foes(c)) { if (o.hidden > 0) continue; const d = hyp(o.x - c.x, o.z - c.z); if (d > max || d < .5) continue; const a = Math.abs(angd(c.yaw, Math.atan2(o.x - c.x, o.z - c.z))); if (a > cone + 1.5 / d) continue; const s = d * .6 + a * 60; if (s < bs && this.see(c, o)) { bs = s; b = o; } } if (c.stormT > 0) return b; return b && b.stormT > 0 ? null : b; }
  lit(x, y, z) { let v = this.land.amb || 0; for (const l of this.lamps) if (l.k > .02) { const d2 = (x - l.x) ** 2 + (z - l.z) ** 2 + ((y - l.y) * .6) ** 2, r = l.r || 26; if (d2 < r * r) v += l.k * (l.i0 || 1) * (1 - d2 / (r * r)); } return v; }
  // can a rival tell where a car is? In the dark, with the lights off, only from close by
  notices(c, o, d) { if (this.game !== 0 || o.isLamp || !o.d) return true; if (d < 17 || o.loud > 0 || o.lights || (c.hurtBy === o && c.hurtT < 3)) return true; return this.lit(o.x, o.y, o.z) > .3; }
  mobbing(o, me) { let n = 0; for (const c of this.cars) if (c.brain && c !== me && c.alive && c.brain.tgt === o && c.brain.mode === 'hunt') n++; return n; }
  // ---------- harm ----------
  hurt(o, n, by, k) {
    if (o.alive === false || n <= 0 || this.state === 'over' && !o.boss) return; if (o.isLamp) { o.hp -= n; if (o.hp <= 0) this.dim(o, by); return; } if (!o.d || o.hurtf) { if (o.hurtf) o.hurtf(n, by, k); return; } if (o.inv > 0 || o.hidden > 0) return; if (o.shield > 0 && k !== 'dark' && k !== 'fall') { this.emit('plink', o, { k }); return; } if (o.ironT > 0 && k === 'pin') return; if (by && by.brain && o.human >= 0) n *= this.D.dmg; if (by && by.team && by.team === o.team && by !== o) return;
    o.hp -= n; o.hurtT = 0; o.lastK = k; if (by && by !== o) { o.hurtBy = by; if (by.stat) by.stat.dmg += n; } this.emit('hurt', o, { n, by, k }); if (o.hp <= 0) this.wreck(o, by, k);
  }
  blast(x, y, z, r, dmg, own, k, o = {}) {
    this.emit('boom', own, { x, y, z, r, k }); for (const c of this.things(null)) { if (own && own.team && c.team === own.team && c !== own) continue; if (own && own.boss && c.boss) continue; const d = hyp3(c.x - x, (c.y + (c.ch || .8) - y) * .7, c.z - z) - (c.hr || 1); if (d > r && c !== o.direct) continue; if (c === own && k !== 'button' && k !== 'thimble' && k !== 'decoy') continue; const f = c === o.direct ? 1 : clamp(1 - .62 * Math.max(0, d) / r) * (c === own ? .4 : 1); this.hurt(c, dmg * f, own, k); if (c.d && !c.anchor && c.inv <= 0) { const l = hyp(c.x - x, c.z - z) || 1; c.kx = (c.kx || 0) + (c.x - x) / l * (o.kick || 8) * f / c.d.mass; c.kz = (c.kz || 0) + (c.z - z) / l * (o.kick || 8) * f / c.d.mass; if (o.up) { c.vy = Math.max(c.vy, 0) + o.up * f / Math.sqrt(c.d.mass); c.gnd = false; c.air = 0; } } }
    for (const s of this.land.brk || []) if (s.on && hyp(s.x - x, s.z - z) < r + s.R) this.crack(s, dmg * 2, own);
  }
  crack(s, n, by) { if (!s.on) return; s.brk.hp -= n; if (s.brk.hp <= 0) { s.on = false; this.emit('smash', by, { s }); if (s.brk.item) { const p = { x: s.x, y: this.w.support(s.x, s.z, s.y1), z: s.z, up: true, t: 0, k: null, once: true }; this.stock(p); this.items.push(p); this.emit('item', null, { p }); } if (s.brk.boom) this.blast(s.x, s.y0 + 1, s.z, s.brk.boom, 24, by || { stat: {} }, 'jar', { kick: 13, up: 10 }); } }
  bump(c, s, v, nx, nz) { this.emit('bump', c, { v, s, nx, nz }); if (s && s.brk) this.crack(s, v * 3.2, c); if (v > 30 && c.inv <= 0) this.hurt(c, (v - 28) * .16, null, 'wall'); }
  ram(a, b, v, nx, nz) { this.emit('ram', a, { b, v, nx, nz, x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 + .8, z: (a.z + b.z) / 2 }); if (v < 17 || (a.team && a.team === b.team)) return; const ma = a.d.mass * a.scale, mb = b.d.mass * b.scale, k = Math.min(15, (v - 15) * .36); if ((a.ramT || 0) > this.t && a.ramB === b) return; a.ramT = b.ramT = this.t + .5; a.ramB = b; b.ramB = a; this.hurt(b, k * clamp(ma / mb, .4, 2.2) * (a.boosting ? 1.35 : 1) * .8, a, 'ram'); this.hurt(a, k * clamp(mb / ma, .4, 2.2) * (b.boosting ? 1.35 : 1) * .8, b, 'ram'); }
  fell(c) { if (!c.alive) return; if (c.fell) return; c.fell = 1; c.inv = 0; c.shield = 0; this.emit('fall', c); const by = c.hurtT < 5 ? c.hurtBy : null; if (this.rules.fall) return this.rules.fall(c, by); c.hp -= c.maxhp * .34; if (c.hp <= 0) this.wreck(c, by, 'fall'); else this.back(c); }
  back(c) { // put a car on the floor again, somewhere safe
    const s = this.spot(c); const hp = c.hp, keep = { ammo: c.ammo, sel: c.sel, spc: c.spc, turbo: c.turbo, lights: c.lights, stitches: 0 }; c.reset(s.x, this.w.support(s.x, s.z, (s.y || 0) + 3), s.z, s.a); c.hp = hp; Object.assign(c, keep); c.inv = 2.4; this.emit('back', c); }
  spot(c) { let b = null, bs = -1e9; for (const s of this.land.spawns) { if (this.w.hole(s.x, s.z) || this.w.support(s.x, s.z, (s.y || 0) + 2) < -20) continue; let d = 1e9; for (const o of this.cars) if (o !== c && o.alive) d = Math.min(d, hyp(o.x - s.x, o.z - s.z)); let v = Math.min(d, 60) + this.rnd() * 14; if (this.rules.spot) v += this.rules.spot(s, c); if (v > bs) { bs = v; b = s; } } if (!b) { const n = this.nav.N.filter(n => n.on), q = n[Math.floor(this.rnd() * n.length)]; b = { x: q.x, y: q.y, z: q.z, a: 0 }; } return b; }
  wreck(c, by, k) {
    if (!c.alive) return; c.alive = false; c.hp = 0; c.deadT = 0; c.stat.out++; if (by && by !== c && by.stat) { by.stat.wrecks++; if (by.human >= 0) by.stat.last = this.t; by.spc = Math.min(1, by.spc + .25); by.turbo = Math.min(100, by.turbo + 30); } this.links = this.links.filter(l => l.a !== c && l.b !== c); this.emit('wreck', c, { by, k }); this.feed.push({ c, by, k, t: this.t }); this.drop(c.x, c.y, c.z); this.rules.wreck(c, by, k);
  }
  drop(x, y, z) { const g = this.w.support(x, z, y + 1); if (g < -20) return; const p = { x, y: g, z, up: true, t: 0, k: this.rnd() < .5 ? 'patch' : null, once: true, die: 22 }; if (!p.k) this.stock(p); this.items.push(p); this.emit('item', null, { p }); }
  dim(l, by) { if (!l.on) return; l.on = false; this.emit('dim', by || null, { l }); }
  light(l) { l.on = true; l.hp = 46; this.emit('relight', null, { l }); }
  take(c, p) {
    const k = p.k; if (k === 'patch' || k === 'bigpatch') { if (c.hp >= c.maxhp - .5) return false; c.hp = Math.min(c.maxhp, c.hp + c.maxhp * (k === 'patch' ? .34 : 1)); c.mothsT = 0; } else if (k === 'wick') { if (c.turbo > 97) return false; c.turbo = 100; } else if (k === 'shield') c.shield = 7; else if (WEAPONS[k]) c.give(k); else if (k === 'spool') { c.thread++; c.stat.thread++; this.rules.wound && this.rules.wound(c); } p.up = false; p.t = 0; this.emit('take', c, { k, p }); return true;
  }
  // ---------- one tick: inp[i] is what player i is pressing ----------
  step(inp) {
    const dt = DT; if (this.state === 'intro') { this.count -= dt; const n = Math.ceil(this.count); if (n !== this.cn) { this.cn = n; if (n > 0 && n <= 3) this.emit('count', null, { n }); } if (this.count <= 0) this.start(); }
    const live = this.state !== 'intro'; if (live) this.t += dt; if (this.w.mov.length) this.w.move(this.mt = (this.mt || 0) + dt, dt);
    for (const c of this.cars) {
      if (c.loud > 0) c.loud -= dt; if (!c.alive) { c.deadT += dt; c.vx *= .96; c.vz *= .96; c.y += c.vy * dt; c.vy -= 24 * dt; const h = this.w.support(c.x, c.z, c.y + 1); if (c.y < h) { c.y = h; c.vy = 0; } continue; } let I = live ? (c.brain ? c.brain.drive(dt) : inp[c.human] || NONE) : NONE; if (this.state === 'over' && !c.brain) I = NONE; if (!live && c.brain) I = NONE; c.inp = I; if (c.anchor) { c.inv = Math.max(0, c.inv - dt); continue; }
      c.step(dt, I); if (!live) continue; c.stat.time += dt; if (I.lights) { c.lights = !c.lights; this.emit('lights', c); } if (I.lightsSet !== undefined) c.lights = I.lightsSet; if (I.next) c.cycle(1); if (I.prev) c.cycle(-1); if (I.pins) { if (pins(this, c, dt)) c.loud = 1; } if (I.fire) fire(this, c, (I.back || I.back2)); if (I.spc) special(this, c); c.spc = Math.min(1, c.spc + dt / c.d.cd * (c.brain ? .8 : 1) * (this.o.fast || 1));
      if (c.hidden <= 0) for (const p of this.items) if (p.up && Math.abs(p.y - c.y) < 2.4) { const dx = p.x - c.x, dz = p.z - c.z; if (dx * dx + dz * dz < 8.2) this.take(c, p); }
    }
    for (let i = 0; i < this.cars.length; i++) for (let j = i + 1; j < this.cars.length; j++) { const a = this.cars[i], b = this.cars[j]; if (a.alive && b.alive) carHit(a, b, this); }
    if (!live) return; stepWeapons(this, dt);
    for (let i = this.items.length - 1; i >= 0; i--) { const p = this.items[i]; p.t += dt; if (!p.up) { if (p.once) this.items.splice(i, 1); else if (p.t > (p.wait || 17)) { p.up = true; p.t = 0; this.stock(p); this.emit('item', null, { p }); } } else if (p.die && p.t > p.die || this.w.hole(p.x, p.z) && this.w.support(p.x, p.z, p.y + .5) < p.y - 3) { p.up = false; if (p.once) this.items.splice(i, 1); else p.t = -9999; } }
    for (const l of this.lamps) l.k = damp(l.k, l.on ? 1 : 0, l.on ? 2 : 3.5, dt);
    this.rules.step(dt); if (this.state === 'over') this.over += dt;
  }
  end(win, why) { if (this.state === 'over') return; this.state = 'over'; this.win = win; this.why = why; this.emit('end', win && win.d ? win : null, { why, win }); }
  left() { return this.cars.filter(c => c.alive || c.spares > 0); }
  // the shadow lint of the first game: it comes where it is dark, and light burns it off
  stepLint(dt) {
    const m = this, dark = m.lamps.length ? 1 - m.lamps.filter(l => l.on).length / m.lamps.length : 0; m.lintT -= dt; if (m.lintT <= 0 && m.lint.length < Math.round(dark * 11)) { m.lintT = 1.4 + m.rnd() * 2; const n = m.nav.N[Math.floor(m.rnd() * m.nav.N.length)]; if (n.on && m.lit(n.x, n.y, n.z) < .12) { m.lint.push({ x: n.x, y: n.y + .6, z: n.z, t: 0, on: null, hp: 1, s: m.rnd() * 9 }); m.emit('lint', null, { x: n.x, y: n.y, z: n.z }); } }
    for (let i = m.lint.length - 1; i >= 0; i--) {
      const l = m.lint[i]; l.t += dt; let burn = m.lit(l.x, l.y, l.z) > .34 ? 1 : 0; for (const c of m.cars) if (c.alive && c.lights) { const dx = l.x - c.x, dz = l.z - c.z, d = hyp(dx, dz); if (d < 21 && d > 1.5 && Math.abs(angd(c.yaw, Math.atan2(dx, dz))) < .45 && Math.abs(l.y - c.y) < 4) burn = 1; } l.hp -= burn * dt * 2.6; l.burn = burn; if (l.hp <= 0 || l.t > 40) { m.emit('lintend', null, { x: l.x, y: l.y, z: l.z }); m.lint.splice(i, 1); continue; }
      let b = null, bd = 34; for (const c of m.cars) if (c.alive && c.hidden <= 0 && m.lit(c.x, c.y, c.z) < .3) { const d = hyp(c.x - l.x, c.z - l.z) * (c.lights ? 1.5 : 1); if (d < bd) { bd = d; b = c; } } if (b) { const dx = b.x - l.x, dy = b.y + 1 - l.y, dz = b.z - l.z, q = hyp3(dx, dy, dz) || 1, v = burn ? 5 : 17.5; if (q > 1.6) { l.x += dx / q * v * dt; l.z += dz / q * v * dt; l.y += dy / q * v * dt; } else { m.hurt(b, 3.4 * dt, null, 'lint'); b.lintT = .3; } } else { l.x += Math.sin(l.s + m.t * .7) * dt * 3; l.z += Math.cos(l.s * 2 + m.t * .6) * dt * 3; } const g = m.w.support(l.x, l.z, l.y + 1); if (l.y < g + .6) l.y = g + .6;
    } for (const c of m.cars) if (c.lintT > 0) c.lintT -= dt;
  }
}
const NONE = { steer: 0, gas: 0, brake: 0, hand: false, turbo: false, hop: false };

/* ---------- the three games ---------- */
export const RULES = {
  // 1. The last light burning wins. Every wreck puts out the nearest lamp.
  lights(m) {
    return {
      lampsBreak: true, init() { m.goal = 'Last light burning'; }, wreck(c) { const L = m.lamps.filter(l => l.on && !l.keep).sort((a, b) => hyp(a.x - c.x, a.z - c.z) - hyp(b.x - c.x, b.z - c.z)); if (L.length > 1) m.dim(L[0]); if (c.spares > 0) { c.spares--; c.wait = 3; } },
      lights(c, b) { const lit = m.lit(c.x, c.y, c.z); if (b.mode === 'mend' && lit < .3 && m.D.aim < .1) return false; return true; },
      step(dt) { m.stepLint(dt); for (const c of m.cars) if (!c.alive && c.wait > 0) { c.wait -= dt; if (c.wait <= 0) { c.hp = c.maxhp; m.back(c); c.alive = true; c.hp = c.maxhp; c.inv = 3; } } finish(m); }
    };
  },
  // 2. Wind enough golden thread. The floor is being eaten.
  moths(m) {
    const need = m.o.target || 10; m.need = need; m.eat = (m.land.eat || []).map((e, i) => ({ ...e, i, at: 26 + i * (m.o.eatGap || 21), st: 0 })); let sp = 2; const spool = () => { const S = m.land.spools || m.land.items, up = m.items.filter(p => p.up && p.k === 'spool').length; if (up >= 4) return; for (let q = 0; q < 12; q++) { const s = m.rpick(S); if (m.w.hole(s.x, s.z)) continue; const y = m.w.support(s.x, s.z, (s.y ?? 40) + 1); if (y < -20 || m.items.some(p => p.up && hyp(p.x - s.x, p.z - s.z) < 5)) continue; const p = { x: s.x, y, z: s.z, up: true, t: 0, k: 'spool', once: true }; m.items.push(p); m.emit('item', null, { p }); return; } };
    const spill = (c, all) => { const n = Math.ceil(c.thread * (all ? 1 : .5)); c.thread -= n; for (let i = 0; i < n; i++) { const a = m.rnd() * TAU, r = 3 + m.rnd() * 6; let x = c.x + Math.sin(a) * r, z = c.z + Math.cos(a) * r; const n2 = m.nav.node(x, c.y, z); if (!n2) continue; const p = { x: n2.x + (m.rnd() - .5), y: n2.y, z: n2.z + (m.rnd() - .5), up: true, t: 0, k: 'spool', once: true, die: 30 }; m.items.push(p); m.emit('item', null, { p, x0: c.x, z0: c.z }); } };
    return {
      init() { m.goal = 'Wind ' + need + ' spools'; for (let i = 0; i < 4; i++)spool(); }, wound(c) { if (c.thread >= need) m.end(c, 'thread'); else if (c.thread === need - 2) m.emit('close', c); },
      want(c, b) { let best = null, v = 1e9; for (const p of m.items) if (p.up && p.k === 'spool') { const d = hyp(p.x - c.x, p.z - c.z) + Math.abs(p.y - c.y) * 2; if (d < v) { v = d; best = p; } } if (best && (v < 34 || b.mode !== 'mend' && b.temper > .95 && v < 80)) return best; return null; }, cost(n) { let k = 0; for (const e of m.eat) if (e.st === 1 && hyp(n.x - e.x, n.z - e.z) < e.r + 3) k += 40; return k; },
      wreck(c) { spill(c); c.wait = 3.6; }, fall(c, by) { if (by) by.stat.wrecks++; spill(c); c.alive = false; c.wait = 2.4; c.stat.out++; m.emit('wreck', c, { by, k: 'fall' }); },
      step(dt) {
        sp -= dt; if (sp <= 0) { sp = 3.2; spool(); } for (const c of m.cars) if (!c.alive) { c.wait -= dt; if (c.wait <= 0) { m.back(c); c.alive = true; c.hp = c.maxhp; c.fell = 0; c.inv = 3; } }
        for (const e of m.eat) { if (e.st === 0 && m.t > e.at) { e.st = 1; e.t = 0; m.emit('fray', null, { e }); } else if (e.st === 1) { e.t += dt; if (e.t > 6.5) { e.st = 2; eatFloor(m, e); m.emit('gone', null, { e }); } } }
        if (m.o.time && m.t > m.o.time) { const T = m.cars.slice().sort((a, b) => b.thread - a.thread || b.stat.wrecks - a.stat.wrecks); m.end(T[0], 'time'); }
      }
    };
  },
  // 3. One light, and it moves. Two spares each.
  unpick(m) {
    const L = m.land, B = m.beacon = { x: 0, y: 6, z: 0, r: 40, r0: L.beaconR || 40 }; const move = dt => { const p = L.beacon(m.mt || m.t, m); B.x = p.x; B.y = p.y; B.z = p.z; const n = m.cars.length ? m.left().length / m.cars.length : 1; B.r = damp(B.r, B.r0 * lerp(.62, 1, n) * clamp(1.05 - m.t / 520, .7, 1), .5, dt); };
    return {
      init() { m.goal = 'Outlast them in the light'; move(0); B.r = B.r0; }, inLight(c) { return hyp(c.x - B.x, c.z - B.z) < B.r; }, spot(s) { return hyp(s.x - B.x, s.z - B.z) < B.r * .9 ? 60 : 0; },
      want(c, b) { const d = hyp(c.x - B.x, c.z - B.z); if (d > B.r * (b.mode === 'lamp' ? .5 : .82)) { const p = L.beacon((m.mt || m.t) + 1.6, m); return { x: p.x, y: m.w.support(p.x, p.z, p.gy !== undefined ? p.gy + 1 : p.y), z: p.z, mode: 'lamp' }; } return null; }, cost(n) { return hyp(n.x - B.x, n.z - B.z) > B.r ? 1.5 : 0; },
      wreck(c) { if (c.spares > 0) { c.spares--; c.wait = 3; } }, step(dt) { move(dt); for (const c of m.cars) { if (c.alive) { const out = hyp(c.x - B.x, c.z - B.z) > B.r; c.dark = out ? c.dark + dt : Math.max(0, c.dark - dt * 2.5); if (c.dark > 1.2) m.hurt(c, (3.2 + Math.min(9, c.dark * 1.1)) * dt * (c.brain ? .85 : 1), null, 'dark'); } else if (c.wait > 0) { c.wait -= dt; if (c.wait <= 0) { m.back(c); c.alive = true; c.hp = c.maxhp; c.inv = 3; c.dark = 0; c.fell = 0; } } } finish(m); }
    };
  },
};
export function finish(m) { if (m.state !== 'play') return; const H = m.humans, alive = c => c.alive || c.wait > 0; const L = m.cars.filter(alive); if (H.length && !H.some(alive)) { const r = L.sort((a, b) => b.hp - a.hp)[0]; m.end(r || null, 'out'); return; } const teams = new Set(L.map(c => c.team ? 't' + c.team : 'c' + c.i)); if (teams.size <= 1) m.end(L[0] || null, 'last'); }
export function eatFloor(m, e) { const w = m.w, r = e.r; for (let j = 0; j < w.gh; j++)for (let i = 0; i < w.gw; i++) { const x = (i - 4) * w.gres - w.hx, z = (j - 4) * w.gres - w.hz, d = hyp(x - e.x, z - e.z); if (d > r * 1.3) continue; const a = Math.atan2(x - e.x, z - e.z); if (d < r * (1 + .13 * Math.sin(a * 3 + e.i * 2) + .09 * Math.sin(a * 7 + e.i) + .04 * Math.sin(a * 13))) w.mask[j * w.gw + i] = 255; } for (const s of w.S) if (s.loose && s.on && hyp(s.x - e.x, s.z - e.z) < r * .9) { s.on = false; m.emit('sink', null, { s }); } m.maskV = (m.maskV || 0) + 1; m.nav.cut(e.x, e.z, r); }
