import './ui/style.css';
import { Engine, loadTex } from './render/engine';
import { Game } from './game';
import { initInput, $, layers, press, toast } from './ui/ui';
import { applySettings } from './ui/menu';
import { loadSettings, settings, G, setG } from './core/state';
import { audio } from './core/audio';
import { HEROES } from './core/state';
import * as st from './core/state';
import * as battleMod from './battle/logic';
import { autoTurn } from './battle/autoplay';
import { NPCS } from './data/npcs';
import { ITEMS, JOBS } from './data/combat';
import { QUESTIONS } from './edu/engine';
import { traceBeam } from './world/scene';
async function boot() {
  const L = $('.loading'), bar = $('.loading .bar b'), say = (t: string) => { $('.loading p').textContent = t; }; loadSettings();
  let eng: Engine; try { eng = new Engine($<HTMLCanvasElement>('#gl')); } catch { say('이 브라우저에서는 3D 화면(WebGL2)을 열 수 없습니다. 최신 Chrome, Edge, Firefox에서 다시 열어 주세요.'); return; }
  const files = ['props/atlas.png', ...HEROES.map(h => `sprites/${h}.png`)]; let n = 0; await Promise.all([...files.map(f => loadTex(f).then(() => { bar.style.width = ++n / files.length * 100 + '%'; })), document.fonts.load('20px Gowun', '가'), document.fonts.load('700 20px Gowun', '가'), document.fonts.load('20px Title', '가'), document.fonts.load('12px Pix', '0')]);
  initInput(); const game = new Game(eng); applySettings(); let last = performance.now(), slow = 0, warned = false; const loop = (t: number) => { const dt = Math.min(.05, (t - last) / 1000); last = t; try { game.tick(dt); eng.update(dt); eng.render(); } catch (e) { console.error(e); } if (dt >= .049 && !document.hidden) slow++; else slow = Math.max(0, slow - .3); if (slow > 200 && !warned && settings.quality !== 'low') { warned = true; toast('화면이 느리다면 설정에서 화질을 ‘가볍게’로 바꾸어 보자', 5000); } requestAnimationFrame(loop); }; requestAnimationFrame(loop);
  await game.title(); L.style.opacity = '0'; setTimeout(() => L.remove(), 600);
  if (new URLSearchParams(location.search).has('dev')) (window as any).__bm = { game, st, ITEMS, JOBS, battleMod, clueNpc: (id: string) => !!NPCS[id]?.clue, autoTurn, QUESTIONS, traceBeam, eng, get G() { return G; }, setG, layers, press, audio, settings };
}
addEventListener('unhandledrejection', e => console.error(e.reason)); void boot();
