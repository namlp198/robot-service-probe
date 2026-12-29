// Rebuild the nets from the Gerber and drill files only, for check_fab.py.
// Usage: node gerber_nets.mjs <gerber folder> [folder for PNG images]
// Every layer is drawn on a 0.04 mm grid, copper areas are flood filled and joined through the
// plated holes. Prints JSON: pads (ref.pin -> net number), holes, board size, mask openings.
import fs from "fs";
import path from "path";
import zlib from "zlib";

const [dir, images] = process.argv.slice(2);
const STEP = 0.04, X0 = 49, Y0 = -96, W = 2060, H = 1180;      // mm, covers the 80 x 45 mm board
const files = fs.readdirSync(dir);
const read = ending => fs.readFileSync(path.join(dir, files.find(f => f.endsWith(ending))), "utf8");
const px = x => (x - X0) / STEP, py = y => (y - Y0) / STEP;

function expression(text, args) {
  const code = text.replace(/\$(\d+)/g, (_, n) => `(${args[n - 1] ?? 0})`).replace(/x/gi, "*");
  if (!/^[\d.+\-*/() ]*$/.test(code)) throw new Error("macro: " + text);
  return Function(`return ${code || 0}`)();
}

function draw(text) {
  const grid = new Uint8Array(W * H), flashes = [];
  let ink = 1;
  const row = (y, a, b) => {
    if (y >= 0 && y < H) for (let x = Math.max(0, Math.ceil(a)); x <= Math.min(W - 1, Math.floor(b)); x++) grid[y * W + x] = ink;
  };
  const polygon = loops => {                                   // even-odd, points in mm
    const cross = new Map();
    for (const p of loops) for (let i = 0; i < p.length; i++) {
      let [x1, y1] = p[i], [x2, y2] = p[(i + 1) % p.length];
      x1 = px(x1); x2 = px(x2); y1 = py(y1); y2 = py(y2);
      if (y1 === y2) continue;
      if (y1 > y2) [x1, y1, x2, y2] = [x2, y2, x1, y1];
      for (let y = Math.ceil(y1); y < y2; y++) {
        if (!cross.has(y)) cross.set(y, []);
        cross.get(y).push(x1 + (y - y1) * (x2 - x1) / (y2 - y1));
      }
    }
    for (const [y, xs] of cross) { xs.sort((a, b) => a - b); for (let i = 0; i + 1 < xs.length; i += 2) row(y, xs[i], xs[i + 1]); }
  };
  const disc = (x, y, d) => {
    const r = d / 2 / STEP, cx = px(x), cy = py(y);
    for (let j = Math.ceil(cy - r); j <= cy + r; j++) { const h = Math.sqrt(r * r - (j - cy) ** 2); row(j, cx - h, cx + h); }
  };
  const bar = (x1, y1, x2, y2, w) => {
    const l = Math.hypot(x2 - x1, y2 - y1); if (!l) return;
    const nx = -(y2 - y1) / l * w / 2, ny = (x2 - x1) / l * w / 2;
    polygon([[[x1 + nx, y1 + ny], [x2 + nx, y2 + ny], [x2 - nx, y2 - ny], [x1 - nx, y1 - ny]]]);
  };
  const rect = (x, y, w, h) => polygon([[[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]]]);
  const macros = {}, tools = {};
  const flash = (tool, x, y) => {
    const [kind, a] = tool;
    if (kind === "C") disc(x, y, a[0]);
    else if (kind === "R") rect(x, y, a[0], a[1]);
    else if (kind === "O") {
      const d = Math.min(a[0], a[1]), u = (a[0] - d) / 2, v = (a[1] - d) / 2;
      disc(x - u, y - v, d); disc(x + u, y + v, d); bar(x - u, y - v, x + u, y + v, d);
    } else for (const line of macros[kind]) {
      const [code, ...m] = line.split(",").map(t => expression(t, a));
      if (+code === 0) continue;
      const turn = (deg, X, Y) => { const t = deg * Math.PI / 180; return [x + X * Math.cos(t) - Y * Math.sin(t), y + X * Math.sin(t) + Y * Math.cos(t)]; };
      if (!m[0]) throw new Error("clear macro primitive not supported");
      if (code === 1) disc(...turn(m[4] ?? 0, m[2], m[3]), m[1]);
      else if (code === 4) { const p = []; for (let i = 0; i < m[1]; i++) p.push(turn(m[2 * m[1] + 4] ?? 0, m[2 + 2 * i], m[3 + 2 * i])); polygon([p]); }
      else if (code === 20) bar(...turn(m[6] ?? 0, m[2], m[3]), ...turn(m[6] ?? 0, m[4], m[5]), m[1]);
      else throw new Error("macro primitive " + code);
    }
  };
  let tool, x = 0, y = 0, mode = 1, region = null, pad = null;
  for (const block of text.match(/%[^%]*%|[^*%]+\*/g).map(b => b.trim())) {
    if (block.startsWith("%")) {
      const body = block.slice(1, -1).replace(/\s*\n\s*/g, "");
      let m;
      if (body.startsWith("AM")) { const [name, ...rest] = body.slice(2).split("*").filter(Boolean); macros[name] = rest.filter(l => !/^0 /.test(l)); }
      else if ((m = body.match(/^ADD(\d+)([^,*]+),?([^*]*)\*/))) tools[m[1]] = [m[2], m[3] ? m[3].split("X").map(Number) : []];
      else if ((m = body.match(/^LP([DC])/))) ink = m[1] === "D" ? 1 : 0;
      else if ((m = body.match(/^TO\.P,([^,*]+),([^,*]+)/))) pad = `${m[1]}.${m[2]}`;
      else if (/^TD(\.P)?\*/.test(body)) pad = null;
      else if (!/^(FS|MO|T[FAOD])/.test(body)) throw new Error("not supported: " + body);
      continue;
    }
    const s = block.replace(/\s/g, "").slice(0, -1); let m;
    if (/^G0?4/.test(s) || /^(G75|G90|M02)$/.test(s)) continue;
    if (s === "G36") { region = []; continue; }
    if (s === "G37") { polygon(region); region = null; continue; }
    if ((m = s.match(/^(?:G54)?D(\d{2,})$/))) { tool = tools[m[1]]; continue; }
    if ((m = s.match(/^G0?([123])/))) mode = +m[1];
    const v = Object.fromEntries([...s.matchAll(/([XYIJ])([-+]?\d+)/g)].map(q => [q[1], q[2] / 1e6]));
    const op = s.match(/D0?([123])$/)?.[1]; if (!op) continue;
    const nx = v.X ?? x, ny = v.Y ?? y;
    if (op === "3") { flash(tool, nx, ny); if (pad) flashes.push([pad, nx, ny]); }
    else if (op === "2") { if (region) region.push([[nx, ny]]); }
    else {
      const points = [[nx, ny]];
      if (mode !== 1) {
        const cx = x + (v.I ?? 0), cy = y + (v.J ?? 0), r = Math.hypot(x - cx, y - cy);
        let a = Math.atan2(y - cy, x - cx), b = Math.atan2(ny - cy, nx - cx);
        if (mode === 2 && b >= a) b -= 2 * Math.PI; if (mode === 3 && b <= a) b += 2 * Math.PI;
        const n = Math.max(2, Math.ceil(Math.abs(b - a) * 16)); points.length = 0;
        for (let i = 1; i <= n; i++) points.push([cx + r * Math.cos(a + (b - a) * i / n), cy + r * Math.sin(a + (b - a) * i / n)]);
      }
      let ax = x, ay = y;
      for (const [bx, by] of points) {
        if (region) region.at(-1).push([bx, by]);
        else { const w = tool[1][0]; disc(ax, ay, w); disc(bx, by, w); bar(ax, ay, bx, by, w); }
        ax = bx; ay = by;
      }
    }
    x = nx; y = ny;
  }
  return { grid, flashes };
}

function drill(text) {
  const size = {}, holes = []; let d;
  for (const line of text.split(/\r?\n/)) {
    let m;
    if ((m = line.match(/^T(\d+)C([\d.]+)/))) size[m[1]] = +m[2];
    else if ((m = line.match(/^T(\d+)$/))) d = size[m[1]];
    else if ((m = line.match(/^X([-\d.]+)Y([-\d.]+)(?:G85X([-\d.]+)Y([-\d.]+))?$/))) holes.push([+m[1], +m[2], +(m[3] ?? m[1]), +(m[4] ?? m[2]), d]);
  }
  return holes;
}

function png(name, layers) {                                    // layers: [grid, [r, g, b]] painted in order
  const raw = Buffer.alloc((W * 3 + 1) * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let c = [18, 28, 24]; for (const [g, colour] of layers) if (g[(H - 1 - y) * W + x]) c = colour;
    raw.set(c, y * (W * 3 + 1) + 1 + x * 3);
  }
  const chunk = (type, data) => { const b = Buffer.concat([Buffer.from(type), data]), n = Buffer.alloc(4), c = Buffer.alloc(4); n.writeUInt32BE(data.length); c.writeUInt32BE(zlib.crc32(b)); return Buffer.concat([n, b, c]); };
  const head = Buffer.alloc(13); head.writeUInt32BE(W, 0); head.writeUInt32BE(H, 4); head.set([8, 2, 0, 0, 0], 8);
  fs.writeFileSync(path.join(images, name + ".png"), Buffer.concat([Buffer.from("89504e470d0a1a0a", "hex"), chunk("IHDR", head), chunk("IDAT", zlib.deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]));
}

const copper = [".gtl", ".g1", ".g2", ".gbl"].map(e => draw(read(e)));
const parent = [0], root = i => { while (parent[i] !== i) i = parent[i] = parent[parent[i]]; return i; };
const label = copper.map(({ grid }) => {
  const out = new Int32Array(W * H), stack = [];
  for (let s = 0; s < W * H; s++) if (grid[s] && !out[s]) {
    const id = parent.length; parent.push(id); out[s] = id; stack.push(s);
    while (stack.length) { const p = stack.pop(), x = p % W;
      for (const q of [x ? p - 1 : -1, x < W - 1 ? p + 1 : -1, p - W, p + W]) if (q >= 0 && q < W * H && grid[q] && !out[q]) { out[q] = id; stack.push(q); } }
  }
  return out;
});
const at = (l, x, y) => label[l][Math.round(py(y)) * W + Math.round(px(x))];
const plated = drill(read("-PTH.drl")), bare = drill(read("NPTH.drl"));
let noRing = 0;
for (const [x1, y1, x2, y2, d] of plated) {
  let first = 0;
  for (let l = 0; l < 4; l++) for (const [x, y] of [[x1, y1], [x2, y2]]) for (let k = 0; k < 8; k++) {
    const id = at(l, x + Math.cos(k * Math.PI / 4) * d / 2, y + Math.sin(k * Math.PI / 4) * d / 2);
    if (id) { if (first) parent[root(id)] = root(first); else first = id; } else if (l === 0 || l === 3) noRing++;
  }
}
const pads = {};
for (const l of [0, 3]) for (const [name, x, y] of copper[l].flashes) (pads[name] ??= []).push([at(l, x, y) ? root(at(l, x, y)) : 0, x, y, l]);
const edge = draw(read(".gm1")).grid; let box = [W, H, 0, 0];
edge.forEach((v, i) => { if (v) { const x = i % W, y = (i - x) / W; box = [Math.min(box[0], x), Math.min(box[1], y), Math.max(box[2], x), Math.max(box[3], y)]; } });
const mask = [".gts", ".gbs"].map(e => draw(read(e)).grid), paste = draw(read(".gtp")).grid;
const open = (g, x, y) => g[Math.round(py(y)) * W + Math.round(px(x))];
const closed = [], noPaste = [];
for (const [name, list] of Object.entries(pads)) for (const [, x, y, l] of list) {
  if (!open(mask[l ? 1 : 0], x, y)) closed.push(name);
  if (!l && !open(paste, x, y)) noPaste.push(name);
}
if (images) {
  const silk = [".gto", ".gbo"].map(e => draw(read(e)).grid), gold = [225, 185, 70], track = [60, 120, 80], white = [240, 240, 240], hole = new Uint8Array(W * H);
  for (const [x1, y1, x2, y2, d] of [...plated, ...bare]) for (let j = -90; j <= 90; j++) for (let i = -90; i <= 90; i++)
    for (const t of [0, 0.25, 0.5, 0.75, 1]) if (Math.hypot(i, j) * STEP <= d / 2) hole[Math.round(py(y1 + (y2 - y1) * t) + j) * W + Math.round(px(x1 + (x2 - x1) * t) + i)] = 1;
  const both = (a, b) => a.map((v, i) => v & b[i]);
  [["top", 0, 0], ["bottom", 3, 1]].forEach(([n, l, s]) => png(n, [[copper[l].grid, track], [both(copper[l].grid, mask[s]), gold], [silk[s], white], [hole, [0, 0, 0]], [edge, [255, 80, 80]]]));
  [["in1", 1], ["in2", 2]].forEach(([n, l]) => png(n, [[copper[l].grid, [190, 120, 60]], [hole, [0, 0, 0]], [edge, [255, 80, 80]]]));
}
console.log(JSON.stringify({ pads, plated, bare, noRing, closed, noPaste, size: [(box[2] - box[0]) * STEP, (box[3] - box[1]) * STEP] }));
