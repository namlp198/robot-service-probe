// Resistance of power paths from the copper of all four layers. Called by check_routing.py.
// The copper of a net becomes a resistor grid (0.2 or 0.4 mm); vias are 0.3 mm holes with 20 um plating.
// Prints resistance, voltage drop and the largest via current. Exit code = number of failed paths.
import fs from "node:fs";
const RHO = 1.9e-5, THICK = [0.035, 0.0152, 0.0152, 0.035], DEPTH = [0, 0.228, 1.308, 1.534];   // ohm mm at 45 C; mm
let bad = 0;
for (const p of JSON.parse(fs.readFileSync(process.argv[2], "utf8"))) {
  const G = p.net === "GND" ? 0.4 : 0.2;                                      // coarser for the large GND planes
  const X0 = 50, Y0 = 50, NX = Math.round(80 / G) + 1, NY = Math.round(45 / G) + 1, N = NX * NY, on = new Uint8Array(4 * N);
  const xy = (x, y) => [Math.round((x - X0) / G), Math.round((y - Y0) / G)];
  p.layers.forEach((layer, l) => {
    for (const rings of layer.polys) for (let y = 0; y < NY; y++) {           // even-odd scan line
      const Y = Y0 + y * G + 1e-5, cuts = [];
      for (const r of rings) for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > Y) !== (r[j][1] > Y)) cuts.push(r[i][0] + (Y - r[i][1]) * (r[j][0] - r[i][0]) / (r[j][1] - r[i][1]));
      cuts.sort((a, b) => a - b);
      for (let k = 0; k + 1 < cuts.length; k += 2) for (let x = Math.max(0, Math.ceil((cuts[k] - X0) / G)); x <= Math.min(NX - 1, Math.floor((cuts[k + 1] - X0) / G)); x++) on[l * N + y * NX + x] = 1;
    }
    for (const [x1, y1, x2, y2, w] of layer.segs) {
      const n = Math.ceil(Math.hypot(x2 - x1, y2 - y1) / 0.1) + 1;
      let last = null;
      for (let k = 0; k <= n; k++) {
        const cx = x1 + (x2 - x1) * k / n, cy = y1 + (y2 - y1) * k / n, h = Math.max(0, w / 2 - G / 2), [a, b] = xy(cx - h, cy - h), [c, d] = xy(cx + h, cy + h);
        for (let y = b; y <= d; y++) for (let x = a; x <= c; x++) if (x >= 0 && y >= 0 && x < NX && y < NY) on[l * N + y * NX + x] = 1;
        if (last && last[0] !== a && last[1] !== b) on[l * N + last[1] * NX + a] = 1;       // keep diagonal steps joined
        last = [a, b];
      }
    }
  });
  const fixed = new Map();                                                     // pads are solid metal
  const edges = [];
  for (const pad of p.pads) for (const l of pad.layers) { const [a, b] = xy(pad.rect[0], pad.rect[1]), [c, d] = xy(pad.rect[2], pad.rect[3]); for (let y = b; y <= d; y++) for (let x = a; x <= c; x++) if (x >= 0 && y >= 0 && x < NX && y < NY) { const i = l * N + y * NX + x; on[i] = 1; if (pad.name === p.a) fixed.set(i, 1); if (pad.name === p.b) fixed.set(i, 0); } }
  for (let l = 0; l < 4; l++) for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) {
    const i = l * N + y * NX + x;
    if (!on[i]) continue;
    if (x + 1 < NX && on[i + 1]) edges.push([i, i + 1, THICK[l] / RHO, 0]);
    if (y + 1 < NY && on[i + NX]) edges.push([i, i + NX, THICK[l] / RHO, 0]);
  }
  const barrels = [...p.vias, ...p.pads.filter(q => q.hole).map(q => [(q.rect[0] + q.rect[2]) / 2, (q.rect[1] + q.rect[3]) / 2, 0.3])];
  for (const [vx, vy, d] of barrels) {
    const [x, y] = xy(vx, vy), hits = [0, 1, 2, 3].filter(l => on[l * N + y * NX + x]);
    for (let k = 0; k + 1 < hits.length; k++) edges.push([hits[k] * N + y * NX + x, hits[k + 1] * N + y * NX + x, Math.PI * d * 0.02 / (RHO * (DEPTH[hits[k + 1]] - DEPTH[hits[k]])), 1]);
  }
  // Keep only cells connected to pad a, then conjugate gradient with a diagonal preconditioner.
  const adj = new Map(); for (const e of edges) for (const [s, t] of [[e[0], e[1]], [e[1], e[0]]]) (adj.get(s) ?? adj.set(s, []).get(s)).push([t, e[2]]);
  const index = new Map(), stack = [...fixed.keys()].filter(i => fixed.get(i) === 1); stack.forEach(i => index.set(i, index.size));
  while (stack.length) for (const [t] of adj.get(stack.pop()) ?? []) if (!index.has(t)) { index.set(t, index.size); stack.push(t); }
  const reached = [...fixed.keys()].some(i => fixed.get(i) === 0 && index.has(i)), n = index.size;
  if (!reached) { bad++; console.log(`[FAIL] ${p.net}: no copper from ${p.a} to ${p.b}`); continue; }
  const es = edges.filter(e => index.has(e[0])).map(e => [index.get(e[0]), index.get(e[1]), e[2], e[3]]), v = new Float64Array(n), fx = new Uint8Array(n), D = new Float64Array(n);
  const A = Int32Array.from(es, e => e[0]), B = Int32Array.from(es, e => e[1]), C = Float64Array.from(es, e => e[2]);
  for (const [i, val] of fixed) if (index.has(i)) { fx[index.get(i)] = 1; v[index.get(i)] = val; }
  for (let k = 0; k < C.length; k++) { D[A[k]] += C[k]; D[B[k]] += C[k]; }
  const mul = (x, out) => { out.fill(0); for (let k = 0; k < C.length; k++) { const f = C[k] * (x[A[k]] - x[B[k]]); out[A[k]] += f; out[B[k]] -= f; } for (let i = 0; i < n; i++) if (fx[i]) out[i] = 0; };
  const r = new Float64Array(n), q = new Float64Array(n), d = new Float64Array(n); mul(v, r);
  let rz = 0; for (let i = 0; i < n; i++) { r[i] = fx[i] ? 0 : -r[i]; d[i] = r[i] / D[i]; rz += r[i] * d[i]; }
  const start = rz;
  for (let k = 0; k < 4000 && rz > 1e-12 * start; k++) {
    mul(d, q); let dq = 0; for (let i = 0; i < n; i++) dq += d[i] * q[i];
    const a = rz / dq; let z = 0; for (let i = 0; i < n; i++) { v[i] += a * d[i]; r[i] -= a * q[i]; z += r[i] * r[i] / D[i]; }
    for (let i = 0; i < n; i++) d[i] = r[i] / D[i] + z / rz * d[i]; rz = z;
  }
  let I = 0, via = 0; const isA = i => fx[i] && v[i] === 1;
  for (let k = 0; k < C.length; k++) { const f = C[k] * (v[A[k]] - v[B[k]]); if (isA(A[k]) !== isA(B[k])) I += Math.abs(f); if (es[k][3]) via = Math.max(via, Math.abs(f)); }
  const mohm = 1000 / I, peak = via / I * p.amps, ok = mohm <= p.limit && peak <= 1;
  bad += !ok;
  console.log(`[${ok ? "PASS" : "FAIL"}] ${p.net} ${p.a} to ${p.b}: ${mohm.toFixed(1)} mohm (limit ${p.limit}), ${(mohm * p.amps).toFixed(1)} mV at ${p.amps} A, busiest via ${peak.toFixed(2)} A (limit 1)`);
}
process.exit(bad);
