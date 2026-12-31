import { open, close, el, face, HAS_EXPR, root, $, esc, textMs, type Layer } from './ui';
import { audio } from '../core/audio';
import { wait } from '../core/util';
/** One persistent dialogue box that types text; scenes keep it open between lines so it does not flicker. */
export class Dialog {
  l?: Layer; skipping = false; private done?: () => void; private full?: () => void; canSkip = false;
  private ensure() { if (this.l) return this.l; const e = el(`<div class="modal" style="background:none;display:block"><div class="say paper"></div><button class="skip" data-quiet>이야기 건너뛰기</button></div>`); this.l = open({ el: e, nav: false, key: k => { if (k === 'ok') this.tap(); if (k === 'cancel' && this.canSkip) this.skip(); return true; } }); $('.say', e).addEventListener('click', () => this.tap()); $('.skip', e).addEventListener('click', () => this.skip()); return this.l; }
  private tap() { if (this.full) this.full(); else this.done?.(); } skip() { if (!this.canSkip) return; this.skipping = true; this.full?.(); this.done?.(); }
  async say(name: string, sprite: string | null, expr: string, text: string) {
    if (this.skipping) return; const l = this.ensure(), b = $('.say', l.el), narr = !name; b.className = 'say ' + (narr ? 'narr' : 'paper'); $('.skip', l.el).style.display = this.canSkip ? '' : 'none';
    b.innerHTML = `${sprite && !narr ? face(sprite, HAS_EXPR.has(sprite) ? expr : 'neutral') : ''}<div class="body">${narr ? '' : `<div class="who">${esc(name)}</div>`}<p></p></div>`; const p = $('p', b), ms = textMs(); let stop = false; const hidden = document.createElement('span'); hidden.style.visibility = 'hidden';
    if (ms) { this.full = () => { stop = true; }; for (let i = 0; i <= text.length && !stop; i++) { p.textContent = text.slice(0, i); hidden.textContent = text.slice(i); p.append(hidden); if (i % 3 === 0 && !narr) audio.sfx('text', .6, .85 + (name.charCodeAt(0) % 9) * .05); await wait(/[,.!?…]/.test(text[i - 1] ?? '') ? ms * 5 : ms); } this.full = undefined; } p.textContent = text; if (this.skipping) return;
    b.append(el('<i class="next"></i>')); await new Promise<void>(r => { this.done = r; }); this.done = undefined; audio.sfx('text', 1, 1.3);
  }
  end() { if (this.l) close(this.l); this.l = undefined; this.skipping = false; this.canSkip = false; }
}
export const dlg = new Dialog();
export async function talk(name: string, sprite: string | null, lines: string[], expr = 'neutral') { for (const t of lines) await dlg.say(name, sprite, expr, t); dlg.end(); }
export async function titleCard(t: string, s: string) { const e = el(`<div class="titlecard"><h2>${esc(t)}</h2><p>${esc(s)}</p></div>`); root().append(e); await wait(2300); e.classList.add('out'); await wait(200); e.remove(); }
export function areaName(t: string) { document.querySelectorAll('.areaname').forEach(x => x.remove()); const e = el(`<div class="areaname">${esc(t)}</div>`); root().append(e); setTimeout(() => e.remove(), 2800); }
