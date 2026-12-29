// Differential impedance of a coplanar microstrip pair with a 2D field solver.
// Usage: node checks/impedance.mjs            Exit code 1 when a pair is outside its limit.
// Finite differences on half of the pair (odd mode), solder mask included, outer copper pour at GND.
// Stackup: JLC04161H-7628 (docs/layout.md). Grid 0.0175 mm; accuracy is about 3 %.
const H = 0.2104, ER = 4.4, T = 0.035, MASK = 0.015, ER_MASK = 3.8, STEP = 0.0175;

function capacitance(w, s, gap, er, erMask) {
  const nx = Math.round((s / 2 + w + gap + 1.2) / STEP), nyD = Math.round(H / STEP), ny = nyD + Math.round(1.6 / STEP);
  const t = Math.round(T / STEP), m = Math.max(1, Math.round(MASK / STEP));
  const x1 = Math.round(s / 2 / STEP), x2 = Math.round((s / 2 + w) / STEP), x3 = Math.round((s / 2 + w + gap) / STEP);
  const N = (nx + 1) * (ny + 1), v = new Float64Array(N), fixed = new Uint8Array(N), at = (x, y) => y * (nx + 1) + x;
  for (let y = 0; y <= ny; y++) for (let x = 0; x <= nx; x++) {
    const i = at(x, y);
    if (y === 0 || y === ny || x === 0 || x === nx) fixed[i] = 1;               // GND plane, far box, odd symmetry
    if (y >= nyD && y <= nyD + t) {
      if (x >= x1 && x <= x2) { fixed[i] = 1; v[i] = 1; }
      if (x >= x3) fixed[i] = 1;
    }
  }
  // Permittivity of the cell with lower left corner x, y.
  const eps = (x, y) => y < nyD ? er : (y < nyD + m || (y < nyD + t + m && x >= x1 - m && x < x2 + m)) ? erMask : 1;
  const cw = new Float64Array(N), cn = new Float64Array(N);
  for (let y = 1; y < ny; y++) for (let x = 0; x < nx; x++) cw[at(x, y)] = (eps(x, y) + eps(x, y - 1)) / 2;
  for (let y = 0; y < ny; y++) for (let x = 1; x < nx; x++) cn[at(x, y)] = (eps(x, y) + eps(x - 1, y)) / 2;
  const W = nx + 1;
  for (let k = 0; k < 6000; k++) {
    let worst = 0;
    for (let y = 1; y < ny; y++) for (let x = 1; x < nx; x++) {
      const i = y * W + x;
      if (fixed[i]) continue;
      const a = cw[i - 1], b = cw[i], c = cn[i - W], d = cn[i];
      const e = (a * v[i - 1] + b * v[i + 1] + c * v[i - W] + d * v[i + W]) / (a + b + c + d) - v[i];
      v[i] += 1.93 * e;
      if (Math.abs(e) > worst) worst = Math.abs(e);
    }
    if (worst < 1e-6) break;
  }
  let q = 0;                                                                     // energy = C V^2 / 2
  for (let y = 1; y < ny; y++) for (let x = 0; x < nx; x++) q += cw[at(x, y)] * (v[at(x + 1, y)] - v[at(x, y)]) ** 2;
  for (let y = 0; y < ny; y++) for (let x = 1; x < nx; x++) q += cn[at(x, y)] * (v[at(x, y + 1)] - v[at(x, y)]) ** 2;
  return q * 8.8542e-12;
}
export function zdiff(w, s, gap) {
  const c = capacitance(w, s, gap, ER, ER_MASK), c0 = capacitance(w, s, gap, 1, 1);
  return 2 / (2.99792458e8 * Math.sqrt(c * c0));
}
const PAIRS = [["USB_DP / USB_DN", 90, 0.10, 0.25, 0.20, 0.20], ["CANH / CANL", 120, 0.15, 0.25, 1.65, 0.25]];
if (process.argv[2] === "sweep") {
  for (const w of [0.2, 0.225, 0.25, 0.275, 0.3]) console.log(w, [0.15, 0.2, 0.25, 0.3].map(s => `s${s}: ${zdiff(w, s, 0.2).toFixed(1)}`).join("  "));
  for (const w of [0.15, 0.2]) console.log("CAN", w, [0.4, 0.8, 1.5].map(s => `s${s}: ${zdiff(w, s, 0.25).toFixed(1)}`).join("  "));
} else {
  let bad = 0;
  for (const [name, target, tol, w, s, gap] of PAIRS) {
    const z = zdiff(w, s, gap), ok = Math.abs(z / target - 1) <= tol;
    bad += !ok;
    console.log(`[${ok ? "PASS" : "FAIL"}] ${name}: width ${w}, space ${s}, GND gap ${gap} mm: ${z.toFixed(1)} ohm (target ${target} +/-${tol * 100} %)`);
  }
  process.exit(bad ? 1 : 0);
}
