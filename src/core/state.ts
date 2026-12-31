import { JOBS, ITEMS, PASSIVES, SKILLS } from '../data/combat';
import { clamp } from './util';
export type HeroId = 'ida' | 'theo' | 'hana' | 'vasco' | 'zaira' | 'ur' | 'lio' | 'noa';
export const HEROES: HeroId[] = ['ida', 'theo', 'hana', 'vasco', 'zaira', 'ur', 'lio', 'noa'];
export interface Hero { id: HeroId; lv: number; exp: number; hp: number; sp: number; jp: number; learned: string[]; sub?: string; passives: string[]; eq: { w1?: string; w2?: string; armor?: string; a1?: string; a2?: string }; hpUp: number; ult: number; }
export interface EduRec { n: number; ok: number; first: number; last: number; box: number; }
export interface EduCfg { grade: number[]; subjects: string[]; units: string[]; diff: number[]; intensity: number; }
export interface GameState {
  v: 1; mode: 'adventure' | 'learning'; start: HeroId; heroes: Partial<Record<HeroId, Hero>>; party: HeroId[]; gold: number; inv: Record<string, number>; flags: Record<string, number>; map: string; x: number; y: number; dir: string; time: number; clock: number;
  quests: Record<string, number>; seen: Record<string, string[]>; kills: Record<string, number>; edu: Record<string, EduRec>; log: { t: number; id: string; ok: 0 | 1 | 2; where: string; ms: number }[]; cfg: EduCfg; tier: Record<string, number>; jobs: string[]; name: string; visited: string[]; steps: number;
}
export const SUBJ: Record<string, string> = { math: '수학', korean: '국어', science: '과학', social: '사회', english: '영어', practical: '실과', logic: '논리' };
export const defaultCfg = (): EduCfg => ({ grade: [5, 6], subjects: Object.keys(SUBJ), units: [], diff: [1, 2, 3], intensity: 2 });
export let G: GameState;
export const setG = (g: GameState) => { G = g; };
export function newGame(start: HeroId, mode: GameState['mode'], cfg = defaultCfg()): GameState {
  return { v: 1, mode, start, heroes: {}, party: [], gold: 150, inv: { potion: 4, antidote: 1, revive: 1 }, flags: {}, map: '', x: 0, y: 0, dir: 'down', time: 0, clock: 9, quests: {}, seen: {}, kills: {}, edu: {}, log: [], cfg, tier: {}, jobs: [], name: '', visited: [], steps: 0 };
}
export const need = (lv: number) => Math.floor(22 + 14 * lv + 2.6 * lv * lv);
const BASEW: Record<string, string> = { sword: 'oldsword', spear: 'oldspear', bow: 'oldbow', dagger: 'olddagger', axe: 'oldaxe', staff: 'oldstaff' };
export function addHero(id: HeroId, lv?: number) {
  if (G.heroes[id]) return G.heroes[id]!; const ls = Object.values(G.heroes).map(h => h!.lv), L = lv ?? (ls.length ? Math.max(2, Math.round(Math.max(...ls))) : 2), j = JOBS[id]; const n = L < 6 ? 2 : L < 12 ? 3 : L < 20 ? 4 : L < 30 ? 5 : 6; const t = L < 10 ? 0 : L < 20 ? 1 : L < 30 ? 3 : 4;
  const best = (wt: string) => Object.values(ITEMS).filter(i => i.cat === 'weapon' && i.wt === wt && (i.tier ?? 0) <= t).sort((a, b) => (b.tier ?? 0) - (a.tier ?? 0))[0]?.id ?? BASEW[wt];
  const h: Hero = { id, lv: L, exp: 0, hp: 1, sp: 1, jp: 20 + L * 6, learned: j.skills.slice(0, n).map(s => s.id), passives: [], eq: { w1: best(j.wp[0]), w2: best(j.wp[1]), armor: t >= 3 ? (j.k.def > 1 ? 'furcoat' : 'suncloth') : t ? (j.k.def > 1 ? 'bronzemail' : 'leafrobe') : 'cloth' }, hpUp: 0, ult: 0 };
  G.heroes[id] = h; autoPassive(h); const s = stats(h); h.hp = s.hp; h.sp = s.sp; if (G.party.length < 4) G.party.push(id); return h;
}
export const learnedIn = (h: Hero, job: string) => h.learned.filter(s => s.slice(0, -1) === job).length;
export const unlockedPassives = (h: Hero) => Object.values(PASSIVES).filter(p => learnedIn(h, p.job) >= p.need).map(p => p.id);
export function autoPassive(h: Hero) { const u = unlockedPassives(h); h.passives = h.passives.filter(p => u.includes(p)); for (const p of u) if (h.passives.length < 4 && !h.passives.includes(p)) h.passives.push(p); }
export const hasP = (h: Hero, key: string) => h.passives.some(p => PASSIVES[p].key === key);
export interface Stats { hp: number; sp: number; atk: number; mag: number; def: number; res: number; spd: number; crit: number }
export function stats(h: Hero, eq = h.eq): Stats {
  const k = { ...JOBS[h.id].k }; if (h.sub) for (const q in k) (k as any)[q] *= 1 + ((JOBS[h.sub].k as any)[q] - 1) * .35; const L = h.lv;
  const s: any = { hp: (165 + 40 * L) * k.hp + h.hpUp, sp: (32 + 2.7 * L) * k.sp, atk: (16 + 4.4 * L) * k.atk, mag: (16 + 4.4 * L) * k.mag, def: (12 + 3.3 * L) * k.def, res: (12 + 3.3 * L) * k.res, spd: (20 + 1.6 * L) * k.spd, crit: 5 };
  const w1 = eq.w1 && ITEMS[eq.w1], w2 = eq.w2 && ITEMS[eq.w2]; const W: any = {}; for (const w of [w1, w2]) if (w) for (const q in w.st!) W[q] = Math.max(W[q] ?? 0, (w.st as any)[q]); for (const q in W) s[q] += W[q]; for (const i of [eq.armor, eq.a1, eq.a2]) if (i) { const st = ITEMS[i].st as any; for (const q in st) s[q] = (s[q] ?? 0) + st[q]; }
  if (hasP(h, 'hp')) s.hp *= 1.15; if (hasP(h, 'sp')) s.sp *= 1.2; if (hasP(h, 'spd')) s.spd *= 1.15; if (hasP(h, 'crit')) s.crit += 12; if (hasP(h, 'atk')) s.atk *= 1.1; if (hasP(h, 'mag')) s.mag *= 1.1; if (hasP(h, 'def')) s.def *= 1.15; if (hasP(h, 'res')) s.res *= 1.15;
  for (const q in s) s[q] = Math.round(s[q]); return s;
}
export const give = (id: string, n = 1) => { if (id === 'gold') G.gold += n; else { G.inv[id] = (G.inv[id] ?? 0) + n; if (G.inv[id] <= 0) delete G.inv[id]; } };
export const inParty = (id: string) => G.party.includes(id as HeroId);
export const has = (id: string) => !!G.heroes[id as HeroId];
export const flag = (k: string) => G.flags[k] ?? 0;
export const setFlag = (k: string, v = 1) => { G.flags[k] = v; };
export function healAll() { for (const h of Object.values(G.heroes)) { const s = stats(h!); h!.hp = s.hp; h!.sp = s.sp; } }
export function gainExp(ids: HeroId[], exp: number, jp: number) {
  const ups: { id: HeroId; from: number; to: number }[] = []; for (const h of Object.values(G.heroes) as Hero[]) { const act = ids.includes(h.id), e = act ? exp : Math.round(exp * .8); const L = h.lv; h.exp += e; h.jp += act ? jp : Math.round(jp * .7); while (h.lv < 60 && h.exp >= need(h.lv)) { h.exp -= need(h.lv); h.lv++; const s = stats(h); h.hp = Math.min(s.hp, h.hp + Math.round(s.hp * .25)); h.sp = Math.min(s.sp, h.sp + Math.round(s.sp * .25)); } if (h.lv > L) ups.push({ id: h.id, from: L, to: h.lv }); } return ups;
}
export const cleared = () => ['grass', 'forest', 'coast', 'snow', 'desert', 'academy', 'mine'].filter(r => flag('clear_' + r)).length;
export function tierOf(region: string) { if (region === 'margin') return 7; if (G.tier[region] == null) G.tier[region] = clamp(cleared(), 0, 6); return G.tier[region]; }
export const jobSkills = (job: string) => JOBS[job].skills.map(s => s.id);
export const usable = (h: Hero) => h.learned.filter(s => { const j = s.slice(0, -1); return (j === h.id || j === h.sub) && !SKILLS[s].ult; });

// ------------------------------------------------------------------ persistence
const KEY = 'blankmargin.save.', SET = 'blankmargin.settings';
export interface Settings { bgm: number; sfx: number; amb: number; text: number; anim: number; quality: 'low' | 'mid' | 'high'; bigText: boolean; shake: boolean; dof: boolean }
export const settings: Settings = { bgm: .6, sfx: .7, amb: .5, text: 2, anim: 1, quality: 'mid', bigText: false, shake: true, dof: true };
const ls = { get(k: string) { try { return localStorage.getItem(k); } catch { return null; } }, set(k: string, v: string) { try { localStorage.setItem(k, v); return true; } catch { return false; } }, del(k: string) { try { localStorage.removeItem(k); } catch { /* private mode */ } } };
export const loadSettings = () => { try { Object.assign(settings, JSON.parse(ls.get(SET) ?? '{}')); } catch { /* corrupted settings fall back to defaults */ } };
export const saveSettings = () => ls.set(SET, JSON.stringify(settings));
export const SLOTS = ['auto', '1', '2', '3', '4', '5'];
export function save(slot: string) { return ls.set(KEY + slot, JSON.stringify({ ...G, savedAt: Date.now() })); }
export function peek(slot: string): (GameState & { savedAt: number }) | null { try { const s = JSON.parse(ls.get(KEY + slot) ?? 'null'); return valid(s) ? s : null; } catch { return null; } }
export const erase = (slot: string) => ls.del(KEY + slot);
export function valid(s: any): boolean { return !!s && s.v === 1 && Array.isArray(s.party) && s.party.length > 0 && s.party.every((p: string) => s.heroes?.[p]) && typeof s.map === 'string' && typeof s.gold === 'number' && typeof s.flags === 'object'; }
export function load(slot: string) { const s = peek(slot); if (!s) return false; G = { ...newGame(s.start, s.mode), ...s }; return true; }
export function importSave(text: string) { const o = JSON.parse(text); const s = o.save ?? o; if (!valid(s)) throw new Error('형식이 맞지 않는 파일입니다.'); for (const id of Object.keys(s.heroes)) if (!JOBS[id]) throw new Error('알 수 없는 인물이 들어 있습니다.'); for (const id of Object.keys(s.inv ?? {})) if (!ITEMS[id]) delete s.inv[id]; G = { ...newGame(s.start, s.mode), ...s }; }
