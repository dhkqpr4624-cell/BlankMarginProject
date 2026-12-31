import DB from '../data/questions.json';
import { G, defaultCfg } from '../core/state';
export interface Question { id: string; subject: string; grade: number; unit: string; objective: string; difficulty: number; type: 'mc' | 'num' | 'tf' | 'order' | 'match' | 'short'; question: string; choices?: string[]; pairs?: string[][]; answer: any; explanation: string; hint: string; tags: string[]; diagram?: string; gameplay?: string }
export const QUESTIONS = (DB as any).questions as Question[]; export const NOTE = (DB as any).note as string;
export const byId = new Map(QUESTIONS.map(q => [q.id, q])); export const UNITS = [...new Set(QUESTIONS.map(q => q.subject + '|' + q.grade + '|' + q.unit))];
let recent: string[] = [];
/** questions allowed by the teacher/learner configuration; adventure mode uses the whole bank */
export function pool(subject?: string, tags?: string[]) {
  const c = G.mode === 'learning' ? G.cfg : defaultCfg(); let P = QUESTIONS.filter(q => (!subject || q.subject === subject) && c.grade.includes(q.grade) && c.subjects.includes(q.subject) && c.diff.includes(q.difficulty) && (!c.units.length || c.units.includes(q.subject + '|' + q.grade + '|' + q.unit)));
  if (tags) { const T = P.filter(q => q.tags.some(t => tags.includes(t))); if (T.length) P = T; else P = QUESTIONS.filter(q => q.tags.some(t => tags.includes(t))); } if (!P.length) P = QUESTIONS.filter(q => !subject || q.subject === subject); return P;
}
/** Leitner-style choice: mistakes come back soon, mastered items rest, unseen items are introduced steadily. */
export function choose(subject?: string, tags?: string[], now = Date.now(), rnd = Math.random): Question {
  const P = pool(subject, tags), W = P.map(q => { const r = G.edu[q.id]; if (recent.includes(q.id)) return P.length > 14 ? 0 : .02; if (!r) return 1; const age = (now - r.last) / 60000; if (r.box === 0) return age > 2 ? 5 : .4; const due = [0, 12, 60, 360, 1440][Math.min(4, r.box)]; return age > due ? .8 : .08; });
  let s = W.reduce((a, b) => a + b, 0); let i = 0; if (s <= 0) i = Math.floor(rnd() * P.length); else { s *= rnd(); while (i < P.length - 1 && (s -= W[i]) > 0) i++; } const q = P[i]; recent.push(q.id); if (recent.length > 12) recent.shift(); return q;
}
export const subjectsAvailable = () => { const c = G.mode === 'learning' ? G.cfg.subjects : defaultCfg().subjects; return c.filter(s => pool(s).some(q => q.subject === s)); };
/** grade: 2 solved at once, 1 solved after the hint, 0 needed the explanation */
export function record(id: string, grade: 0 | 1 | 2, where: string, ms: number) { const r = (G.edu[id] ??= { n: 0, ok: 0, first: 0, last: 0, box: 0 }); r.n++; if (grade) r.ok++; if (grade === 2) { r.first++; r.box = Math.min(5, r.box + 1); } else r.box = 0; r.last = Date.now(); G.log.push({ t: Date.now(), id, ok: grade, where, ms: Math.round(ms) }); if (G.log.length > 3000) G.log.shift(); }
const norm = (s: string) => s.replace(/[\s,]/g, '').toLowerCase();
export function check(q: Question, a: any): boolean {
  switch (q.type) { case 'mc': case 'tf': return a === q.answer; case 'num': { const v = parseFloat(String(a).replace(/,/g, '')); return Number.isFinite(v) && Math.abs(v - q.answer) < 1e-6; } case 'short': return q.answer.some((x: string) => norm(x) === norm(String(a))); case 'order': return Array.isArray(a) && a.length === q.answer.length && a.every((x, i) => x === q.answer[i]); case 'match': return Array.isArray(a) && a.length === q.pairs!.length && a.every(([l, r]: string[]) => q.pairs!.some(p => p[0] === l && p[1] === r)); }
}
export const answerText = (q: Question) => q.type === 'order' ? q.answer.join(' → ') : q.type === 'match' ? q.pairs!.map(p => p.join(' – ')).join(', ') : q.type === 'short' ? q.answer[0] : String(q.answer);
export function report() { const S: Record<string, { n: number; first: number; ok: number }> = {}; for (const l of G.log) { const q = byId.get(l.id); if (!q) continue; const s = (S[q.subject] ??= { n: 0, first: 0, ok: 0 }); s.n++; if (l.ok === 2) s.first++; if (l.ok) s.ok++; } return S; }
export const wrongList = () => Object.entries(G.edu).filter(([id, r]) => r.box === 0 && byId.has(id)).sort((a, b) => b[1].last - a[1].last).map(([id]) => byId.get(id)!);
export function csv() { const e = (s: any) => { let v = String(s); if (/^[=+\-@\t]/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; }; const R = [['시각', '문항 ID', '과목', '학년', '단원', '학습 목표', '난이도', '유형', '결과', '걸린 시간(초)', '장소', '문항']]; for (const l of G.log) { const q = byId.get(l.id); if (q) R.push([new Date(l.t).toLocaleString('ko-KR'), q.id, q.subject, q.grade, q.unit, q.objective, q.difficulty, q.type, ['설명 후 이해', '힌트 후 정답', '정답'][l.ok], (l.ms / 1000).toFixed(1), l.where, q.question] as any); } return '\ufeff' + R.map(r => r.map(e).join(',')).join('\r\n'); }
/** small line diagrams rendered as SVG from the compact "kind:args" field */
export function diagram(d: string) {
  const [k, a = ''] = d.split(':'), n = a.split(',').map(Number), S = (b: string) => `<svg viewBox="0 0 220 120" class="diagram" role="img">${b}</svg>`, t = (x: number, y: number, s: string) => `<text x="${x}" y="${y}">${s}</text>`;
  if (k === 'rect') { const s = Math.min(150 / n[0], 80 / n[1]), w = n[0] * s, h = n[1] * s; return S(`<rect x="${110 - w / 2}" y="${50 - h / 2 + 5}" width="${w}" height="${h}"/>` + t(110, 112, n[0] + ' m') + t(110 + w / 2 + 20, 58, n[1] + ' m')); } if (k === 'tri') return S(`<path d="M50 95H170L95 20Z"/><path d="M95 20V95" stroke-dasharray="4 4"/>` + t(110, 112, n[0] + ' m') + t(80, 65, n[1] + ' m')); if (k === 'circle') return S(`<circle cx="110" cy="58" r="48"/><path d="M110 58H158"/><circle cx="110" cy="58" r="2"/>` + t(134, 52, String(n[0])));
  if (k === 'box') return S(`<path d="M50 45H140V100H50ZM50 45L80 20H170L140 45M170 20V75L140 100"/>` + t(95, 115, n[0] + ' cm') + t(172, 98, n[1] + ' cm') + t(30, 76, n[2] + ' cm')); const bulb = (x: number, y: number) => `<circle cx="${x}" cy="${y}" r="10"/><path d="M${x - 7} ${y - 7}L${x + 7} ${y + 7}M${x + 7} ${y - 7}L${x - 7} ${y + 7}"/>`;
  if (k === 'circuit') return S(a === 'par' ? `<path d="M40 100V20H180V100H120M100 100H40M100 88V112M120 93V107M40 60H180"/><g class="fill">${bulb(110, 20)}${bulb(110, 60)}</g>` : `<path d="M40 100V20H180V100H140M80 100H40M80 88V112M92 93V107M92 100H128M128 88V112M140 93V107"/><g class="fill">${bulb(110, 20)}</g>`); return '';
}
