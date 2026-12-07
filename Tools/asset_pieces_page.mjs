// Builds Documentation/Asset_Pieces_List.html from Documentation/Asset_Pieces_List.md (2026-12-04, user: "put this an an easily
// viewable format"). The .md stays the source: edit it, then run  node Tools/asset_pieces_page.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const md = fs.readFileSync(path.join(ROOT, "Documentation/Asset_Pieces_List.md"), "utf8").replace(/\r\n/g, "\n");
const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const inl = s => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/\*([^*]+)\*/g, "<i>$1</i>")
  .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");
const MIS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15];
const ALL_PORT = [5, 9, 10, 13];
function used(t) {
  const s = t.toLowerCase(), set = new Set();
  if (/^(all|most)\b/.test(s) && !/all port/.test(s)) MIS.forEach(m => set.add(m));
  if (/all port/.test(s)) ALL_PORT.forEach(m => set.add(m));
  for (const n of s.match(/\d+/g) || []) if (MIS.includes(+n)) set.add(+n);
  return [...set].sort((a, b) => a - b);
}
const fams = [], rows = [], levels = {}, start = [];
let fam = null, part = null;
for (const line of md.split("\n")) {
  let m;
  if ((m = line.match(/^## Part ([A-D])/))) { part = m[1]; continue; }
  if ((m = line.match(/^### ([AB]\d+)\. (.+)$/))) { fam = { id: m[1], name: m[2].replace(/\s*\(.*\)$/, "") }; fams.push(fam); continue; }
  if (fam && (part === "A" || part === "B") && line.startsWith("| ") && !/^\| (Piece|Material) \|/.test(line) && !/^\|---/.test(line)) {
    const c = line.slice(2, -2).split(" | ");
    const st = (c[2].match(/Have|Check|Need|Done|Out/) || ["?"])[0];
    if (st === "?") throw new Error("unknown status: " + line);
    rows.push({ f: fam.id, piece: inl(c[0]), usedTxt: esc(c[1]), used: used(c[1]), st, notes: c.slice(3).filter(x => x.trim()).map(inl).join(" · ") });
  }
  if (part === "C" && (m = line.match(/^- \*\*(\d+) ([^:]+):\*\* (.+)$/))) levels[+m[1]] = { name: m[2], text: m[3] };
  else if (part === "C" && /^  \S/.test(line) && Object.keys(levels).length) { const k = Object.keys(levels).pop(); levels[k].text += " " + line.trim(); }
  if (part === "D" && (m = line.match(/^(\d+)\. (.+)$/))) start.push(m[2]);
  else if (part === "D" && /^   \S/.test(line) && start.length) start[start.length - 1] += " " + line.trim();
}
for (const k in levels) levels[k].text = inl(levels[k].text);
const data = { fams, rows, levels, start: start.map(inl), mis: MIS };
const counts = { Have: 0, Check: 0, Need: 0, Done: 0, Out: 0 };
rows.forEach(r => counts[r.st]++);
const tpl = fs.readFileSync(path.join(ROOT, "Tools/asset_pieces_page.html"), "utf8");
const out = tpl.replace("/*DATA*/null", JSON.stringify(data).replace(/</g, "\\u003c"))
  .replace(/\{\{(\w+)\}\}/g, (_, k) => ({ total: rows.length, ...counts })[k]);
fs.writeFileSync(path.join(ROOT, "Documentation/Asset_Pieces_List.html"), out);
console.log(`${rows.length} pieces (${JSON.stringify(counts)}), ${fams.length} families, ${Object.keys(levels).length} levels, ${start.length} start items`);
