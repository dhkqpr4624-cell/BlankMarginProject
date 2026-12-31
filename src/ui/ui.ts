import { audio } from '../core/audio';
import { settings } from '../core/state';
import { url } from '../render/engine';
import ICONS from '../../public/assets/ui/icons.json';
export const $ = <T extends HTMLElement = HTMLElement>(s: string, r: ParentNode = document) => r.querySelector(s) as T;
export const esc = (s: any) => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);
export function el(html: string): HTMLElement { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild as HTMLElement; }
export const root = () => $('#ui');
export const icon = (n: string, cls = '') => { const i = Math.max(0, (ICONS as string[]).indexOf(n)); return `<i class="ic ${cls}" style="background-position:${-(i % 8) * 20}px ${-Math.floor(i / 8) * 20}px"></i>`; };
export const EXPR = ['neutral', 'happy', 'sad', 'angry', 'surprise', 'hurt'];
export const face = (s: string, ex = 'neutral', cls = '') => `<i class="face ${cls}" style="background-image:url(${url(`portraits/${s}.png`)});background-position-x:calc(var(--fw) * ${-Math.max(0, EXPR.indexOf(ex))})"></i>`;
export const HAS_EXPR = new Set(['ida', 'theo', 'hana', 'vasco', 'zaira', 'ur', 'lio', 'noa', 'ivel', 'aldric', 'mentor', 'granny', 'magnate', 'chief', 'prince', 'foreman', 'sister']);
export const bar = (v: number, m: number, c: string) => `<span class="bar ${c}"><b style="width:${Math.max(0, Math.min(100, v / m * 100))}%"></b></span>`;

// ---------------------------------------------------------------- input: a stack of modal layers, spatial keyboard focus, mouse parity
export const held = new Set<string>();
const CODE: Record<string, string> = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', Enter: 'ok', Space: 'ok', KeyZ: 'ok', Escape: 'cancel', KeyX: 'cancel', ShiftLeft: 'run', ShiftRight: 'run', KeyF: 'field', KeyM: 'map', KeyQ: 'prev', KeyE: 'next', KeyJ: 'quest', Tab: 'tab', KeyC: 'field' };
export interface Layer { el: HTMLElement; cancel?: () => void; key?: (k: string) => boolean | void; nav?: boolean; cur?: HTMLElement | null }
export const layers: Layer[] = []; export let fieldKey: ((k: string) => void) | null = null; export const setFieldKey = (f: typeof fieldKey) => { fieldKey = f; };
export const top = () => layers[layers.length - 1]; export const blocked = () => layers.length > 0;
export function open(l: Layer) { l.nav ??= true; root().append(l.el); layers.push(l); held.clear(); if (l.nav) requestAnimationFrame(() => { if (top() === l && !l.cur) focusFirst(l); }); return l; }
export function close(l: Layer) { const i = layers.indexOf(l); if (i >= 0) layers.splice(i, 1); l.el.classList.add('out'); setTimeout(() => l.el.remove(), 130); held.clear(); }
export const navs = (l: Layer) => [...l.el.querySelectorAll<HTMLElement>('[data-nav]')].filter(e => e.offsetParent !== null && !e.hasAttribute('disabled'));
export function focusTo(l: Layer, e: HTMLElement | null | undefined, sound = false) { if (!e || l.cur === e) return; l.cur?.classList.remove('sel'); l.cur = e; e.classList.add('sel'); e.scrollIntoView({ block: 'nearest', inline: 'nearest' }); if (sound) audio.sfx('move'); e.dispatchEvent(new CustomEvent('sel')); }
export function focusFirst(l: Layer) { const n = navs(l); focusTo(l, n.find(e => e.hasAttribute('autofocus')) ?? n[0]); }
function spatial(l: Layer, d: string) {
  const n = navs(l); if (!n.length) return; if (!l.cur || !n.includes(l.cur)) { focusTo(l, n[0], true); return; } const a = l.cur.getBoundingClientRect(), ax = a.left + a.width / 2, ay = a.top + a.height / 2; let best: HTMLElement | null = null, bs = 1e9; for (const e of n) { if (e === l.cur) continue; const b = e.getBoundingClientRect(), dx = b.left + b.width / 2 - ax, dy = b.top + b.height / 2 - ay; const m = d === 'up' ? -dy : d === 'down' ? dy : d === 'left' ? -dx : dx, o = Math.abs(d === 'up' || d === 'down' ? dx : dy); if (m < 4) continue; const overlap = d === 'up' || d === 'down' ? Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) : Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top)); const s = m + (overlap > 2 ? o * .15 : o * 2.6 + 60); if (s < bs) { bs = s; best = e; } }
  if (!best && (d === 'up' || d === 'down')) { const same = n.filter(e => Math.abs(e.getBoundingClientRect().left - a.left) < a.width * .6); best = d === 'down' ? same[0] : same[same.length - 1]; } if (best) focusTo(l, best, true);
}
export function press(k: string) { const l = top(); if (!l) { fieldKey?.(k); return; } if (l.key?.(k)) return; if (l.nav && ['up', 'down', 'left', 'right'].includes(k)) { spatial(l, k); return; } if (k === 'ok' && l.nav) { const c = l.cur && l.el.contains(l.cur) ? l.cur : navs(l)[0]; c?.click(); } if (k === 'cancel' && l.cancel) { audio.sfx('cancel'); l.cancel(); } }
export function initInput() {
  addEventListener('keydown', e => { audio.unlock(); const t = e.target as HTMLElement; if (t.tagName === 'INPUT' && (t as HTMLInputElement).type !== 'range') { if (e.code === 'Escape') t.blur(); else if (e.code !== 'Enter') return; } const k = CODE[e.code]; if (!k || e.ctrlKey || e.metaKey || e.altKey) return; e.preventDefault(); if (!held.has(k) || ['up', 'down', 'left', 'right'].includes(k) && blocked()) { const first = !e.repeat; held.add(k); if (first || (blocked() && ['up', 'down', 'left', 'right'].includes(k))) press(k); } });
  addEventListener('keyup', e => { const k = CODE[e.code]; if (k) held.delete(k); }); addEventListener('blur', () => held.clear()); addEventListener('pointerdown', () => audio.unlock());
  root().addEventListener('pointerover', e => { const l = top(), n = (e.target as HTMLElement).closest?.('[data-nav]') as HTMLElement; if (l && n && l.el.contains(n) && !n.hasAttribute('disabled')) focusTo(l, n); }); root().addEventListener('contextmenu', e => { e.preventDefault(); if (top()) press('cancel'); });
  root().addEventListener('click', e => { const n = (e.target as HTMLElement).closest?.('[data-nav]'); if (n && !n.hasAttribute('data-quiet')) audio.sfx('ok'); }, true);
}
/** generic choice list */
export function choose(title: string, opts: (string | { t: string; d?: string; ic?: string; off?: boolean })[], o: { cancel?: boolean; cls?: string; body?: string } = {}): Promise<number> {
  return new Promise(res => { const e = el(`<div class="modal"><div class="panel choice ${o.cls ?? ''}">${title ? `<h3>${title}</h3>` : ''}${o.body ?? ''}<div class="list">${opts.map((x, i) => { const p = typeof x === 'string' ? { t: x } as any : x; return `<button data-nav data-i="${i}" ${p.off ? 'disabled' : ''}>${p.ic ? icon(p.ic) : ''}<span>${p.t}${p.d ? `<small>${p.d}</small>` : ''}</span></button>`; }).join('')}</div></div></div>`); const l = open({ el: e, cancel: o.cancel === false ? undefined : () => fin(-1) }); const fin = (i: number) => { close(l); res(i); }; e.addEventListener('click', v => { const b = (v.target as HTMLElement).closest('button'); if (b && !b.disabled) fin(+b.dataset.i!); }); });
}
export const confirm = async (t: string, yes = '예', no = '아니요') => (await choose(t, [yes, no])) === 0;
export function toast(html: string, ms = 2600) { let h = $('#toasts'); if (!h) { h = el('<div id="toasts"></div>'); document.body.append(h); } const t = el(`<div class="toast">${html}</div>`); h.append(t); setTimeout(() => t.classList.add('out'), ms); setTimeout(() => t.remove(), ms + 400); }
export function tapAny(l: Layer, f: () => void) { l.key = k => { if (k === 'ok') { f(); return true; } }; l.el.addEventListener('click', f); }
export const textMs = () => [40, 26, 15, 0][settings.text];
