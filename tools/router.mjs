// Grid router for board A. Called by tools/route_board.py: node router.mjs in.json out.json
//
// Two signal layers (0 = F.Cu, 1 = B.Cu), 0.1 mm grid, 45 degree tracks. Every net is routed with A*;
// crossing another net is allowed at a price that grows each round (negotiated congestion), until no
// net shares copper space with another. Plane nets only need a track from each pad to a via.
// Clearances are exact distances to pads and tracks, so KiCad DRC is a second, independent check.
import fs from "node:fs";

const job = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const G = 0.1, NX = Math.round(job.width / G) + 1, NY = Math.round(job.height / G) + 1, N = NX * NY;
// A diagonal step passes up to 0.007 mm closer to an obstacle than its two grid points do.
const EPS = 1e-6, STEP_MARGIN = 0.008, VIA_COST = 90, MAX_ROUNDS = job.rounds ?? 60;
const nets = new Map(job.nets.map(n => [n.name, n]));
const pads = job.pads, zones = job.zones;                       // zones: outer copper areas of power nets
const id = (x, y) => y * NX + x, X = i => (i % NX) * G, Y = i => Math.floor(i / NX) * G;

const hypot = (a, b) => Math.sqrt(a * a + b * b);              // Math.hypot is many times slower

function clr(a, b) {
  if (!a || !b) return Math.max(job.nets[0].minClr ?? 0.2, 0.2);
  const pair = job.pairs.find(p => (p[0] === a && p[1] === b) || (p[0] === b && p[1] === a));
  return pair ? pair[2] : Math.max(nets.get(a).clr, nets.get(b).clr);
}
const distRect = (x, y, r) => hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - y, 0, y - r[3]));
function distSeg(x, y, s) {
  const dx = s.x2 - s.x1, dy = s.y2 - s.y1, l = dx * dx + dy * dy;
  const t = l ? Math.min(1, Math.max(0, ((x - s.x1) * dx + (y - s.y1) * dy) / l)) : 0;
  return hypot(x - s.x1 - t * dx, y - s.y1 - t * dy);
}
function cells(x1, y1, x2, y2, r, fn) {
  const a = Math.max(0, Math.ceil((x1 - r) / G)), b = Math.min(NX - 1, Math.floor((x2 + r) / G));
  const c = Math.max(0, Math.ceil((y1 - r) / G)), d = Math.min(NY - 1, Math.floor((y2 + r) / G));
  for (let y = c; y <= d; y++) for (let x = a; x <= b; x++) fn(id(x, y), x * G, y * G);
}
const stampRect = (map, rect, r0, v, r = r0 + STEP_MARGIN) => cells(...rect, r, (i, x, y) => { if (distRect(x, y, rect) < r - EPS) map[i] += v; });
const stampSeg = (map, s, r0, v, r = r0 + STEP_MARGIN) => cells(Math.min(s.x1, s.x2), Math.min(s.y1, s.y2), Math.max(s.x1, s.x2), Math.max(s.y1, s.y2),
  r, (i, x, y) => { if (distSeg(x, y, s) < r - EPS) map[i] += v; });
function inPoly(x, y, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
}
function edgeDist(x, y) {
  const w = job.width, h = job.height, R = job.radius;
  const cx = Math.min(Math.max(x, R), w - R), cy = Math.min(Math.max(y, R), h - R);
  const corner = (x < R || x > w - R) && (y < R || y > h - R);
  return corner ? R - hypot(x - cx, y - cy) : Math.min(x, y, w - x, h - y);
}
const EDGE = new Float32Array(N);
for (let i = 0; i < N; i++) EDGE[i] = edgeDist(X(i), Y(i));

// ---- state: routes[net] = {segs:[{l,x1,y1,x2,y2,hw}], vias:[{x,y,r,hole}]} ----
const routes = new Map(job.nets.map(n => [n.name, { segs: [], vias: [] }]));
const fixed = new Map(job.nets.map(n => [n.name, { segs: n.segs ?? [], vias: n.vias ?? [] }]));
const hist = [new Float32Array(N), new Float32Array(N)];
const VR = job.via.r, VH = job.via.hole / 2;

for (const z of zones) {
  const xs = z.poly.map(p => p[0]), ys = z.poly.map(p => p[1]);
  z.cells = [];
  cells(Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), 0, (i, x, y) => { if (inPoly(x, y, z.poly)) z.cells.push(i); });
}

// Blocked maps for a net: hard (never) and soft (other nets that can be ripped up).
function maps(net, hw) {
  const hard = [new Uint16Array(N), new Uint16Array(N)], soft = [new Uint16Array(N), new Uint16Array(N)];
  const vhard = new Uint16Array(N), vsoft = new Uint16Array(N);
  for (let i = 0; i < N; i++) {
    if (EDGE[i] < 0.3 + hw - EPS) { hard[0][i] = hard[1][i] = 1; }
    if (EDGE[i] < 0.3 + VR - EPS) vhard[i] = 1;
  }
  for (const p of pads) {
    if (p.net !== net.name) {
      const c = clr(net.name, p.net);
      for (const l of p.layers) stampRect(hard[l], p.rect, hw + c, 1);
      stampRect(vhard, p.rect, VR + c, 1);
    } else stampRect(vhard, p.rect, p.hole ? VR + 0.25 : VR + 0.05, 1);
    if (p.hole) stampRect(vhard, p.rect, VR + 0.2, 1);
  }
  const add = (o, item, h, vh) => {
    const c = clr(net.name, o);
    for (const s of item.segs) { stampSeg(h[s.l], s, hw + c + s.hw, 1); stampSeg(vh, s, VR + c + s.hw, 1); }
    for (const v of item.vias) {
      const s = { x1: v.x, y1: v.y, x2: v.x, y2: v.y };
      stampSeg(h[0], s, hw + c + v.r, 1); stampSeg(h[1], s, hw + c + v.r, 1);
      stampSeg(vh, s, Math.max(VR + c + v.r, VH + v.hole / 2 + 0.25), 1);
    }
  };
  for (const [o, item] of fixed) if (o !== net.name) add(o, item, hard, vhard);
  for (const [o, item] of routes) if (o !== net.name) add(o, item, soft, vsoft);
  for (const v of [...fixed.get(net.name).vias, ...routes.get(net.name).vias])
    stampSeg(vhard, { x1: v.x, y1: v.y, x2: v.x, y2: v.y }, VH + v.hole / 2 + 0.25, 1);
  // Cost areas: copper areas of power nets, and distance to nets that must stay apart.
  const extra = [new Float32Array(N), new Float32Array(N)];
  for (const z of zones) if (z.net !== net.name) for (const i of z.cells) extra[z.layer][i] += z.cost;
  if (job.avoid?.nets.includes(net.name)) for (const q of job.avoid.rects) stampRect(extra[job.avoid.layer], q, 0.01, job.avoid.cost);
  for (const [a, b, gap, cost] of job.apart) {
    const o = a === net.name ? b : b === net.name ? a : null;
    if (!o) continue;
    for (const item of [fixed.get(o), routes.get(o)]) for (const s of item.segs) stampSeg(extra[s.l], s, hw + s.hw + gap, cost);
  }
  return { hard, soft, vhard, vsoft, extra };
}

// ---- A* over (layer, cell) with a bucket queue; integer-ish costs scaled by 10 per grid step ----
const g = new Float32Array(2 * N), from = new Int32Array(2 * N), stamp = new Int32Array(2 * N), closed = new Int32Array(2 * N);
let tick = 0;
const DIRS = [[1, 0, 10], [-1, 0, 10], [0, 1, 10], [0, -1, 10], [1, 1, 14.142], [1, -1, 14.142], [-1, 1, 14.142], [-1, -1, 14.142]];
function search(net, m, sources, goal, box, pres) {
  tick++;
  const buckets = [];
  let cur = 0, count = 0;
  const h = (x, y) => {
    if (!box) return 0;
    const dx = Math.max(box[0] - x, 0, x - box[2]), dy = Math.max(box[1] - y, 0, y - box[3]);
    return 10 * Math.max(dx, dy) + 4.142 * Math.min(dx, dy);
  };
  const push = (n, cost, prev) => {
    if (stamp[n] === tick && g[n] <= cost) return;
    stamp[n] = tick; g[n] = cost; from[n] = prev;
    const c = n % N, f = Math.max(cur, Math.floor(cost + h(c % NX, Math.floor(c / NX))));
    (buckets[f] ??= []).push(n); count++;
  };
  for (const s of sources) push(s, 0, -1);
  while (count) {
    while (!buckets[cur]?.length) { buckets[cur] = undefined; cur++; }
    const n = buckets[cur].pop(); count--;
    if (closed[n] === tick) continue;
    closed[n] = tick;
    const l = n < N ? 0 : 1, c = n % N, x = c % NX, y = Math.floor(c / NX);
    if (goal(l, c, from[n])) {
      const path = [];
      for (let k = n; k !== -1; k = from[k]) path.push(k);
      return path.reverse();
    }
    const M = m.hard[l], S = m.soft[l], E = m.extra[l], H = hist[l];
    for (const [dx, dy, w] of DIRS) {
      const a = x + dx, b = y + dy;
      if (a < 0 || b < 0 || a >= NX || b >= NY) continue;
      const j = id(a, b);
      if (M[j] || closed[l * N + j] === tick) continue;
      push(l * N + j, g[n] + w * (1 + E[j] + H[j] + (S[j] ? pres * S[j] : 0) + (l !== net.prefer ? 0.15 : 0)), n);
    }
    if (!net.noVia && !m.vhard[c]) {
      const o = (1 - l) * N + c;
      if (closed[o] !== tick) push(o, g[n] + VIA_COST * (net.viaCost ?? 1) + m.extra[0][c] * 40 + m.extra[1][c] * 40
        + (m.vsoft[c] ? 30 * pres * m.vsoft[c] : 0) + 40 * (hist[0][c] + hist[1][c]), n);
    }
  }
  return null;
}

function toRoute(path, hw) {
  const segs = [], vias = [];
  let i = 0;
  while (i < path.length - 1) {
    const a = path[i], b = path[i + 1];
    if (a % N === b % N) { vias.push({ x: X(a % N), y: Y(a % N), r: VR, hole: job.via.hole }); i++; continue; }
    const d = b - a;
    let k = i + 1;
    while (k < path.length - 1 && path[k + 1] - path[k] === d) k++;
    segs.push({ l: a < N ? 0 : 1, x1: X(a % N), y1: Y(a % N), x2: X(path[k] % N), y2: Y(path[k] % N), hw });
    i = k;
  }
  return { segs, vias };
}
const planeAt = (net, x, y) => !!net.plane && net.plane.some(p => inPoly(x, y, p)) && !(net.notPlane ?? []).some(p => inPoly(x, y, p));

function terminalCells(p, m) {
  const out = [];
  const k = p.shrink, inner = [p.rect[0] + k, p.rect[1] + k, p.rect[2] - k, p.rect[3] - k];
  cells(...inner, 0, i => { for (const l of p.layers) if (!m.hard[l][i]) out.push(l * N + i); });
  if (!out.length) {                                             // a pad smaller than the grid: nearest cell
    const cx = (p.rect[0] + p.rect[2]) / 2, cy = (p.rect[1] + p.rect[3]) / 2;
    for (const l of p.layers) out.push(l * N + id(Math.round(cx / G), Math.round(cy / G)));
  }
  return out;
}
function segCells(s) {
  const out = [], n = Math.round(Math.max(Math.abs(s.x2 - s.x1), Math.abs(s.y2 - s.y1)) / G);
  for (let k = 0; k <= n; k++) out.push(s.l * N + id(Math.round((s.x1 + (s.x2 - s.x1) * k / Math.max(n, 1)) / G), Math.round((s.y1 + (s.y2 - s.y1) * k / Math.max(n, 1)) / G)));
  return out;
}

// Route one net completely. Returns the number of connections that failed.
function routeNet(net, pres) {
  routes.set(net.name, { segs: [], vias: [], keep: [] });
  const hw = net.hw, m = maps(net, hw), mine = pads.filter(p => p.net === net.name), fix = fixed.get(net.name), r = routes.get(net.name);
  // Groups of terminals that are already joined: pads, fixed tracks, fixed vias, planes.
  const items = [...mine.map(p => ({ pad: p, cells: terminalCells(p, m) })),
    ...fix.segs.map(s => ({ seg: s, cells: segCells(s) })),
    ...fix.vias.map(v => ({ via: v, cells: [id(Math.round(v.x / G), Math.round(v.y / G)), N + id(Math.round(v.x / G), Math.round(v.y / G))] }))];
  const parent = items.map((_, i) => i), find = i => parent[i] === i ? i : (parent[i] = find(parent[i]));
  const sets = items.map(i => new Set(i.cells));
  for (let i = 0; i < items.length; i++) for (let j = 0; j < i; j++) {
    const a = items[i], b = items[j];
    let joined = a.cells.some(c => sets[j].has(c)) || (a.pad && b.pad && a.pad.number === b.pad.number && a.pad.ref === b.pad.ref && a.pad.joined);
    for (const [s, p] of [[a.seg, b.pad], [b.seg, a.pad]]) if (s && p && p.layers.includes(s.l))
      joined ||= distRect(s.x1, s.y1, p.rect) < EPS || distRect(s.x2, s.y2, p.rect) < EPS;
    if (joined) parent[find(i)] = find(j);
  }
  for (const z of zones) if (z.net === net.name && z.solid) {   // pads inside a wide copper area are joined by it
    const inside = items.map((it, i) => i).filter(i => {
      const it = items[i], c = it.pad ? [(it.pad.rect[0] + it.pad.rect[2]) / 2, (it.pad.rect[1] + it.pad.rect[3]) / 2] : it.via ? [it.via.x, it.via.y] : null;
      return c && (it.via || it.pad.layers.includes(z.layer)) && inPoly(c[0], c[1], z.poly);
    });
    for (const i of inside) parent[find(i)] = find(inside[0]);
  }
  const PLANE = net.plane ? items.length : -1;
  if (net.plane) {
    parent.push(PLANE); items.push({ cells: [] });
    for (let i = 0; i < PLANE; i++) {
      const it = items[i], p = it.pad ?? it.via, x = it.via ? it.via.x : p.rect && (p.rect[0] + p.rect[2]) / 2, y = it.via ? it.via.y : p.rect && (p.rect[1] + p.rect[3]) / 2;
      if (((it.pad && it.pad.hole) || it.via) && planeAt(net, x, y)) parent[find(i)] = find(PLANE);
    }
  }
  let failed = 0;
  const group = k => items.flatMap((it, i) => find(i) === k ? it.cells : []);
  const connect = (src, goalSet, box, toPlane) => {
    const goal = toPlane
      ? (l, c, prev) => goalSet.has(l * N + c) || (prev !== -1 && prev % N === c && planeAt(net, X(c), Y(c)))
      : (l, c) => goalSet.has(l * N + c);
    const path = search(net, m, src, goal, box, pres);
    if (!path) return null;
    r.keep.push(path[0] % N, path.at(-1) % N);                   // joints; a track may only touch a pad in passing
    const out = toRoute(path, hw);
    for (const v of out.vias) stampSeg(m.vhard, { x1: v.x, y1: v.y, x2: v.x, y2: v.y }, 2 * VH + 0.25, 1);
    r.segs.push(...out.segs); r.vias.push(...out.vias);
    return path;
  };
  for (;;) {
    const roots = [...new Set(items.map((_, i) => find(i)))];
    if (roots.length <= 1) break;
    let a, target;
    const forced = net.force?.map(([p, q]) => [p, q].map(t => find(items.findIndex(i => i.pad && `${i.pad.ref}.${i.pad.number}` === t)))).find(([p, q]) => p !== q);
    if (forced) [a, target] = forced;
    else if (net.plane) { a = roots.find(k => k !== find(PLANE)); target = find(PLANE); }
    else {
      // smallest group first, to any other group
      a = roots.sort((p, q) => group(p).length - group(q).length)[0]; target = null;
    }
    const src = group(a), goalCells = new Set();
    for (const k of roots) if (k !== a && (target === null || k === target)) for (const c of group(k)) goalCells.add(c);
    let box = null;
    if (!(net.plane && target === find(PLANE))) {
      box = [1e9, 1e9, -1, -1];
      for (const c of goalCells) { const x = c % N % NX, y = Math.floor(c % N / NX); box = [Math.min(box[0], x), Math.min(box[1], y), Math.max(box[2], x), Math.max(box[3], y)]; }
    }
    const path = connect(src, goalCells, box, net.plane && target === find(PLANE));
    if (!path) { failed++; parent[find(a)] = find(target ?? roots.find(k => k !== a)); continue; }
    const end = path.at(-1);
    let k = items.findIndex((it, i) => find(i) !== find(a) && it.cells.includes(end));
    if (k < 0) k = PLANE;
    items[items.findIndex((_, i) => find(i) === a)].cells.push(...path);
    parent[find(a)] = find(k);
  }
  return failed;
}

// ---- conflicts between two routed nets (exact) ----
function segSeg(a, b) {
  const cross = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]);
  const A = [a.x1, a.y1], B = [a.x2, a.y2], C = [b.x1, b.y1], D = [b.x2, b.y2];
  if (cross(A, B, C) * cross(A, B, D) < -1e-12 && cross(C, D, A) * cross(C, D, B) < -1e-12) return 0;
  return Math.min(distSeg(...C, a), distSeg(...D, a), distSeg(...A, b), distSeg(...B, b));
}
function dot0(v) { return { x1: v.x, y1: v.y, x2: v.x, y2: v.y }; }
const dot = dot0;
function conflicts(a, ra, b, rb) {
  const c = clr(a, b), out = [];
  for (const s of ra.segs) {
    for (const t of rb.segs) if (s.l === t.l && segSeg(s, t) < s.hw + t.hw + c - 1e-4) out.push([s.l, s, t]);
    for (const v of rb.vias) if (segSeg(s, dot(v)) < s.hw + v.r + c - 1e-4) out.push([s.l, s, dot(v)]);
  }
  for (const v of ra.vias) {
    for (const t of rb.segs) if (segSeg(t, dot(v)) < t.hw + v.r + c - 1e-4) out.push([t.l, t, dot(v)]);
    for (const w of rb.vias) if (hypot(v.x - w.x, v.y - w.y) < Math.max(v.r + w.r + c, v.hole / 2 + w.hole / 2 + 0.25) - 1e-4) { out.push([0, dot(v), dot(w)]); out.push([1, dot(v), dot(w)]); }
  }
  return out;
}

// ---- main loop ----
const order = job.nets.filter(n => pads.some(p => p.net === n.name)).sort((a, b) => (a.order ?? 5) - (b.order ?? 5));
let todo = order, pres = 1, failed = new Map(), t0 = Date.now(), round = 0;
for (; round < MAX_ROUNDS; round++) {
  for (const n of todo) failed.set(n.name, routeNet(n, pres));
  const bad = new Set();
  let total = 0;
  const list = order.map(n => n.name);
  for (let i = 0; i < list.length; i++) for (let j = 0; j < i; j++) {
    const c = conflicts(list[i], routes.get(list[i]), list[j], routes.get(list[j]));
    if (!c.length) continue;
    total += c.length; bad.add(list[i]); bad.add(list[j]);
    for (const [l, s, t] of c) {
      const x = (t.x1 + t.x2 + s.x1 + s.x2) / 4, y = (t.y1 + t.y2 + s.y1 + s.y2) / 4;
      for (const q of [s, t]) { const m = hypot(q.x2 - q.x1, q.y2 - q.y1) < 1.5; if (m) stampSeg(hist[l], q, 0.2, 0.4); }
      stampSeg(hist[l], { x1: x, y1: y, x2: x, y2: y }, 0.4, 0.5);
    }
  }
  if (process.env.VERBOSE) console.log(`round ${round + 1}: ${total} conflicts, ${bad.size} nets, ${[...failed.values()].reduce((a, b) => a + b, 0)} failed, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  if (!bad.size) break;
  if (Date.now() - t0 > 1000 * (job.seconds ?? 90)) break;
  // Rotate the order so the same net does not always win.
  todo = order.filter(n => bad.has(n.name));
  if (round % 2) todo = todo.reverse();
  pres = Math.min(pres * 1.35, 60);
}

// ---- clean up: straighten, then widen ----
function clearPath(m, l, a, b) {
  const dx = Math.sign(b[0] - a[0]), dy = Math.sign(b[1] - a[1]);
  let [x, y] = a;
  for (;;) {
    const i = id(x, y);
    if (m.hard[l][i] || m.soft[l][i] || m.extra[l][i] > 0.01) return false;
    if (x === b[0] && y === b[1]) return true;
    x += dx; y += dy;
  }
}
function straighten(net) {
  const m = maps(net, net.hw), r = routes.get(net.name), chains = [];
  for (const s of r.segs) {
    const last = chains.at(-1), a = [Math.round(s.x1 / G), Math.round(s.y1 / G)], b = [Math.round(s.x2 / G), Math.round(s.y2 / G)];
    if (last && last.l === s.l && last.pts.at(-1)[0] === a[0] && last.pts.at(-1)[1] === a[1]) last.pts.push(b);
    else chains.push({ l: s.l, pts: [a, b] });
  }
  // Points where another chain of the net ends must stay.
  const ends = new Set(chains.flatMap(c => [c.pts[0], c.pts.at(-1)]).map(p => p.join()));
  for (const c of r.keep ?? []) ends.add([c % NX, Math.floor(c / NX)].join());
  const out = [];
  for (const c of chains) {
    // Split to grid points, so a shortcut can start and end anywhere.
    let pts = [c.pts[0]];
    for (let k = 1; k < c.pts.length; k++) {
      const [x1, y1] = c.pts[k - 1], [x2, y2] = c.pts[k], n = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1));
      for (let q = 1; q <= n; q++) pts.push([x1 + (x2 - x1) * q / n, y1 + (y2 - y1) * q / n]);
    }
    const done = [pts[0]];
    let i = 0;
    while (i < pts.length - 1) {
      let stop = pts.length - 1;
      for (let k = i + 1; k < pts.length - 1; k++) if (ends.has(pts[k].join())) { stop = k; break; }
      let next = null;
      for (let j = stop; j > i + 1 && !next; j--) {
        const [ax, ay] = pts[i], [bx, by] = pts[j], dx = bx - ax, dy = by - ay, d = Math.min(Math.abs(dx), Math.abs(dy));
        const mid = [[ax + Math.sign(dx) * d, ay + Math.sign(dy) * d], [bx - Math.sign(dx) * d, by - Math.sign(dy) * d]];
        for (const k of mid) if (clearPath(m, c.l, pts[i], k) && clearPath(m, c.l, k, pts[j])) { next = [j, k]; break; }
      }
      if (next) { done.push(next[1], pts[next[0]]); i = next[0]; } else { done.push(pts[++i]); }
    }
    for (let k = 1; k < done.length; k++) {
      const [x1, y1] = done[k - 1], [x2, y2] = done[k];
      if (x1 === x2 && y1 === y2) continue;
      const p = out.at(-1);
      const ux = x2 - x1, uy = y2 - y1, vx = p ? p.x2 - p.x1 : 0, vy = p ? p.y2 - p.y1 : 0;
      if (p && p.chain === c && Math.abs(vx * uy - vy * ux) < 1e-9 && vx * ux + vy * uy > 0) { p.x2 = x2 * G; p.y2 = y2 * G; continue; }
      out.push({ l: c.l, x1: x1 * G, y1: y1 * G, x2: x2 * G, y2: y2 * G, hw: net.hw, chain: c });
    }
  }
  r.segs = out.map(({ chain, ...s }) => s);
}
function widen(net) {
  if (!net.wide) return;
  const r = routes.get(net.name), out = [];
  for (const s of r.segs) {                                      // 0.5 mm pieces, so only the tight part stays thin
    const len = hypot(s.x2 - s.x1, s.y2 - s.y1), n = Math.max(1, Math.round(len / 0.5));
    for (let k = 0; k < n; k++) out.push({ ...s, x1: s.x1 + (s.x2 - s.x1) * k / n, y1: s.y1 + (s.y2 - s.y1) * k / n, x2: s.x1 + (s.x2 - s.x1) * (k + 1) / n, y2: s.y1 + (s.y2 - s.y1) * (k + 1) / n });
  }
  for (const s of out) {
    let room = net.wide / 2;
    for (const p of pads) if (p.net !== net.name && p.layers.includes(s.l)) {
      const e = p.rect, sides = [[e[0], e[1], e[2], e[1]], [e[2], e[1], e[2], e[3]], [e[2], e[3], e[0], e[3]], [e[0], e[3], e[0], e[1]]];
      const d = Math.min(...sides.map(q => segSeg(s, { x1: q[0], y1: q[1], x2: q[2], y2: q[3] })));
      room = Math.min(room, d - clr(net.name, p.net));
    }
    for (const all of [fixed, routes]) for (const [o, item] of all) if (o !== net.name) {
      const c = clr(net.name, o);
      for (const t of item.segs) if (t.l === s.l) room = Math.min(room, segSeg(s, t) - t.hw - c);
      for (const v of item.vias) room = Math.min(room, segSeg(s, dot(v)) - v.r - c);
    }
    room = Math.min(room, Math.min(edgeDist(s.x1, s.y1), edgeDist(s.x2, s.y2)) - 0.3);
    s.hw = Math.max(net.hw, Math.floor(room * 20 - 1e-6) / 20);
  }
  r.segs = out;
}
const T1 = Date.now();
for (const n of order) {
  const before = routes.get(n.name).segs;
  straighten(n);
  if (order.some(o => o !== n && conflicts(n.name, routes.get(n.name), o.name, routes.get(o.name)).length)) routes.get(n.name).segs = before;
}
if (process.env.VERBOSE) console.log(`straightened in ${(Date.now() - T1) / 1000} s`);
for (const n of order) widen(n);

// ---- remove track ends that lead nowhere ----
function prune(net) {
  const r = routes.get(net.name), f = fixed.get(net.name), mine = pads.filter(p => p.net === net.name);
  for (let again = true; again;) {
    again = false;
    const all = [...r.segs, ...f.segs], vias = [...r.vias, ...f.vias];
    r.segs = r.segs.filter(s => {
      const held = (x, y) => vias.some(v => hypot(v.x - x, v.y - y) < v.r) || mine.some(p => p.layers.includes(s.l) && distRect(x, y, p.rect) < EPS)
        || all.some(t => t !== s && t.l === s.l && distSeg(x, y, t) < t.hw);
      const ok = held(s.x1, s.y1) && held(s.x2, s.y2);
      if (!ok) { again = true; all.splice(all.indexOf(s), 1); }
      return ok;
    });
  }
}
for (const n of order) prune(n);

// ---- extra vias of the plane net: next to power parts, then on a coarse grid ----
if (job.stitch) {
  const net = nets.get(job.stitch.net), r = routes.get(net.name), hw = 0.15, m = maps(net, hw), short = [];
  for (const l of [0, 1]) for (let i = 0; i < N; i++) if (m.soft[l][i] || m.extra[l][i]) m.hard[l][i] = 1;
  for (let i = 0; i < N; i++) if (m.vsoft[i] || m.extra[0][i] || m.extra[1][i]) m.vhard[i] = 1;
  const put = (x, y) => { r.vias.push({ x, y, r: VR, hole: job.via.hole }); stampSeg(m.vhard, { x1: x, y1: y, x2: x, y2: y }, 0.7, 1); };
  for (const v of [...r.vias]) stampSeg(m.vhard, dot0(v), 0.7, 1);
  for (const [name, count] of job.stitch.pads) for (const p of pads.filter(q => `${q.ref}.${q.number}` === name)) for (let k = 0; k < count; k++) {
    const path = search({ ...net, prefer: 0, viaCost: 0.1 }, m, terminalCells(p, m), (l, c, prev) => prev !== -1 && prev % N === c, null, 1);
    const out = path && toRoute(path, hw), len = out ? out.segs.reduce((a, s) => a + hypot(s.x2 - s.x1, s.y2 - s.y1), 0) : 99;
    if (len > 4) { short.push(name); break; }
    r.segs.push(...out.segs);
    put(out.vias[0].x, out.vias[0].y);
  }
  let added = 0;
  const step = job.stitch.grid;
  for (let y = step / 2; y < job.height; y += step) for (let x = step / 2; x < job.width; x += step) {
    let best = null;
    cells(x, y, x, y, step / 2 - 0.5, (i, a, b) => {
      const d = hypot(a - x, b - y);
      if (!m.vhard[i] && !m.hard[0][i] && !m.hard[1][i] && (!best || d < best[0])) best = [d, a, b];
    });
    if (best) { put(best[1], best[2]); added++; }
  }
  console.log(`stitching: ${r.vias.length} ${net.name} vias, ${added} on the grid${short.length ? "; no room for all at " + short.join(", ") : ""}`);
}

let left = 0;
const names = order.map(n => n.name), report = [];
for (let i = 0; i < names.length; i++) for (let j = 0; j < i; j++) {
  const c = conflicts(names[i], routes.get(names[i]), names[j], routes.get(names[j]));
  left += c.length;
  if (c.length) report.push(`${names[i]} x ${names[j]}: ${c.length} near ${c[0][1].x1.toFixed(1)}, ${c[0][1].y1.toFixed(1)}`);
}
const open = [...failed].filter(([, f]) => f);
fs.writeFileSync(process.argv[3], JSON.stringify({ routes: Object.fromEntries(routes) }));
console.log(`router: ${round + 1} rounds, ${((Date.now() - t0) / 1000).toFixed(1)} s, ${left} conflicts, open: ${open.length ? open.map(o => o.join(" ")).join(", ") : "none"}`);
for (const line of report.slice(0, 20)) console.log("  " + line);
process.exit(left || open.length ? 1 : 0);
