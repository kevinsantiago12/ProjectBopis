// Offline check of the shell plans (2026-11-29): two boxes in different materials whose faces lie in one plane, face the
// same way and overlap, z-fight where that face shows. A face counts only where it's open to the air: sampled every 20 cm,
// 1 cm out from the face, a point inside any other box is hidden. Lists the shown area by level.
//   node Tools/LevelGen/analysis/check_shell_faces.mjs [key ...]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../Saved/Shells");
const keys = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(DIR).filter(d => fs.existsSync(path.join(DIR, d, "plan.json")));
for (const k of keys) {
  const P = JSON.parse(fs.readFileSync(path.join(DIR, k, "plan.json"))).pieces;
  const B = P.map(p => ({ p, lo: p.loc, hi: p.loc.map((v, i) => v + p.scale[i] * 100), m: p.mats[0] }));
  const bad = []; let area = 0;
  for (let ax = 0; ax < 3; ax++) for (const side of [0, 1]) {
    const by = new Map();
    for (const b of B) { const v = Math.round((side ? b.hi : b.lo)[ax]); (by.get(v) || by.set(v, []).get(v)).push(b); }
    for (const [, L] of by) for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
      const a = L[i], b = L[j];
      if (a.m === b.m) continue;
      const o = [0, 1, 2].filter(q => q !== ax).map(q => Math.min(a.hi[q], b.hi[q]) - Math.max(a.lo[q], b.lo[q]));
      if (!(o[0] > 1 && o[1] > 1)) continue;
      const [q1, q2] = [0, 1, 2].filter(q => q !== ax), r0 = [Math.max(a.lo[q1], b.lo[q1]), Math.max(a.lo[q2], b.lo[q2])];
      const plane = (side ? a.hi : a.lo)[ax] + (side ? 1 : -1);
      let shown = 0, all = 0;
      for (let u = r0[0] + 10; u < r0[0] + o[0]; u += 20) for (let v = r0[1] + 10; v < r0[1] + o[1]; v += 20) {
        all++;
        const pt = []; pt[ax] = plane; pt[q1] = u; pt[q2] = v;
        if (!B.some(c => c !== a && c !== b && pt.every((w, q) => w > c.lo[q] + 0.01 && w < c.hi[q] - 0.01))) shown++;
      }
      if (!shown) continue;
      const m2 = o[0] * o[1] / 1e4 * shown / Math.max(1, all);
      bad.push([a.p.label, b.p.label, "xyz"[ax] + (side ? "+" : "-"), m2.toFixed(2)]); area += m2;
    }
  }
  console.log(`${k.padEnd(15)} ${bad.length} coplanar pairs shown, ${area.toFixed(1)} m²`);
  for (const b of bad.slice(0, process.env.V ? 40 : 0)) console.log("   ", b.join("  "));
}
