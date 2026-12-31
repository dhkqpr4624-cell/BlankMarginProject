/** Pure turn-based rules: no rendering, no DOM. The view replays the events this returns. */
import { ENEMIES, ITEMS, JOBS, SKILLS, type Atk, type ESkill, type Skill, type Stat, type Status, type Item } from '../data/combat';
import { G, stats, hasP, usable, type Hero, type HeroId } from '../core/state';
import { clamp } from '../core/util';
export interface Unit {
  uid: string; id: string; n: string; side: 'hero' | 'foe'; lv: number; hp: number; mhp: number; sp: number; msp: number; atk: number; mag: number; def: number; res: number; spd: number; crit: number; ink: number; spent: boolean; buffs: Partial<Record<Stat, { v: number; t: number }>>; st: Partial<Record<Status, number>>; knots: number; kmax: number; broken: number; weak: Atk[]; known: Atk[]; guard: boolean; guardT: number; ult: number; hero?: Hero; boss?: boolean; next?: ESkill; tele?: ESkill; ko: boolean; endured?: boolean; regen: number; vars: Record<string, any>; veil: number; veilT: number; erased: number; first?: boolean; phase: number;
}
export type Ev = { t: 'act' | 'dmg' | 'heal' | 'sp' | 'break' | 'mend' | 'status' | 'cure' | 'buff' | 'msg' | 'ko' | 'revive' | 'ink' | 'reveal' | 'tele' | 'veil' | 'phase' | 'round' | 'summon' | 'miss' | 'gold' | 'erase' | 'end' | 'ult'; u?: Unit; to?: Unit; v?: number; weak?: boolean; crit?: boolean; el?: Atk; fx?: string; n?: string; knot?: boolean; st?: Status; mag?: boolean; kind?: string; skill?: Skill | ESkill; stat?: Stat; };
export type Cmd = { k: 'attack'; el: Atk; to: Unit; boost: number } | { k: 'skill'; id: string; to?: Unit; boost: number } | { k: 'item'; id: string; to?: Unit } | { k: 'defend' } | { k: 'flee' } | { k: 'pass' };
export type InsightKind = 'math' | 'korean' | 'science' | 'social' | 'english' | 'practical' | 'logic';
export const INSIGHT: Record<InsightKind, { n: string; d: string }> = {
  math: { n: '이치를 풀다', d: '적 하나의 매듭 -3, 나머지 -1' }, korean: { n: '속뜻을 읽다', d: '다음 행동 간파, 적 공격 약화' }, science: { n: '성질을 간파하다', d: '모든 약점 공개, 약점 피해 증가' }, social: { n: '정세를 살피다', d: '아군 방어 강화와 체력 회복' }, english: { n: '먼 말로 부르다', d: '아군 전체 필력 +2' }, practical: { n: '손을 쓰다', d: '아군 전체 회복과 상태 정화' }, logic: { n: '묘수를 두다', d: '비기 게이지 +35, 필력 +1' },
};
export const POT: Partial<Record<Stat, number>> = {};
export const foeStats = (lv: number, k: any) => ({ hp: Math.round((105 + 72 * lv + 3.1 * lv * lv) * k.hp), atk: Math.round((17 + 5.7 * lv) * k.atk), mag: Math.round((17 + 5.7 * lv) * k.mag), def: Math.round((8 + 3.7 * lv) * k.def), res: Math.round((8 + 3.7 * lv) * k.res), spd: Math.round((20 + 1.6 * lv) * k.spd) });
export class Battle {
  heroes: Unit[]; foes: Unit[]; order: Unit[] = []; nextOrder: Unit[] = []; round = 0; idx = -1; over: null | 'win' | 'lose' | 'flee' = null; insightCd = 0; insightUses = 0; flip = false; weakBoost = 0; goldBonus = 0; lastKinds: Record<string, string> = {}; ev: Ev[] = [];
  constructor(party: HeroId[], foes: { id: string; lv: number }[], public opt: { boss?: boolean; learning?: boolean; noFlee?: boolean; assist?: number; rnd?: () => number } = {}) {
    this.heroes = party.map(id => { const h = G.heroes[id]!, s = stats(h); return this.mk({ uid: id, id, n: HN[id], side: 'hero', lv: h.lv, hp: Math.max(1, Math.min(h.hp, s.hp)), mhp: s.hp, sp: Math.min(h.sp, s.sp), msp: s.sp, atk: s.atk, mag: s.mag, def: s.def, res: s.res, spd: s.spd, crit: s.crit, ink: 1 + (hasP(h, 'inkstart') ? 1 : 0), hero: h, ult: h.ult }); });
    const pn = party.length; this.foes = foes.map((f, i) => this.mkFoe(f.id, f.lv, i, pn)); const cnt: Record<string, number> = {}; this.foes.forEach(f => { const same = this.foes.filter(x => x.id === f.id).length; if (same > 1) { cnt[f.id] = (cnt[f.id] ?? 0) + 1; f.n += ' ' + 'ABCD'[cnt[f.id] - 1]; } });
  }
  r = () => (this.opt.rnd ?? Math.random)();
  private mk(o: Partial<Unit>): Unit { return { ink: 0, spent: false, buffs: {}, st: {}, knots: 0, kmax: 0, broken: 0, weak: [], known: [], guard: false, guardT: 0, ult: 0, ko: false, regen: 0, vars: {}, veil: 0, veilT: 0, erased: 0, phase: 1, crit: 4, sp: 999, msp: 999, ...o } as Unit; }
  mkFoe(id: string, lv: number, i: number, pn: number) {
    const e = ENEMIES[id], s = foeStats(lv, e), hs = e.boss ? [.32, .5, .8, 1.12][pn - 1] : [.6, .8, .95, 1][pn - 1], as = [.8, .88, .96, 1][pn - 1]; const aid = 1 - (this.opt.assist ?? 0) * .1, hp = Math.round(s.hp * hs * (1 - (this.opt.assist ?? 0) * .06)); /* gentler after each retry */ const seen = (G.seen[id] ?? []) as Atk[];
    return this.mk({ uid: id + i + '_' + Math.floor(Math.random() * 1e6), id, n: e.n, side: 'foe', lv, hp, mhp: hp, atk: Math.round(s.atk * as * aid), mag: Math.round(s.mag * as * aid), def: s.def, res: s.res, spd: s.spd, weak: e.weak, known: e.weak.filter(w => seen.includes(w)), knots: e.k + (e.boss && pn > 2 ? 2 : 0), kmax: e.k + (e.boss && pn > 2 ? 2 : 0), boss: e.boss, veil: this.opt.learning ? 1 : e.boss ? 1 : 0 });
  }
  get live() { return this.heroes.filter(h => !h.ko && !h.erased); } get liveF() { return this.foes.filter(f => !f.ko); }
  get cur() { return this.order[this.idx]; }
  stat(u: Unit, s: Stat) { const b = u.buffs[s]; let v = u[s] * (b ? (b.v > 0 ? 1.4 : .68) : 1); if (u.st.burn && s === 'atk') v *= .88; return v; }
  private e(o: Ev) { this.ev.push(o); return o; }
  private flush() { const e = this.ev; this.ev = []; return e; }
  start(): Ev[] { for (const h of this.heroes) if (hasP(h.hero!, 'reveal')) for (const f of this.foes) this.reveal(f, 1); this.newRound(); return this.flush(); }
  private speed(u: Unit) { return this.stat(u, 'spd') * (.9 + this.r() * .2) * (u.st.freeze ? .5 : 1) + (u.first ? 1e5 : 0) + (this.round === 1 && u.hero && hasP(u.hero, 'first') ? 9e4 : 0); }
  private sorted() { const a = [...this.heroes, ...this.foes].filter(u => !u.ko && !u.erased && u.broken < 2).map(u => ({ u, s: this.speed(u) })); if (this.heroes.length > 2) for (const f of this.liveF) if (f.boss && f.broken < 2) a.push({ u: f, s: this.speed(f) % 1e5 * .5 }); /* bosses act twice against a full party */ a.sort((x, y) => this.flip && !x.u.first && !y.u.first ? x.s - y.s : y.s - x.s); return a.map(x => x.u); }
  private newRound() {
    this.round++; if (this.insightCd > 0) this.insightCd--; if (this.weakBoost > 0) this.weakBoost--;
    for (const h of this.heroes) { if (h.erased > 0) { h.erased--; if (!h.erased) this.e({ t: 'mend', to: h, n: `${h.n}의 모습이 돌아왔다` }); } if (h.ko) continue; if (this.round > 1 && !h.erased) { if (!h.spent || (hasP(h.hero!, 'inkup') && this.r() < .3)) h.ink = Math.min(5, h.ink + 1); } h.spent = false; h.guard = false; }
    for (const f of this.liveF) { if (f.broken > 0) { f.broken--; if (!f.broken) { f.knots = f.kmax; f.first = true; this.e({ t: 'mend', to: f, n: `${f.n}의 매듭이 다시 묶였다` }); } } if (!f.veil && f.boss && this.opt.learning) { f.veilT--; if (f.veilT <= 0) { f.veil = 1; this.e({ t: 'veil', to: f, v: 1 }); } } else if (f.veil > 0 && f.veil < 1) { f.veilT--; if (f.veilT <= 0) f.veil = 1; } if (!f.broken) this.plan(f); }
    this.order = this.sorted(); this.nextOrder = this.sorted(); this.order.forEach(u => u.first = false); this.idx = -1; this.e({ t: 'round', v: this.round });
  }
  private plan(f: Unit) {
    const e = ENEMIES[f.id]; if (f.tele && f.vars.teleR < this.round) { f.next = f.tele; return; } let L = e.sk.filter(s => !(s.tele && (this.round < 2 || f.tele)) && !(s.sumn && this.foes.filter(x => x.id === s.sumn && !x.ko).length) && !(s.special === 'erase' && (this.live.length < 2 || f.vars.er === this.round - 1)) && !(s.special === 'icearmor' && f.vars.ice) && !(s.heal && !s.sumn && this.liveF.every(x => x.hp > x.mhp * .85)));
    if (f.vars.last && L.length > 1) L = L.filter(s => s.n !== f.vars.last || (!s.special && !s.buff && !s.tele)); const T = L.reduce((a, s) => a + (s.w ?? 1), 0); let q = this.r() * T; f.next = L.find(s => (q -= s.w ?? 1) <= 0) ?? L[0];
    if (f.id === 'furnace' && (f.vars.heat ?? 0) >= 5) f.next = { n: '대폭발', el: 'fire', mag: true, pw: 2.0, tg: 'all', fx: 'fire', special: 'boom' };
  }
  /** advance to the next unit able to act */
  advance(): { u: Unit | null; ev: Ev[] } {
    for (let guard = 0; guard < 60; guard++) {
      if (this.check()) return { u: null, ev: this.flush() }; this.idx++; if (this.idx >= this.order.length) { this.newRound(); continue; } const u = this.cur; if (u.ko || u.erased || u.broken) continue;
      if (u.side === 'hero' && hasP(u.hero!, 'spregen')) u.sp = Math.min(u.msp, u.sp + Math.round(u.msp * .04));
      for (const k of ['stun', 'sleep', 'freeze'] as Status[]) if (u.st[k]) { this.e({ t: 'msg', u, n: `${u.n}: ${k === 'stun' ? '기절해 움직일 수 없다' : k === 'sleep' ? '잠들어 있다' : '얼어붙었다'}`, st: k }); u.st[k]!--; if (!u.st[k]) delete u.st[k]; this.after(u); return { u: null, ev: this.flush() }; }
      return { u, ev: this.flush() };
    } return { u: null, ev: this.flush() };
  }
  private after(u: Unit) {
    if (!u.ko) { if (u.st.poison) this.hurt(u, Math.max(1, Math.round(u.mhp * (u.boss ? .012 : .06))), { fx: 'ink' }); if (!u.ko && u.st.burn) this.hurt(u, Math.max(1, Math.round(u.mhp * (u.boss ? .01 : .05))), { fx: 'fire' }); if (!u.ko && u.regen > 0) { u.regen--; this.healU(u, Math.round(u.mhp * .13)); } }
    for (const k of Object.keys(u.buffs) as Stat[]) { const b = u.buffs[k]!; if (--b.t <= 0) delete u.buffs[k]; } for (const k of ['poison', 'burn', 'silence', 'blind', 'mark'] as Status[]) if (u.st[k]) { u.st[k]!--; if (!u.st[k]) delete u.st[k]; } if (u.guardT > 0) u.guardT--;
  }
  private hurt(t: Unit, v: number, o: Partial<Ev> = {}) {
    if (t.ko) return; if (t.side === 'hero' && v >= t.hp && t.hp > 1 && !t.endured && hasP(t.hero!, 'endure')) { v = t.hp - 1; t.endured = true; this.e({ t: 'msg', n: `${t.n}: 아직 쓰러질 수 없다!` }); } t.hp = Math.max(0, t.hp - v); this.e({ t: 'dmg', to: t, v, ...o }); if (t.st.sleep && v > 0) delete t.st.sleep; this.gauge(t, 6 + v / t.mhp * 60);
    if (t.boss && t.phase === 1 && t.hp <= t.mhp / 2 && t.hp > 0) { t.phase = 2; t.vars.angry = 1; if (!this.opt.learning || t.veil < 1) { t.veil = 1; t.veilT = 99; } t.kmax += 1; if (!t.broken) t.knots = Math.max(t.knots, t.kmax - 2); this.e({ t: 'phase', to: t }); this.e({ t: 'veil', to: t, v: 1 }); }
    if (t.hp <= 0) { t.ko = true; t.st = {}; t.buffs = {}; t.regen = 0; t.ink = 0; this.e({ t: 'ko', to: t }); if (t.side === 'foe') G.kills[t.id] = (G.kills[t.id] ?? 0) + 1; }
  }
  private healU(t: Unit, v: number) { if (t.ko) return; v = Math.round(Math.min(v, t.mhp - t.hp)); t.hp += v; this.e({ t: 'heal', to: t, v }); }
  private gauge(u: Unit, v: number) { if (u.side !== 'hero' || u.ko) return; u.ult = clamp(u.ult + v * (hasP(u.hero!, 'ult') ? 1.25 : 1) * .55, 0, 100); }
  private buff(t: Unit, b: Partial<Record<Stat, number>>, turns: number, by: Unit) { if (t.ko) return; const ex = by.side === 'hero' && by.hero ? (Object.values(b)[0]! > 0 ? hasP(by.hero, 'buff') : hasP(by.hero, 'debuff')) ? 1 : 0 : 0; for (const k in b) { const v = b[k as Stat]!, c = t.buffs[k as Stat]; if (c && Math.sign(c.v) !== Math.sign(v)) delete t.buffs[k as Stat]; else t.buffs[k as Stat] = { v, t: Math.min(9, Math.max(c?.t ?? 0, 0) * .5 + turns + ex + (t === by ? 1 : 0)) }; this.e({ t: 'buff', to: t, stat: k as Stat, v }); } }
  private status(t: Unit, s: Status, p: number, turns: number) { if (t.ko) return; if (t.boss && ['stun', 'sleep', 'freeze'].includes(s)) return; if (t.hero) { if (hasP(t.hero, 'resist')) p *= .5; if (hasP(t.hero, 'immune') && (s === 'poison' || s === 'burn')) return; } if (this.r() < p) { t.st[s] = Math.max(t.st[s] ?? 0, turns); this.e({ t: 'status', to: t, st: s }); } }
  reveal(f: Unit, n: number) { for (const w of f.weak) { if (n <= 0) break; if (!f.known.includes(w)) { f.known.push(w); this.note(f, w); n--; this.e({ t: 'reveal', to: f, el: w }); } } }
  private note(f: Unit, w: Atk) { const s = (G.seen[f.id] ??= []); if (!s.includes(w)) s.push(w); }
  private strike(u: Unit, t: Unit, el: Atk, pw: number, mag: boolean, o: { fx?: string; knot?: number; boost?: number; drain?: number } = {}) {
    if (t.ko || t.erased) return 0; const phys = !mag; if (phys && u.st.blind && this.r() < .5 || phys && t.hero && hasP(t.hero, 'evade') && this.r() < .12) { this.e({ t: 'miss', u, to: t }); return 0; }
    const A = this.stat(u, mag ? 'mag' : 'atk'), D = this.stat(t, mag ? 'res' : 'def'); let v = Math.max(A * pw * .22, A * pw * 1.9 - D * .95 * Math.min(1, .35 + pw * .65)); const weak = t.weak.includes(el), crit = phys && this.r() * 100 < u.crit * (1 + (o.boost ?? 0) * .4);
    if (weak) v *= 1.35 * (this.weakBoost ? 1.25 : 1); if (crit) v *= 1.4; if (t.broken) v *= u.hero && hasP(u.hero, 'knothit') ? 2.2 : 1.95; if (t.guard) v *= .5; if (mag && u.hero && hasP(u.hero, 'elem')) v *= 1.12; if (t.vars.ice && phys) v *= .15; if (t.veil && !t.broken) v *= 1 - .62 * t.veil; if (u.boss && u.phase === 2) v *= 1.1; v *= .95 + this.r() * .1; v = Math.max(1, Math.round(v));
    let knot = false; if (t.side === 'foe' && !t.broken && weak && !(t.vars.duel && t.vars.duel !== u.uid)) { knot = true; if (!t.known.includes(el)) { t.known.push(el); this.note(t, el); this.e({ t: 'reveal', to: t, el }); } t.knots = Math.max(0, t.knots - 1 - (o.knot ?? 0)); } if (t.vars.ice && (el === 'fire')) { t.vars.ice = 0; this.e({ t: 'msg', n: '얼음 갑옷이 녹아내렸다!' }); } if (t.id === 'furnace' && el === 'ice') t.vars.heat = Math.max(0, (t.vars.heat ?? 0) - 1);
    this.hurt(t, v, { weak, crit, el, fx: o.fx, knot, mag, u }); if (u.side === 'hero') this.gauge(u, 2.5); if (o.drain) this.healU(u, Math.round(v * o.drain));
    if (knot && t.knots === 0 && !t.ko) this.unravel(t); return v;
  }
  private unravel(t: Unit) { t.broken = 2; t.tele = undefined; t.next = undefined; t.vars.duel = undefined; t.vars.ice = 0; if (t.id === 'furnace') t.vars.heat = 0; if (t.veil) { t.veil = 0; t.veilT = 3; } this.e({ t: 'break', to: t }); }
  private cover(t: Unit) { const g = this.live.find(h => h.guardT > 0 && h !== t); return g ?? t; }
  cost(u: Unit, s: Skill) { return Math.round(s.sp * (u.hero && hasP(u.hero, 'saver') ? .8 : 1)); }
  // ------------------------------------------------ hero commands
  act(c: Cmd): Ev[] {
    const u = this.cur; const kind = c.k === 'skill' ? 's' + c.id : c.k === 'attack' ? 'a' + c.el : c.k;
    if (c.k === 'attack') { const b = this.spend(u, c.boost); this.e({ t: 'act', u, to: c.to, n: '공격', kind: 'attack', el: c.el, v: b }); const T = c.to; for (let i = 0; i <= b; i++) this.strike(u, T.ko ? this.liveF[0] ?? T : T, c.el, 1, false, { fx: ({ sword: 'slash', dagger: 'slash', axe: 'slash', spear: 'pierce', bow: 'pierce', staff: 'impact' } as any)[c.el], boost: b }); }
    else if (c.k === 'skill') { const s = SKILLS[c.id], b = this.spend(u, c.boost); if (s.ult) u.ult = 0; else u.sp = Math.max(0, u.sp - this.cost(u, s)); this.e({ t: s.ult ? 'ult' : 'act', u, to: c.to, n: s.n, kind: 'skill', skill: s, v: b }); this.skill(u, s, c.to, b); }
    else if (c.k === 'item') { const i = ITEMS[c.id]; G.inv[c.id]--; if (!G.inv[c.id]) delete G.inv[c.id]; this.e({ t: 'act', u, to: c.to, n: i.n, kind: 'item' }); this.item(u, i, c.to); }
    else if (c.k === 'defend') { u.guard = true; u.first = true; if (hasP(u.hero!, 'guardink')) u.ink = Math.min(5, u.ink + 1); this.e({ t: 'act', u, n: '방어', kind: 'defend' }); }
    else if (c.k === 'flee') { this.e({ t: 'act', u, n: '도망', kind: 'flee' }); const a = this.live.reduce((s, h) => s + h.spd, 0) / this.live.length, f = this.liveF.reduce((s, h) => s + h.spd, 0) / this.liveF.length; if (this.r() < clamp(.55 + (a / f - 1) * .6 + this.round * .08, .3, .95)) { this.over = 'flee'; this.e({ t: 'end', n: 'flee' }); return this.flush(); } this.e({ t: 'msg', n: '길이 막혔다!' }); }
    const g = this.liveF.find(f => f.id === 'proof'); if (g && !g.broken && (c.k === 'attack' || c.k === 'skill') && this.lastKinds[u.uid] === kind) { this.e({ t: 'msg', n: '“중복 행동 발견.” 교정자의 붉은 펜이 날아든다!' }); this.strike(g, u, 'spear', .75, false, { fx: 'pierce' }); } this.lastKinds[u.uid] = kind;
    this.after(u); this.check(); return this.flush();
  }
  private spend(u: Unit, b: number) { b = clamp(b, 0, Math.min(3, u.ink)); if (b) { u.ink -= b; u.spent = true; for (const f of this.liveF) if (f.id === 'kraken') f.vars.debt = Math.min(12, (f.vars.debt ?? 0) + b); this.e({ t: 'ink', to: u, v: -b }); } return b; }
  private skill(u: Unit, s: Skill, to: Unit | undefined, b: number) {
    const k = 1 + b * .5, side = s.tg === 'ally' || s.tg === 'party' || s.tg === 'self'; let T: Unit[] = s.tg === 'self' ? [u] : s.tg === 'ally' ? [to ?? u] : s.tg === 'party' ? this.heroes.filter(h => !h.erased) : s.tg === 'all' ? this.liveF.slice() : s.tg === 'one' ? [to && !to.ko ? to : this.liveF[0]] : []; T = T.filter(Boolean);
    if (s.el && s.pw) { const n = s.hits ?? 1, els: Atk[] = s.id === 'theo7' ? ['fire', 'ice', 'bolt'] : s.id === 'noa7' ? ['light', 'dark', 'light'] : []; for (let h = 0; h < n; h++) { const L = s.tg === 'rand' ? [this.liveF[Math.floor(this.r() * this.liveF.length)]].filter(Boolean) : T; const el = els[h] ?? s.el; for (const t of L) this.strike(u, t, el, s.pw * k, !!s.mag, { fx: els[h] ?? s.fx, knot: s.knot, boost: b, drain: s.drain }); } } else if (!side && !s.st) for (const t of T) this.e({ t: 'msg', to: t, fx: s.fx });
    if (s.gold) { const g = Math.round(12 + u.lv * 6 * k); this.goldBonus += g; this.e({ t: 'gold', v: g }); }
    for (const t of T) { if (side) this.e({ t: 'msg', to: t, fx: s.fx }); if (s.revive && t.ko) { t.ko = false; t.hp = Math.round(t.mhp * Math.min(1, s.revive * k)); this.e({ t: 'revive', to: t, v: t.hp }); if (!this.order.slice(this.idx + 1).includes(t)) this.order.push(t); } if (t.ko) continue; if (s.cure) { t.st = {}; for (const q of Object.keys(t.buffs) as Stat[]) if (t.buffs[q]!.v < 0) delete t.buffs[q]; this.e({ t: 'cure', to: t }); }
      if (s.heal) this.healU(t, (this.stat(u, 'mag') * s.heal + t.mhp * .06) * k * (hasP(u.hero!, 'heal') ? 1.2 : 1)); if (s.sp2) { const v = Math.round(t.msp * s.sp2 * k); t.sp = Math.min(t.msp, t.sp + v); this.e({ t: 'sp', to: t, v }); } if (s.ink) { t.ink = Math.min(5, t.ink + s.ink + b); this.e({ t: 'ink', to: t, v: s.ink + b }); } if (s.regen) { t.regen = s.regen + b; } if (s.guard) t.guardT = (s.turns ?? 2) + 1 + b;
      if (s.buff) this.buff(t, s.buff, (s.turns ?? 3) + b, u); if (s.st) this.status(t, s.st, (s.stp ?? .5) + b * .15, (s.stt ?? 2)); if (s.reveal) this.reveal(t, s.reveal + b); }
  }
  private item(u: Unit, i: Item, to?: Unit) {
    const k = hasP(u.hero!, 'item') ? 1.5 : 1; if (i.dmg) { for (const f of this.liveF.slice()) { const w = f.weak.includes(i.el!); const v = Math.round((90 + u.lv * 24) * (w ? 1.35 : 1) * k * (f.veil && !f.broken ? .5 : 1) * (f.boss ? 1 : 1)); if (w && !f.broken) { f.knots = Math.max(0, f.knots - 1); if (!f.known.includes(i.el!)) { f.known.push(i.el!); this.note(f, i.el!); this.e({ t: 'reveal', to: f, el: i.el }); } } if (f.id === 'furnace' && i.el === 'ice') f.vars.heat = Math.max(0, (f.vars.heat ?? 0) - 2); this.hurt(f, v, { fx: i.el, el: i.el, weak: w, knot: w, mag: true }); if (w && f.knots === 0 && !f.ko && !f.broken) this.unravel(f); } return; }
    for (const t of i.all ? this.heroes.filter(h => !h.erased) : [to ?? u]) { this.e({ t: 'msg', to: t, fx: 'heal' }); if (i.revive && t.ko) { t.ko = false; t.hp = Math.round(t.mhp * Math.min(1, i.revive * k)); this.e({ t: 'revive', to: t, v: t.hp }); if (!this.order.slice(this.idx + 1).includes(t)) this.order.push(t); continue; } if (t.ko) continue; if (i.cure) { t.st = {}; this.e({ t: 'cure', to: t }); } if (i.heal) this.healU(t, i.heal * k); if (i.sp) { const v = Math.round(Math.min(t.msp - t.sp, i.sp * k)); t.sp += v; this.e({ t: 'sp', to: t, v }); } if (i.ink) { t.ink = Math.min(5, t.ink + i.ink); this.e({ t: 'ink', to: t, v: i.ink }); } }
  }
  /** Insight: knowledge as a tactical action. grade 2 = solved first try, 1 = solved after hint, 0 = learned from the explanation */
  insight(kind: InsightKind, grade: 0 | 1 | 2, target?: Unit): Ev[] {
    const u = this.cur; this.insightUses++; this.insightCd = 2 - (this.heroes.some(h => !h.ko && hasP(h.hero!, 'insight')) ? 1 : 0); const f = this.liveF, T = target && !target.ko ? target : f.find(x => x.boss) ?? f[0], half = grade === 1; this.e({ t: 'act', u, n: '통찰', kind: 'insight' });
    if (grade === 0) { for (const x of f) if (x.veil === 1) { x.veil = .45; x.veilT = 2; this.e({ t: 'veil', to: x, v: .45 }); } u.ink = Math.min(5, u.ink + 1); this.e({ t: 'ink', to: u, v: 1 }); this.after(u); return this.flush(); }
    for (const x of f) if (x.veil) { x.veil = 0; x.veilT = half ? 2 : 3; this.e({ t: 'veil', to: x, v: 0 }); } for (const x of f) if (x.vars.debt) { x.vars.debt = 0; this.e({ t: 'msg', n: '장부의 빚을 바로잡았다!' }); } if (T?.vars.ice) T.vars.ice = 0; for (const h of this.heroes) if (h.erased) { h.erased = 0; this.e({ t: 'mend', to: h, n: `${h.n}의 이름을 다시 불러냈다!` }); this.order.push(h); }
    const L = this.live; switch (kind) {
      case 'math': for (const x of f.slice()) if (!x.broken) { x.knots = Math.max(0, x.knots - (x === T ? (half ? 2 : 3) : half ? 0 : 1)); this.e({ t: 'msg', to: x, fx: 'insight' }); if (!x.knots) this.unravel(x); } break;
      case 'korean': for (const x of f) { x.vars.read = 3; this.buff(x, half ? { atk: -1 } : { atk: -1, mag: -1 }, 2, u); } break;
      case 'science': for (const x of f) this.reveal(x, half ? 2 : 9); this.weakBoost = half ? 2 : 3; break;
      case 'social': for (const h of L) { this.buff(h, { def: 1, res: 1 }, half ? 2 : 3, h); this.healU(h, h.mhp * (half ? .08 : .15)); } break;
      case 'english': for (const h of L) { h.ink = Math.min(5, h.ink + (half ? 1 : 2)); this.e({ t: 'ink', to: h, v: half ? 1 : 2 }); } break;
      case 'practical': for (const h of L) { h.st = {}; this.healU(h, h.mhp * (half ? .15 : .28)); } break;
      case 'logic': for (const h of L) { h.ult = Math.min(100, h.ult + (half ? 18 : 35)); h.ink = Math.min(5, h.ink + 1); this.e({ t: 'ink', to: h, v: 1 }); } break;
    }
    if (L.some(h => hasP(h.hero!, 'learn'))) for (const h of L) this.healU(h, h.mhp * .08); this.after(u); this.check(); return this.flush();
  }
  // ------------------------------------------------ enemy turn
  foe(): Ev[] {
    const u = this.cur, s = u.next ?? ENEMIES[u.id].sk[0]; if (u.vars.read) u.vars.read--; const L = this.live; if (!L.length) { this.check(); return this.flush(); }
    if (s.tele && u.tele !== s) { u.tele = s; u.vars.teleR = this.round; this.e({ t: 'tele', u, n: s.n, skill: s }); if (u.boss && this.order.indexOf(u, this.idx + 1) > 0) this.plan(u); this.after(u); this.check(); return this.flush(); } if (u.tele === s) u.tele = undefined;
    if (u.st.silence && s.mag) { this.e({ t: 'msg', u, n: `${u.n}: 말을 잃어 아무것도 하지 못한다` }); this.after(u); return this.flush(); } u.vars.last = s.n; this.e({ t: 'act', u, n: s.n, kind: 'foe', skill: s });
    const duel = u.vars.duel && L.find(h => h.uid === u.vars.duel); const pick1 = () => { if (duel) return duel; const w = L.map(h => 1 + (h.hp / h.mhp < .35 ? .25 : 0) + (h.st.mark ? 2 : 0)); let q = this.r() * w.reduce((a, b) => a + b, 0); return L[Math.max(0, w.findIndex(x => (q -= x) <= 0))]; };
    const T = s.tg === 'all' ? L : s.tg === 'self' ? [u] : s.tg === 'allies' ? this.liveF : [this.cover(pick1())]; const mul = s.special === 'debt' ? .8 + (u.vars.debt ?? 0) * .16 : 1;
    if (s.pw) for (let h = 0; h < (s.hits ?? 1); h++) for (const t of T.slice()) { if (t.ko) continue; const v = this.strike(u, t, s.el!, s.pw * mul * .92, !!s.mag, { fx: s.fx ?? (s.el && ['fire', 'ice', 'bolt', 'wind', 'light', 'dark'].includes(s.el) ? s.el : 'impact') }); if (v > 0 && !s.mag && t.hero && !t.ko && !t.st.sleep && !t.st.stun && hasP(t.hero, 'counter') && s.tg === 'one' && this.r() < .3) { this.e({ t: 'msg', n: `${t.n}의 반격!` }); this.strike(t, u, 'sword', .8, false, { fx: 'slash' }); } if (s.special === 'drain') this.healU(u, v * .5); if (s.special === 'ink' && t.ink > 0) { t.ink--; this.e({ t: 'ink', to: t, v: -1 }); } }
    for (const t of T) { if (s.st) this.status(t, s.st, s.stp ?? .3, s.stt ?? 2); if (s.buff) this.buff(t, s.buff, s.turns ?? 2, u); if (s.heal) this.healU(t, t.mhp * s.heal * (t.boss ? .5 : 1)); if (!s.pw && s.fx) this.e({ t: 'msg', to: t, fx: s.fx }); }
    switch (s.special) {
      case 'duel': { const t = L.filter(h => h.hp > 0)[Math.floor(this.r() * L.length)]; u.vars.duel = t.uid; t.st.mark = 3; this.e({ t: 'msg', n: `갑주가 ${t.n}에게 결투를 청했다! 이제 ${t.n}의 공격만 매듭에 닿는다.` }); u.vars.duelT = this.round + 2; break; }
      case 'summon': for (let i = 0; i < 2; i++) { const f = this.mkFoe('sapling', u.lv, this.foes.length, this.heroes.length); f.veil = 0; this.foes.push(f); this.e({ t: 'summon', to: f }); } break;
      case 'debt': u.vars.debt = 0; break; case 'icearmor': u.vars.ice = 1; this.e({ t: 'msg', n: '두꺼운 얼음이 몸을 감쌌다. 물리 공격이 통하지 않는다! (불 공격이나 통찰로 녹일 수 있다)' }); break;
      case 'flip': this.flip = !this.flip; this.e({ t: 'msg', n: this.flip ? '모래시계가 뒤집혔다! 다음 라운드부터 느린 자가 먼저 움직인다.' : '모래시계가 바로 섰다. 순서가 원래대로 돌아온다.' }); break;
      case 'heat': u.vars.heat = Math.min(5, (u.vars.heat ?? 0) + (u.phase === 2 ? 3 : 2)); this.e({ t: 'msg', n: `용광로의 열기: ${u.vars.heat} / 5` }); break; case 'boom': u.vars.heat = 0; break;
      case 'hide': u.known = []; u.knots = Math.min(u.kmax, u.knots + 2); this.e({ t: 'msg', n: '알아낸 약점이 하얗게 지워졌다!' }); break; case 'erase': { const t = L.length > 1 ? L[Math.floor(this.r() * L.length)] : null; if (t) { t.erased = 3; u.vars.er = this.round; this.e({ t: 'erase', to: t, n: `${t.n}의 존재가 지워졌다! 통찰로 이름을 불러내면 돌아온다.` }); } break; }
    }
    if (u.boss && this.order.indexOf(u, this.idx + 1) > 0 && !u.broken && !u.ko) this.plan(u); if (u.id === 'furnace' && s.special !== 'boom' && s.special !== 'heat') u.vars.heat = Math.min(5, (u.vars.heat ?? 0) + 1); if (u.vars.duel && this.round >= (u.vars.duelT ?? 0)) u.vars.duel = undefined;
    this.after(u); this.check(); return this.flush();
  }
  private check() { if (this.over) return true; if (!this.liveF.length) this.over = 'win'; else if (!this.live.length) { this.over = 'lose'; } if (this.over) this.e({ t: 'end', n: this.over }); return !!this.over; }
  rewards() { let exp = 0, gold = 0, jp = 0; for (const f of this.foes) { const e = ENEMIES[f.id], b = e.boss ? 9 : e.exp ?? 1; exp += Math.round((10 + f.lv * 4.2 + f.lv * f.lv * .3) * b); gold += Math.round((8 + f.lv * 4.2) * (e.boss ? 8 : e.exp ?? 1)); jp += e.boss ? 45 : e.exp ? 1 : 7; } gold = Math.round(gold * (this.heroes.some(h => hasP(h.hero!, 'gold')) ? 1.3 : 1)) + this.goldBonus; return { exp, gold, jp }; }
  /** write results back to the persistent heroes */
  commit() { for (const u of this.heroes) { const h = u.hero!; h.hp = Math.max(1, u.ko ? Math.round(u.mhp * .1) : u.hp); h.sp = u.sp; h.ult = Math.round(u.ult); if (this.over === 'win') { if (this.heroes.some(x => hasP(x.hero!, 'afterheal'))) h.hp = Math.min(u.mhp, h.hp + Math.round(u.mhp * .2)); if (hasP(h, 'sr')) h.sp = Math.min(u.msp, h.sp + Math.round(u.msp * .12)); } } }
  skillsOf(u: Unit) { return usable(u.hero!).map(s => SKILLS[s]); } weapons(u: Unit) { return JOBS[u.id].wp; }
}
export const HN: Record<string, string> = { ida: '이다', theo: '테오', hana: '하나', vasco: '바스코', zaira: '자이라', ur: '우르', lio: '리오', noa: '노아' };
