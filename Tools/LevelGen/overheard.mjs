// Overheard conversations (2026-12-05). User: "add "overheard" mook conversation setups, where it triggers from an "unspotted"
// position and a conversation happens between enemies. Try for a at least 3 of these per level. This should add some length to the
// level but dont count it because it is interrrupateble. No need to worry about the conversation content. Thats a future task".
//
// Each one sits on a fight: two or three of that fight's gunmen talk where they stand, and the player, still unseen, hears it from
// a listening spot on the route just before the fight's trigger. User, mid-task: "note it can be overheard on adjacent rooms if
// you need": the spot may be in the next room, through a wall or a doorway. It's interruptible: if he's seen, or fires, the fight starts at
// once, so its time is never added to the level's minutes. The lines are written later.
//
// Shared by the layout_linear_*.mjs generators:
//   const OVERHEARD = resolveOverheard([{ fight: "F3", note: "..." }, ...], FIGHTS, routeFor);
// routeFor(F) returns the route points walked up to and into F's room, in order, on F's floor ([[x, y], ...]).
// An entry may give `who` (the talkers, [[x, y], ...]) or `listen` ([x, y]) to override what's picked.

const d = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
const r2 = n => Math.round(n * 100) / 100;
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
export const OH_SECONDS = [20, 45];   // a conversation heard out, for the note only; never added to the minutes

// The talkers: the fight's two closest gunmen (three if a third is near), drawn together round their midpoint, 1.6 m apart, as
// men stand to talk. When the fight starts they go to their fight spots.
function talkers(F) {
  const fo = F.foes.filter(e => (e[3] ?? F.f) === F.f).map(e => [e[0], e[1]]);
  let best = null;
  for (let i = 0; i < fo.length; i++) for (let j = i + 1; j < fo.length; j++) {
    const dd = d(fo[i], fo[j]);
    if (!best || dd < best.dd) best = { dd, w: [fo[i], fo[j]] };
  }
  if (!best) throw new Error("overheard: " + F.id + " has fewer than two gunmen");
  const mid = [(best.w[0][0] + best.w[1][0]) / 2, (best.w[0][1] + best.w[1][1]) / 2];
  const ux = (best.w[1][0] - best.w[0][0]) / best.dd, uy = (best.w[1][1] - best.w[0][1]) / best.dd;
  const third = fo.filter(p => !best.w.includes(p)).sort((a, b) => d(a, mid) - d(b, mid))[0];
  const R = 0.8, two = [[mid[0] - ux * R, mid[1] - uy * R], [mid[0] + ux * R, mid[1] + uy * R]];
  return third && d(third, mid) < 4.5 ? [...two, [mid[0] - uy * R * 1.2, mid[1] + ux * R * 1.2]] : two;
}

// Walk the route, densified to 0.25 m: the first point within REACH of the talkers is where he'd come into the room;
// the listening spot is BACK metres before it along the route, outside the trigger.
function listenSpot(pts, mid, REACH = 8, BACK = 2) {
  const dense = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const n = Math.max(1, Math.ceil(d(pts[i], pts[i + 1]) / 0.25));
    for (let k = 0; k < n; k++) dense.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k / n, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k / n]);
  }
  if (pts.length) dense.push(pts[pts.length - 1]);
  let hit = dense.findIndex(p => d(p, mid) <= REACH);
  if (hit < 0) hit = dense.reduce((b, p, k) => (d(p, mid) < d(dense[b], mid) ? k : b), 0);
  return dense[Math.max(0, hit - Math.round(BACK / 0.25))];
}

export function resolveOverheard(list, FIGHTS, routeFor) {
  return list.map((o, k) => {
    const F = FIGHTS.find(F => F.id === o.fight);
    if (!F) throw new Error("overheard: no fight " + o.fight);
    const who = o.who || talkers(F);
    const mid = [who.reduce((n, p) => n + p[0], 0) / who.length, who.reduce((n, p) => n + p[1], 0) / who.length];
    const pts = o.listen ? null : routeFor(F);
    if (pts && !pts.length) throw new Error("overheard: no route to " + F.id + "; give it a listen spot");
    const listen = o.listen || listenSpot(pts, mid);
    return { id: "O" + (k + 1), fight: F.id, sec: F.sec, f: F.f, room: F.room, who: who.map(p => p.map(r2)), at: mid.map(r2),
      listen: listen.map(r2), heard_m: r2(d(listen, mid)), note: o.note || "Unseen, short of " + F.trigger.replace(/^the /, "the ") + "." };
  });
}

// Plan marker: a dotted line from where he listens to a speech mark between the talkers.
export function overheardSvg(O, f, fs) {
  let s = "";
  for (const o of O.filter(o => o.f === f)) {
    const [mx, my] = o.at, [lx, ly] = o.listen;
    s += `<line x1="${lx}" y1="${ly}" x2="${mx}" y2="${my}" class="oh-l"/>`;
    for (const p of o.who) s += `<line x1="${p[0]}" y1="${p[1]}" x2="${mx}" y2="${my}" class="oh-w"/>`;
    s += `<circle cx="${lx}" cy="${ly}" r="${fs(0.38)}" class="oh-e"/>`;
    s += `<g transform="translate(${mx} ${my})"><path d="M${fs(-0.95)} ${fs(-0.6)}h${fs(1.9)}v${fs(1)}h${fs(-1.1)}l${fs(-0.5)} ${fs(0.45)}v${fs(-0.45)}h${fs(-0.3)}z" class="oh-b"/>`
      + `<text x="${fs(1.15)}" y="${fs(-0.55)}" class="t-oh" style="font-size:${fs(0.72)}px">${o.id}</text></g>`;
  }
  return s;
}

export function overheardSheet(O) {
  const rows = O.map(o => `<tr><td>${o.id}</td><td>${o.sec}</td><td>${o.fight} · ${esc(o.room)}</td><td>${o.who.length} gunmen</td>`
    + `<td>${o.heard_m.toFixed(1)} m</td><td class="small">${esc(o.note)}</td></tr>`).join("");
  return `
  <div class="sheet">
    <div class="sheet-head"><h2>Overheard</h2><span class="meta">${O.length} conversations between gunmen, heard unseen · speech mark = the talkers · dotted line from where he listens · lines written later</span></div>
    <div class="pad tw"><table><tr><th>#</th><th>Sec</th><th>Before</th><th>Talking</th><th>Heard from</th><th>Notes</th></tr>${rows}</table>
    <p class="note"><b>How they work (yours, 2026-12-05):</b> he comes up on the fight's room <b>unspotted</b>, and two or three of its gunmen are talking. He can stop and listen from the dotted spot, outside the fight's trigger; <b>from the next room is fine</b>, through a wall or a doorway (yours, 2026-12-05). If he's seen, steps in, or fires, they break off and the fight starts. <b>Not counted in the minutes:</b> a conversation heard out adds about ${OH_SECONDS[0]}–${OH_SECONDS[1]} s, but it can be cut short at any moment. What they say is a later task.</p></div>
  </div>
`;
}

export const OH_CSS = `
.oh-l { stroke: var(--oh); stroke-width: .16; stroke-dasharray: .3 .3; fill: none; }
.oh-w { stroke: var(--oh); stroke-width: .1; opacity: .7; }
.oh-e { fill: var(--sheet); stroke: var(--oh); stroke-width: .16; }
.oh-b { fill: var(--oh); stroke: var(--sheet); stroke-width: .08; }
.t-oh { font-family: var(--mono); font-weight: 600; fill: var(--oh); }
:root { --oh: #a23b84; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --oh: #e07cc4; } }
:root[data-theme="dark"] { --oh: #e07cc4; }
`;
