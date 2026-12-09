// Offline: the upper floor's stairwell rails in Lvl_01_Slum Section 4 as banister level runs (user 2026-12-07: "also replace the rails
// on the second floor to an equivalent one"). Replaces the AsiaSlum bar rails ROW_Well1_* (the row house's well) and ROW_Well2_* (H4's),
// and the two kit posts at H4's well corners (SM_StairRail_C_001, SM_StairRail_C_2). H4's upper flight runs straight on into its well
// rail (one handrail, mitred), so its head post goes. Runs are whole pieces stretched along their length to fit (the mitre ends of
// pieces with one stretch still meet). A level piece runs toward its local -Y from its pivot. Ends: a post, or 3 cm into a wall (traced).
// Writes Saved/LinearSlums/banister_s4_upper.json. UE cm, upper floor z = 368.
import fs from 'fs';
const AS = '/Game/ThirdPerson/Props/ClaudeMade/Banister/SM_Banister_';
const Z = 368;
const YAW = { '-x': -90, '+x': 90, '-y': 0, '+y': 180 };
const step = { '-x': [-1, 0], '+x': [1, 0], '-y': [0, -1], '+y': [0, 1] };
const r = v => Math.round(v * 1000) / 1000;
const add = [];
function run(label, from, dir, len) {
  const n = len < 75 ? 1 : Math.max(1, Math.round(len / 100)), piece = len < 75 ? 'Level_0_5m' : 'Level_1m', unit = len < 75 ? 50 : 100;
  const sc = len / (n * unit), [dx, dy] = step[dir];
  for (let i = 0; i < n; i++)
    add.push({ label: `${label}${i}`, asset: AS + piece, loc: [from[0] + dx * i * unit * sc, from[1] + dy * i * unit * sc, Z].map(r),
               yaw: YAW[dir], scale: [1, r(sc), 1] });
}
const post = (label, x, y) => add.push({ label, asset: AS + 'Post', loc: [x, y, Z], yaw: 0, scale: [1, 1, 1] });
// row house: the long side along y = -986 (x 56 to -564, ends in the open), the end across x = 56 to the wall at y = -807.5
post('ROW_Well1_BanPost0', 56, -986);
run('ROW_Well1_BanA', [56, -986], '-x', 56 + 564);
post('ROW_Well1_BanPost1', -564, -986);
run('ROW_Well1_BanB', [56, -986], '+y', -804.5 + 986);
// H4: the upper flight's head (x -860.9, y 203.74) straight on to the north corner, east along y = 254.5, south along x = -670.3 to the
// party wall (y -191.5)
run('ROW_Well2_BanHead', [-860.9, 203.74], '+y', 254.5 - 203.74);
post('ROW_Well2_BanPost0', -860.9, 254.5);
run('ROW_Well2_BanN', [-860.9, 254.5], '+x', 860.9 - 670.3);
post('ROW_Well2_BanPost1', -670.3, 254.5);
run('ROW_Well2_BanE', [-670.3, 254.5], '-y', 254.5 + 194.5);
const remove = ['ROW_Well1_X595_0', 'ROW_Well1_Y702_0', 'ROW_Well1_Y702_1', 'ROW_Well1_Y702_2', 'ROW_Well2_X_0', 'ROW_Well2_X_1',
                'ROW_Well2_Y_0', 'SM_StairRail_C_001', 'SM_StairRail_C_2', 'ROW_Stair3_BanPost1'];
fs.writeFileSync('Saved/LinearSlums/banister_s4_upper.json', JSON.stringify({ add, remove, folder: 'Slums/Interiors/Banister', tag: 'S4' }, null, 1));
for (const a of add) console.log(a.label, a.asset.split('_').pop(), a.loc, a.yaw, a.scale[1]);
