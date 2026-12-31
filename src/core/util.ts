export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (t: number) => t * t * (3 - 2 * t);
/** Small seeded RNG (mulberry32): maps must look the same on every visit. */
export function rng(seed: number) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const hash = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
export const pick = <T>(a: T[], r = Math.random): T => a[Math.floor(r() * a.length)];
export const shuffle = <T>(a: T[], r = Math.random): T[] => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
export const wait = (ms: number) => new Promise<void>(r => setTimeout(r, ms));
const has = (w: string) => { const c = w.charCodeAt(w.length - 1); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[0-9]$/.test(w) ? ('013678'.includes(w.slice(-1)) ? 1 : 0) : 0; };
/** Korean particles: josa('카일','을/를') -> '카일을' */
export function josa(w: string, p: '을/를' | '이/가' | '은/는' | '과/와' | '으로/로') { const [a, b] = p.split('/'), j = has(w); return w + (p === '으로/로' ? (j && j !== 8 ? a : b) : j ? a : b); }
