import { url } from '../render/engine';
import { settings } from './state';
import bgmLen from '../../public/assets/audio/bgm.json';
const PAD = .25; // seconds of wrapped lead-in baked into every loop file
class AudioSys {
  ctx?: AudioContext; bus!: { bgm: GainNode; sfx: GainNode; amb: GainNode }; buf = new Map<string, Promise<AudioBuffer | null>>(); cur: Record<'bgm' | 'amb', { id: string; src?: AudioBufferSourceNode; g?: GainNode } | null> = { bgm: null, amb: null }; duck = 1;
  unlock() { if (!this.ctx) { try { this.ctx = new AudioContext(); const c = this.ctx, mk = () => { const g = c.createGain(); g.connect(c.destination); return g; }; this.bus = { bgm: mk(), sfx: mk(), amb: mk() }; this.volumes(); for (const k of ['bgm', 'amb'] as const) { const w = this.cur[k]; this.cur[k] = null; if (w) this.play(k, w.id); } } catch { return; } } if (this.ctx.state === 'suspended') this.ctx.resume(); }
  volumes() { if (!this.ctx) return; const t = this.ctx.currentTime; this.bus.bgm.gain.setTargetAtTime(settings.bgm * .8 * this.duck, t, .15); this.bus.sfx.gain.setTargetAtTime(settings.sfx, t, .05); this.bus.amb.gain.setTargetAtTime(settings.amb * .5, t, .2); }
  load(p: string) { if (!this.buf.has(p)) this.buf.set(p, fetch(url('audio/' + p + '.mp3')).then(r => r.ok ? r.arrayBuffer() : Promise.reject()).then(b => this.ctx!.decodeAudioData(b)).catch(() => null)); return this.buf.get(p)!; }
  async play(k: 'bgm' | 'amb', id: string | null, fade = 1.1) {
    if (this.cur[k]?.id === id) return; const old = this.cur[k]; const me: any = id ? { id } : null; this.cur[k] = me; if (!this.ctx) return; const c = this.ctx; if (old?.g) { old.g.gain.setTargetAtTime(0, c.currentTime, fade / 3); const s = old.src; setTimeout(() => { try { s?.stop(); } catch { /* already stopped */ } }, fade * 1500); }
    if (!me) return; const b = await this.load(k + '/' + id); if (!b || this.cur[k] !== me) return; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; const len = (bgmLen as any)[k === 'amb' ? 'amb_' + id : id!] ?? b.duration - PAD * 2; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + len; g.gain.value = 0; g.gain.setTargetAtTime(1, c.currentTime + .05, fade / 3); s.connect(g).connect(this.bus[k]); s.start(0, PAD); me.src = s; me.g = g;
  }
  bgm(id: string | null) { this.play('bgm', id); } amb(id: string | null) { this.play('amb', id); }
  async sfx(id: string, vol = 1, rate = 1) { if (!this.ctx || settings.sfx <= 0) return; const b = await this.load('sfx/' + id); if (!b) return; const s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = vol; s.connect(g).connect(this.bus.sfx); s.start(); }
}
export const audio = new AudioSys();
