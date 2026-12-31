/** Serves the production build under a sub-folder, as GitHub Pages does, and starts a new game. */
import { cpSync, rmSync } from 'fs';
const R = '/tmp/bm-sub'; rmSync(R, { recursive: true, force: true }); cpSync(process.env.DIST ?? 'dist', R + '/blank-margin', { recursive: true }); process.env.DIST = R;
const { start, sleep } = await import('./drive.mjs'); const { p, errs, stop } = await start({ port: 4199, path: 'blank-margin/' });
await sleep(3000); await p.click('[data-k="new"]'); await sleep(500); const ok = await p.isVisible('.choice button'); console.log('starts under a sub-folder:', ok, '| errors:', errs.length ? errs : 'none'); await stop(); process.exit(ok && !errs.length ? 0 : 1);
