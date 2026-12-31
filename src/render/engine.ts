import * as THREE from 'three';
import { clamp, lerp } from '../core/util';
import propAtlas from '../../public/assets/props/atlas.json';

export type Quality = 'low' | 'mid' | 'high';
const base = import.meta.env?.BASE_URL ?? './';
export const url = (p: string) => base + 'assets/' + p;
const loader = new THREE.TextureLoader();
const cache = new Map<string, Promise<THREE.Texture>>();
const ready = new Map<string, THREE.Texture>();
export function loadTex(path: string, opt: { repeat?: boolean } = {}): Promise<THREE.Texture> {
  const k = path + (opt.repeat ? '#r' : '');
  if (!cache.has(k)) cache.set(k, loader.loadAsync(url(path)).then(t => {
    t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = opt.repeat ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.generateMipmaps = !!opt.repeat;
    if (opt.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; ready.set(k, t); return t;
  }));
  return cache.get(k)!;
}
export const getTex = (p: string) => ready.get(p) ?? ready.get(p + '#r');

/** uniforms shared by every world material */
export const U = { time: { value: 0 }, hero: { value: new THREE.Vector4(0, 0, 0, 0) }, res: { value: new THREE.Vector2(1, 1) }, wind: { value: 1 } };

/** Crisp texel sampling (anti-aliased pixel edges at any zoom) + "peephole" dither when scenery hides the hero. */
const TEXEL = `
vec4 pixTex(sampler2D m, vec2 uv){ vec2 s=vec2(textureSize(m,0)); vec2 p=uv*s; vec2 q=floor(p+.5); vec2 f=max(fwidth(p),vec2(1e-5)); p=q+clamp((p-q)/f,-.5,.5); return textureLod(m,p/s,0.); }`;
const PEEP = `
 if(uHero.w>0.){ vec2 d=(gl_FragCoord.xy-uHero.xy)/uRes.y; float r=length(d*vec2(1.,.85)); if(gl_FragCoord.z<uHero.z && r<.17){ float k=smoothstep(.17,.09,r); ivec2 b=ivec2(mod(gl_FragCoord.xy/2.,4.)); float th=fract(float((b.x*7+b.y*5+b.x*b.y*3)%16)/16.+.03); if(k>th) discard; } }`;
export function pixelMat(tex: THREE.Texture, o: { peep?: boolean; sway?: boolean; alpha?: boolean; basic?: boolean; vc?: boolean; emissive?: number; double?: boolean; flash?: boolean; mip?: boolean; opacity?: number } = {}) {
  const P: any = { map: tex, vertexColors: !!o.vc, side: o.double ? THREE.DoubleSide : THREE.FrontSide };
  if (o.alpha) P.alphaTest = 0.5;
  if (o.opacity != null) { P.transparent = true; P.opacity = o.opacity; }
  const m: any = o.basic ? new THREE.MeshBasicMaterial(P) : new THREE.MeshLambertMaterial(P);
  m.userData.flash = { value: new THREE.Vector4(1, 1, 1, 0) }; m.userData.diss = { value: 0 };
  m.onBeforeCompile = (s: any) => {
    s.uniforms.uTime = U.time; s.uniforms.uHero = U.hero; s.uniforms.uRes = U.res; s.uniforms.uWind = U.wind; s.uniforms.uFlash = m.userData.flash; s.uniforms.uDiss = m.userData.diss;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uHero; uniform vec2 uRes; uniform vec4 uFlash; uniform float uDiss;' + TEXEL)
      .replace('#include <map_fragment>', (o.peep ? PEEP : '') + (o.mip ? '\n diffuseColor*=texture2D(map,vMapUv);' : '\n vec4 tx=pixTex(map,vMapUv); diffuseColor*=tx;') +
        (o.flash ? '\n if(uDiss>0.){ vec2 g=floor(vMapUv*vec2(textureSize(map,0))/2.); float n=fract(sin(dot(g,vec2(12.98,78.23)))*43758.5); if(n<uDiss) discard; if(n<uDiss+.12) diffuseColor.rgb=vec3(.95,.92,1.); }' : ''))
      .replace('#include <opaque_fragment>', (o.emissive ? `outgoingLight=mix(outgoingLight,diffuseColor.rgb,${o.emissive.toFixed(2)});` : '') + (o.flash ? 'outgoingLight=mix(outgoingLight,uFlash.rgb,uFlash.a);' : '') + '\n#include <opaque_fragment>');
    if (o.sway) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float sway; uniform float uTime; uniform float uWind;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n float sp=position.x*.7+position.z*.9; transformed.x+=sway*uWind*(sin(uTime*1.5+sp)*.05+sin(uTime*3.7+sp*2.)*.018);');
  };
  m.customProgramCacheKey = () => JSON.stringify(o) + (P.vertexColors ? 'v' : '');
  return m as THREE.Material & { map: THREE.Texture; userData: any; color: THREE.Color };
}

const FS = `varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }`;
const quadGeo = new THREE.PlaneGeometry(2, 2);
class Pass {
  scene = new THREE.Scene(); cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); mat: THREE.ShaderMaterial;
  constructor(frag: string, uniforms: any) { this.mat = new THREE.ShaderMaterial({ vertexShader: FS, fragmentShader: 'varying vec2 v;\n' + frag, uniforms, depthTest: false, depthWrite: false }); this.scene.add(new THREE.Mesh(quadGeo, this.mat)); }
  render(r: THREE.WebGLRenderer, t: THREE.WebGLRenderTarget | null) { r.setRenderTarget(t); r.render(this.scene, this.cam); }
}

export interface Look { sky: string; ground: string; sun: string; sunI: number; hemiI: number; fog: string; near: number; far: number; sunDir?: [number, number, number]; tint?: string; bloom?: number; night?: number; sat?: number; }

export class Engine {
  r: THREE.WebGLRenderer; scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(27, 16 / 9, 1, 160);
  sun = new THREE.DirectionalLight('#fff', 2); hemi = new THREE.HemisphereLight('#fff', '#888', 1);
  focus = new THREE.Vector3(); camPos = new THREE.Vector3(); look = new THREE.Vector3();
  rig = { yaw: 0, pitch: 0.7, dist: 22, fov: 27, off: new THREE.Vector3(0, 0.8, 0) }; rigT = { yaw: 0, pitch: 0.7, dist: 22, fov: 27 }; rigK = 3;
  shake = 0; dof = 1; quality: Quality = 'mid'; fade = 0; fadeCol = new THREE.Color('#0b0d1c');
  private main!: THREE.WebGLRenderTarget; private a!: THREE.WebGLRenderTarget; private b!: THREE.WebGLRenderTarget; private c!: THREE.WebGLRenderTarget; private d!: THREE.WebGLRenderTarget;
  private down: Pass; private blur: Pass; private bright: Pass; private comp: Pass; bloom = 0.55; tint = new THREE.Color('#fff'); sat = 1.05; w = 1; h = 1;
  constructor(public canvas: HTMLCanvasElement) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
    this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.toneMapping = THREE.NoToneMapping; this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap;
    this.scene.add(this.sun, this.sun.target, this.hemi); this.sun.castShadow = true; this.sun.shadow.bias = -0.0012; this.sun.shadow.normalBias = 0.03; this.scene.fog = new THREE.Fog('#9ab', 30, 70);
    const T = (v: any = null) => ({ value: v });
    this.down = new Pass('uniform sampler2D t; void main(){ gl_FragColor=texture2D(t,v); }', { t: T() });
    this.bright = new Pass('uniform sampler2D t; void main(){ vec3 c=texture2D(t,v).rgb; float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(.72,1.25,l),1.); }', { t: T() });
    this.blur = new Pass('uniform sampler2D t; uniform vec2 d; void main(){ vec4 s=texture2D(t,v)*.227; s+=(texture2D(t,v+d*1.385)+texture2D(t,v-d*1.385))*.316; s+=(texture2D(t,v+d*3.231)+texture2D(t,v-d*3.231))*.0703; gl_FragColor=s; }', { t: T(), d: T(new THREE.Vector2()) });
    this.comp = new Pass(`uniform sampler2D t,bl,gl,dp; uniform float nearZ,farZ,foc,dofK,bloom,fade,sat,asp; uniform vec3 tint,fadeC;
      float lin(float z){ float n=z*2.-1.; return 2.*nearZ*farZ/(farZ+nearZ-n*(farZ-nearZ)); }
      void main(){ vec3 c=texture2D(t,v).rgb; float z=lin(texture2D(dp,v).r); float coc=clamp((abs(z-foc)-foc*.10)/(foc*.42),0.,1.)*dofK; coc=max(coc,smoothstep(.36,.62,abs(v.y-.47))*.62*dofK);
       vec3 b=texture2D(bl,v).rgb; c=mix(c,b,clamp(coc,0.,.92)); c+=texture2D(gl,v).rgb*bloom;
       c=max(c,vec3(0.)); c=(c*(1.+c*.12))/(1.+c*.30); c*=1.13; float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,sat); c*=tint; c+=vec3(.012,.008,.03)*(1.-l);
       vec2 q=(v-.5)*vec2(1.,.9); c*=1.-dot(q,q)*.62; c=mix(c,fadeC*fadeC,fade);
       c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c)); gl_FragColor=vec4(c,1.); }`,
      { t: T(), bl: T(), gl: T(), dp: T(), nearZ: T(1), farZ: T(160), foc: T(20), dofK: T(1), bloom: T(.5), fade: T(0), sat: T(1), tint: T(this.tint), fadeC: T(this.fadeCol), asp: T(1) });
    this.setQuality('mid'); addEventListener('resize', () => this.resize());
  }
  setQuality(q: Quality) { this.quality = q; const s = q === 'high' ? 2048 : q === 'mid' ? 1536 : 768; this.sun.shadow.mapSize.set(s, s); this.sun.shadow.map?.dispose(); (this.sun.shadow as any).map = null; this.sun.castShadow = true; this.resize(); }
  resize() {
    const cap = this.quality === 'high' ? 1440 : this.quality === 'mid' ? 900 : 600, W = innerWidth, H = innerHeight, k = Math.min(devicePixelRatio || 1, cap / H);
    this.r.setPixelRatio(1); this.w = Math.max(2, Math.round(W * k)); this.h = Math.max(2, Math.round(H * k)); this.r.setSize(this.w, this.h, false);
    this.canvas.style.width = W + 'px'; this.canvas.style.height = H + 'px';
    [this.main, this.a, this.b, this.c, this.d].forEach(t => t?.dispose());
    const o = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.main = new THREE.WebGLRenderTarget(this.w, this.h, { ...o, samples: this.quality === 'high' ? 4 : 0, depthTexture: new THREE.DepthTexture(this.w, this.h) });
    const hw = this.w >> 1, hh = this.h >> 1; this.a = new THREE.WebGLRenderTarget(hw, hh, o); this.b = new THREE.WebGLRenderTarget(hw, hh, o); this.c = new THREE.WebGLRenderTarget(hw >> 1, hh >> 1, o); this.d = new THREE.WebGLRenderTarget(hw >> 1, hh >> 1, o);
    U.res.value.set(this.w, this.h); this.cam.aspect = W / H; this.cam.updateProjectionMatrix();
  }
  setLook(l: Look) {
    this.sun.color.set(l.sun); this.sun.intensity = l.sunI; this.hemi.color.set(l.sky); this.hemi.groundColor.set(l.ground); this.hemi.intensity = l.hemiI; const f = this.scene.fog as THREE.Fog; f.color.set(l.fog); f.near = l.near; f.far = l.far; this.scene.background = f.color;
    this.tint.set(l.tint ?? '#ffffff').convertLinearToSRGB(); this.bloom = l.bloom ?? .55; this.sat = l.sat ?? 1.06; const d = l.sunDir ?? [-.55, 1, .62]; this.sunDir.set(...d).normalize();
  }
  sunDir = new THREE.Vector3(-.4, 1, .6).normalize();
  snapCam() { Object.assign(this.rig, this.rigT); this.look.copy(this.focus); this.update(0); }
  setRig(p: Partial<{ yaw: number; pitch: number; dist: number; fov: number }>, k = 3) { Object.assign(this.rigT, p); this.rigK = k; }
  update(dt: number) {
    U.time.value += dt; const R = this.rig, k = 1 - Math.exp(-dt * this.rigK); for (const q of ['yaw', 'pitch', 'dist', 'fov'] as const) R[q] = lerp(R[q], this.rigT[q], k);
    this.look.lerp(this.focus, 1 - Math.exp(-dt * 6)); const t = this.look.clone().add(R.off), c = Math.cos(R.pitch);
    this.camPos.set(t.x + Math.sin(R.yaw) * c * R.dist, t.y + Math.sin(R.pitch) * R.dist, t.z + Math.cos(R.yaw) * c * R.dist); this.cam.position.copy(this.camPos);
    if (this.shake > .001) { this.cam.position.x += (Math.random() - .5) * this.shake; this.cam.position.y += (Math.random() - .5) * this.shake; this.shake *= Math.exp(-dt * 7); }
    this.cam.lookAt(t); if (this.cam.fov !== R.fov) { this.cam.fov = R.fov; this.cam.updateProjectionMatrix(); }
    const S = this.quality === 'low' ? 13 : 17; const sc = this.sun.shadow.camera; if (sc.right !== S) { sc.left = -S; sc.right = S; sc.top = S; sc.bottom = -S; sc.near = 1; sc.far = 70; sc.updateProjectionMatrix(); }
    const g = 2 * S / this.sun.shadow.mapSize.x * 4; const fx = Math.round(this.look.x / g) * g, fz = Math.round(this.look.z / g) * g; this.sun.target.position.set(fx, this.look.y, fz); this.sun.position.set(fx, this.look.y, fz).addScaledVector(this.sunDir, 35);
  }
  heroPeep(p: THREE.Vector3 | null) { if (!p) { U.hero.value.w = 0; return; } const v = p.clone().add(new THREE.Vector3(0, .75, .45)).project(this.cam); U.hero.value.set((v.x * .5 + .5) * this.w, (v.y * .5 + .5) * this.h, v.z * .5 + .5, 1); }
  project(p: THREE.Vector3) { const v = p.clone().project(this.cam); return { x: (v.x * .5 + .5) * innerWidth, y: (.5 - v.y * .5) * innerHeight, z: v.z }; }
  render() {
    const r = this.r; r.setRenderTarget(this.main); r.render(this.scene, this.cam);
    this.down.mat.uniforms.t.value = this.main.texture; this.down.render(r, this.a);
    const bl = (s: THREE.WebGLRenderTarget, t: THREE.WebGLRenderTarget, x: number, y: number) => { this.blur.mat.uniforms.t.value = s.texture; this.blur.mat.uniforms.d.value.set(x, y); this.blur.render(r, t); };
    const px = 1 / this.a.width, py = 1 / this.a.height; bl(this.a, this.b, px, 0); bl(this.b, this.a, 0, py); if (this.quality !== 'low') { bl(this.a, this.b, px * 1.7, 0); bl(this.b, this.a, 0, py * 1.7); }
    this.bright.mat.uniforms.t.value = this.a.texture; this.bright.render(r, this.c); bl(this.c, this.d, px * 2, 0); bl(this.d, this.c, 0, py * 2); if (this.quality !== 'low') { bl(this.c, this.d, px * 5, 0); bl(this.d, this.c, 0, py * 5); }
    const u = this.comp.mat.uniforms; u.t.value = this.main.texture; u.bl.value = this.a.texture; u.gl.value = this.c.texture; u.dp.value = this.main.depthTexture; u.foc.value = this.rig.dist; u.dofK.value = this.dof; u.bloom.value = this.bloom; u.fade.value = clamp(this.fade, 0, 1); u.sat.value = this.sat;
    this.comp.render(r, null);
  }
}

// ------------------------------------------------------------------ sprites
export const PX = 1 / 32, YS = 1.12; // 32 texels per world unit; YS offsets camera foreshortening
export class Sprite extends THREE.Mesh {
  cols = 1; rows = 1; frame = 0; flip = false; declare material: any; shadowBlob?: THREE.Mesh;
  constructor(public tex: THREE.Texture, public fw: number, public fh: number, o: any = {}) {
    const g = new THREE.PlaneGeometry(fw * PX, fh * PX * YS); g.translate(0, fh * PX * YS / 2 - (o.foot ?? 2) * PX, 0); const n = g.attributes.normal as THREE.BufferAttribute; for (let i = 0; i < 4; i++) n.setXYZ(i, 0, .62, .78);
    super(g, pixelMat(tex, { alpha: true, double: true, flash: true, ...o })); const im: any = tex.image; this.cols = Math.max(1, Math.round(im.width / fw)); this.rows = Math.max(1, Math.round(im.height / fh)); this.castShadow = o.shadow !== false; this.setFrame(0);
  }
  setFrame(i: number, flip = this.flip) {
    this.frame = i; this.flip = flip; const c = i % this.cols, r = Math.floor(i / this.cols), uv = this.geometry.attributes.uv as THREE.BufferAttribute; let u0 = c / this.cols, u1 = (c + 1) / this.cols; const e = .02 / this.cols; u0 += e * .02; u1 -= e * .02; if (flip) [u0, u1] = [u1, u0];
    const v1 = 1 - r / this.rows, v0 = 1 - (r + 1) / this.rows; uv.setXY(0, u0, v1); uv.setXY(1, u1, v1); uv.setXY(2, u0, v0); uv.setXY(3, u1, v0); uv.needsUpdate = true;
  }
  flash(col: string, a: number) { const c = new THREE.Color(col); this.material.userData.flash.value.set(c.r, c.g, c.b, a); }
  dissolve(v: number) { this.material.userData.diss.value = v; }
  kill() { this.removeFromParent(); this.geometry.dispose(); this.material.dispose(); }
}
export const PROPS = (propAtlas as any).f as Record<string, [number, number, number, number]>;
export function propSprite(name: string, o: any = {}) {
  const f = PROPS[name]; if (!f) throw new Error('prop? ' + name); const t = getTex('props/atlas.png')!; const s = new Sprite(t, f[2], f[3], { foot: 1, ...o }); setPropUV(s, name); return s;
}
export function setPropUV(s: Sprite, name: string) { const f = PROPS[name], W = (propAtlas as any).w, H = (propAtlas as any).h, uv = s.geometry.attributes.uv as THREE.BufferAttribute; const u0 = f[0] / W, u1 = (f[0] + f[2]) / W, v1 = 1 - f[1] / H, v0 = 1 - (f[1] + f[3]) / H; uv.setXY(0, u0, v1); uv.setXY(1, u1, v1); uv.setXY(2, u0, v0); uv.setXY(3, u1, v0); uv.needsUpdate = true; }

const AC = 12;
export type Dir = 'down' | 'up' | 'left' | 'right';
/** Field character: 12-column sheet. rows down/up/side/battle. */
export class Actor extends THREE.Group {
  sp: Sprite; dir: Dir = 'down'; moving = false; running = false; t = Math.random() * 3; dust = 0; pose = -1; blob: THREE.Mesh;
  constructor(public sheet: string) { super(); this.sp = new Sprite(getTex(`sprites/${sheet}.png`)!, 64, 56, { foot: 2 }); this.add(this.sp); this.blob = blobShadow(.34); this.add(this.blob); }
  tick(dt: number) {
    this.t += dt; if (this.pose >= 0) { this.sp.setFrame(this.pose, this.flipFor()); return; }
    const row = this.dir === 'down' ? 0 : this.dir === 'up' ? 1 : 2; let c = Math.floor(this.t * 1.6) % 2; if (this.moving) c = this.running ? 6 + Math.floor(this.t * 11) % 4 : 2 + Math.floor(this.t * 7.5) % 4; this.sp.setFrame(row * AC + c, this.flipFor());
  }
  flipFor() { return this.dir === 'left'; }
  face(x: number, z: number) { const dx = x - this.position.x, dz = z - this.position.z; this.dir = Math.abs(dx) > Math.abs(dz) * .9 ? (dx > 0 ? 'right' : 'left') : dz > 0 ? 'down' : 'up'; }
  kill() { this.sp.kill(); this.removeFromParent(); }
}
let blobMat: THREE.MeshBasicMaterial;
export function blobShadow(r: number) { if (!blobMat) { const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d')!; const g = x.createRadialGradient(16, 16, 2, 16, 16, 15); g.addColorStop(0, 'rgba(10,6,30,.55)'); g.addColorStop(1, 'rgba(10,6,30,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); blobMat = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }); } const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2.6, r * 1.7).rotateX(-Math.PI / 2), blobMat); m.position.y = .025; m.renderOrder = 1; return m; }

// ------------------------------------------------------------------ particles
export type Weather = 'none' | 'leaf' | 'petal' | 'snow' | 'blizzard' | 'rain' | 'sand' | 'ember' | 'mote' | 'firefly' | 'page' | 'spore';
const WX: Record<string, { n: number; col: string[]; size: number; v: [number, number, number]; sw: number; add?: boolean; h?: number; long?: number }> = {
  leaf: { n: 46, col: ['#9ac04a', '#d8a83a', '#6a9a3a'], size: 5, v: [.9, -.55, .2], sw: 1.2 }, petal: { n: 80, col: ['#ffc8d8', '#fff0f4', '#f29ab8'], size: 4.5, v: [.8, -.6, .3], sw: 1.3 }, snow: { n: 260, col: ['#fff', '#dcecff'], size: 4, v: [.35, -1.1, .1], sw: .7 }, blizzard: { n: 520, col: ['#fff', '#dcecff'], size: 4, v: [5, -1.9, .6], sw: .6 },
  rain: { n: 420, col: ['#a8c4e8'], size: 9, v: [-.8, -14, 0], sw: 0, long: 1 }, sand: { n: 300, col: ['#f0d8a0', '#d8b070'], size: 3, v: [5.5, -.25, .6], sw: .8 }, ember: { n: 90, col: ['#ff9a3a', '#ffd86a', '#ff5a2a'], size: 3.4, v: [.3, .9, .1], sw: 1, add: true }, mote: { n: 90, col: ['#fff2c0', '#ffe8a0'], size: 2.6, v: [.12, .08, .05], sw: .8, add: true },
  firefly: { n: 60, col: ['#d8ff7a', '#a8ffb0'], size: 4, v: [.1, .06, .1], sw: 2.2, add: true, h: 3 }, page: { n: 70, col: ['#ffffff', '#e8e0f8', '#b8a8f0'], size: 6, v: [.35, .55, .1], sw: 1.3 }, spore: { n: 120, col: ['#8affd8', '#c8ffe8', '#e8ffb0'], size: 3, v: [.12, .22, .05], sw: 1.4, add: true },
};
export function weather(kind: Weather, q: Quality): THREE.Points | null {
  const w = WX[kind]; if (!w) return null; const n = Math.floor(w.n * (q === 'low' ? .45 : q === 'mid' ? .8 : 1.2)), P = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n);
  for (let i = 0; i < n; i++) { P[i * 3] = Math.random() * 34; P[i * 3 + 1] = Math.random() * (w.h ?? 12); P[i * 3 + 2] = Math.random() * 30; const c = new THREE.Color(w.col[i % w.col.length]); C.set([c.r, c.g, c.b], i * 3); S[i] = Math.random(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('seed', new THREE.BufferAttribute(S, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: w.add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { uTime: U.time, uRes: U.res, c: { value: new THREE.Vector3() }, v: { value: new THREE.Vector3(...w.v) }, box: { value: new THREE.Vector3(34, w.h ?? 12, 30) }, sw: { value: w.sw }, sz: { value: w.size } },
    vertexShader: `attribute float seed; attribute vec3 color; uniform float uTime,sw,sz; uniform vec2 uRes; uniform vec3 c,v,box; varying vec3 vc; varying float a; void main(){ vec3 p=position+v*uTime*(.7+seed*.6); p.x+=sin(uTime*(.8+seed)+seed*40.)*sw*.5; p.y+=cos(uTime*(.6+seed)+seed*20.)*sw*.18; p.z+=cos(uTime*.7+seed*30.)*sw*.3; vec3 o=c-vec3(box.x*.5,.2,box.z*.55); p=mod(p-o,box)+o; vc=color; a=.55+.45*sin(uTime*(1.+seed*2.)+seed*50.); float e=min((p.y-o.y)/1.,1.); a*=clamp(e,0.,1.); vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=max(1.,sz*(uRes.y/900.)*(.6+seed*.8)*22./-m.z); }`,
    fragmentShader: `varying vec3 vc; varying float a; void main(){ vec2 q=gl_PointCoord-.5; ${w.long ? 'if(abs(q.x)>.05) discard;' : kind === 'leaf' || kind === 'petal' || kind === 'page' ? 'if(abs(q.x)+abs(q.y)*1.6>.5) discard;' : 'if(length(q)>.5) discard;'} gl_FragColor=vec4(vc${w.add ? '*1.6' : ''},a${w.long ? '*.45' : ''}); }` });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.renderOrder = 5; return p;
}
// ------------------------------------------------------------------ one-shot VFX flipbooks
export const FX = ['slash', 'pierce', 'impact', 'fire', 'ice', 'bolt', 'wind', 'light', 'dark', 'heal', 'buff', 'debuff', 'unravel', 'insight', 'ink', 'erase', 'note'];
export const loadFx = () => Promise.all(FX.map(f => loadTex(`fx/${f}.png`)));
export class Flip extends Sprite { life = 0; constructor(name: string, public dur = .5, scale = 1, flip = false) { super(getTex(`fx/${name}.png`)!, 96, 96, { basic: true, foot: 6, shadow: false }); this.scale.setScalar(scale); this.material.depthTest = false; this.material.color.setScalar(1.5); this.renderOrder = 10; this.flip = flip; } step(dt: number) { this.life += dt; this.setFrame(Math.min(7, Math.floor(this.life / this.dur * 8)), this.flip); if (this.life >= this.dur) { this.kill(); return false; } return true; } }
