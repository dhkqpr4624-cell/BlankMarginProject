import { REGIONS, type RegionId } from './regions';
import { tierOf } from '../core/state';
import { pick } from '../core/util';
export type Zone = 'a' | 'b' | 'd' | 'boss';
export function foeLevel(r: RegionId, z: Zone) { const t = tierOf(r); return Math.round(2 + t * 5 + { a: 0, b: 1, d: 3, boss: 4 }[z] + (t > 3 ? (t - 3) * .8 : 0)); }
/** Random but region-true formations. Small parties meet small groups. */
export function foeGroup(r: RegionId, z: Zone, party: number) {
  const f = REGIONS[r].foes, pool = z === 'a' ? f.slice(0, 3) : z === 'b' ? f.slice(1) : f, lv = foeLevel(r, z), max = [1, 2, 3, 3][party - 1], n = Math.max(1, max - (Math.random() < .4 ? 1 : 0)); const out: { id: string; lv: number }[] = []; for (let i = 0; i < n; i++) out.push({ id: pick(pool), lv: lv + (Math.random() < .25 ? 1 : 0) }); return out;
}
