// Offline: the ClaudeMade banister for Lvl_01_Slum Section 4's three stairs (user 2026-12-07: "generate a banister for stairs, use
// the stairs in S4 as reference and scale", then "Yes, fit them"). Replaces the kit posts and pipe rails (ROW_Stair*_Post*/Rail*)
// and the half landing's bar rail (ROW_Landing2_Rail_0). Nosings are the step edges traced down along each open side (2026-12-07):
// the overlapping kit flights leave uneven treads, so the banister's line is the kit slope fitted to them (worst edge off it
// shown as "dev"). Writes Saved/LinearSlums/banister_s4.json for the bridge placer. UE cm.
import fs from 'fs';
const G = 300 * 0.538 / 6, R = 114.9 * 1.015 / 6, K = R / G;          // the banister's slope, as built
const AS = '/Game/ThirdPerson/Props/ClaudeMade/Banister/SM_Banister_';
const stairs = [
  // name, climb axis and sign (s = sign * coord), the fixed coordinate of the banister's centreline (7 cm in from the open
  // edge), yaw (the piece climbs toward its local -Y), floor at the foot, floor at the head, nosings [coord, z], pieces up,
  // what comes at the head ("newel" or a level run to coord)
  { name: 'Stair1', axis: 'x', sign: -1, fixed: -801.1 - 0.59 * 307 + 7, yaw: -90, zf: 18, zt: 368, pieces: ['Slope_6', 'Slope_6', 'Slope_6'],
    head: 'newel', nos: [[-45.5, 23], [-69.5, 41.4], [-90.5, 58.6], [-114.5, 76], [-138.5, 86.6], [-159.5, 100.8], [-180.5, 120.2],
      [-204.5, 138.6], [-225.5, 155.8], [-249.5, 173.2], [-273.5, 183.8], [-294.5, 198], [-315.5, 217.4], [-339.5, 235.8], [-360.5, 253],
      [-381.5, 270.4], [-408.5, 281], [-426.5, 295.2], [-450.5, 314.6], [-471.5, 333], [-495.5, 350.2], [-516.5, 367.6]] },
  { name: 'Stair2', axis: 'y', sign: -1, fixed: -846 + 0.564 * 307 - 7, yaw: 0, zf: 18, zt: 193, pieces: ['Slope_6', 'Slope_3'],
    head: -192, nos: [[283.5, 23], [262.5, 42.4], [238.5, 60.8], [217.5, 78], [196.5, 95.4], [169.5, 106], [151.5, 120.2], [127.5, 139.6],
      [106.5, 158], [82.5, 175.2], [61.5, 192.6]] },
  { name: 'Stair3', axis: 'y', sign: 1, fixed: -853.9 - 7, yaw: 180, zf: 193, zt: 368, pieces: ['Slope_3', 'Slope_6'],
    head: 'newel', nos: [[-3.5, 217.4], [17.5, 235.8], [41.5, 253], [62.5, 270.4], [89.5, 281], [107.5, 295.2], [131.5, 314.6],
      [152.5, 333], [173.5, 350.2], [197.5, 367.6]] },
];
const r = v => Math.round(v * 100) / 100;
const add = [], info = {};
for (const st of stairs) {
  const d = st.nos.map(([c, z]) => z - K * st.sign * c);
  const c0 = (Math.max(...d) + Math.min(...d)) / 2;
  const sf = (st.zf - c0) / K, sh = (st.zt - c0) / K;
  const n = st.pieces.reduce((a, p) => a + +p.split('_')[1], 0);
  const at = (s, z) => st.axis === 'x' ? [st.sign * s, st.fixed, z] : [st.fixed, st.sign * s, z];
  info[st.name] = { foot: r(st.sign * sf), head: r(st.sign * sh), dev: r((Math.max(...d) - Math.min(...d)) / 2), treads: n, needed: r((sh - sf) / G) };
  let s = sf, i = 0;
  add.push({ label: `ROW_${st.name}_BanNewel0`, asset: AS + 'Post', loc: at(sf, st.zf).map(r), yaw: st.yaw });
  for (const p of st.pieces) {
    add.push({ label: `ROW_${st.name}_Ban${i++}`, asset: AS + p, loc: at(s, K * s + c0).map(r), yaw: st.yaw });
    s += +p.split('_')[1] * G;
  }
  if (st.head === 'newel') {
    add.push({ label: `ROW_${st.name}_BanNewel1`, asset: AS + 'Post', loc: at(sh, st.zt).map(r), yaw: st.yaw });
  } else {                                     // a level run straight on along the landing to the wall
    let len = st.sign * st.head - sh, j = 0, u = sh;
    info[st.name].landing = r(len);
    while (len > 1) {
      const p = len >= 100 ? 'Level_1m' : 'Level_0_5m', l = p === 'Level_1m' ? 100 : 50;
      add.push({ label: `ROW_${st.name}_BanLand${j++}`, asset: AS + p, loc: at(u, st.zt).map(r), yaw: st.yaw });
      u += l; len -= l;
    }
    info[st.name].into_wall = r(-len);
  }
}
const remove = ['ROW_Landing2_Rail_0'];
for (let i = 0; i < 8; i++) remove.push(`ROW_Stair1_PostW${i}`);
remove.push('ROW_Stair1_RailW0', 'ROW_Stair1_RailW1');
for (const n of [2, 3]) { for (let i = 0; i < 4; i++) remove.push(`ROW_Stair${n}_Post${i}`); remove.push(`ROW_Stair${n}_Rail0`, `ROW_Stair${n}_Rail1`); }
fs.writeFileSync('Saved/LinearSlums/banister_s4.json', JSON.stringify({ add, remove, folder: 'Slums/Interiors/Banister', tag: 'S4' }, null, 1));
console.log(JSON.stringify(info), add.length, 'add', remove.length, 'remove');
for (const a of add) console.log(a.label, a.asset.split('_').slice(-2).join('_'), a.loc, a.yaw);
