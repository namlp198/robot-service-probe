#!/usr/bin/env python3
"""Design calculations for robot-service-probe (board A).

Inputs are datasheet values; sources are listed in docs/parts.md.
Run: python checks/calc.py     Exit code 1 if any requirement check fails.
"""
import math
import sys

fails = []


def check(name, ok, detail):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    if not ok:
        fails.append(name)


print("1. 5 V buck, LM5164")
VOUT, IOUT, L = 5.0, 1.0, 33e-6
RON_K, TON_MIN = 31.6, 50e-9            # kohm, datasheet 6.3.5
fsw = VOUT * 2500 / RON_K * 1e3         # eq. 12
RHS, RLS, HOT = 0.725, 0.33, 1.5        # ohm typ; HOT = assumed rise with temperature
DCR, TSW, IQ, RTH = 0.145 * 1.2, 20e-9, 600e-6, 43.4   # TSW is an assumption
ILIM_MIN, ILIM_MAX, ISAT = 1.25, 1.75, 2.0
R_FUSE, R_PFET, N_PFET = 0.116, 0.205, 2
print(f"  fsw = {fsw/1e3:.0f} kHz, L = {L*1e6:.0f} uH")
print("  VIN  load  tON(ns)  dIL(A)  Ipk(A)  Iin(A)  P_IC(W)  P_L(W)  eff(%)  dT_IC(C)")
for vin in (9, 12, 24, 48, 60):
    for i in (0.5, IOUT):
        d = VOUT / vin
        ton = RON_K / (vin * 2.5) * 1e-6                     # eq. 11
        di = VOUT / (fsw * L) * (1 - d)                      # eq. 18
        ipk = i + di / 2
        irms2 = i * i + di * di / 12
        pic = irms2 * (d * RHS + (1 - d) * RLS) * HOT + 0.5 * vin * i * TSW * 2 * fsw + vin * IQ
        pl = irms2 * DCR
        pin = VOUT * i + pic + pl
        iin = pin / vin
        pin += iin * iin * (R_FUSE + N_PFET * R_PFET)
        print(f"  {vin:3d}  {i:4.1f}  {ton*1e9:7.0f}  {di:6.3f}  {ipk:6.2f}  {iin:6.3f}  {pic:7.2f}"
              f"  {pl:6.2f}  {100*VOUT*i/pin:6.1f}  {pic*RTH:8.0f}")
        if i == IOUT:
            check(f"tON at {vin} V", ton > TON_MIN, f"{ton*1e9:.0f} ns > {TON_MIN*1e9:.0f} ns")
            check(f"peak current at {vin} V", ipk < ILIM_MIN, f"{ipk:.2f} A < {ILIM_MIN} A (min limit)")
        if vin == 9 and i == IOUT:
            iin9 = iin
check("inductor saturation", ISAT > ILIM_MAX, f"{ISAT} A typ > {ILIM_MAX} A max limit")
check("fuse 1.5 A, 75 % derating", iin9 < 1.5 * 0.75, f"{iin9:.2f} A < {1.5*0.75:.2f} A at 9 V")
RU1, RU2 = 432, 100
print(f"  UVLO on {1.5*(1+RU1/RU2):.2f} V, off {1.4*(1+RU1/RU2):.2f} V")
check("UVLO below 9 V", 1.55 * (1 + RU1 / RU2) < 9, f"worst case on {1.55*(1+RU1/RU2):.2f} V")

print("2. 3.3 V rail, AP63203")
loads = {"ESP32-S3 Wi-Fi TX peak": 0.355, "PSRAM, flash, margin": 0.10, "TCAN3413 dominant max": 0.060,
         "MCP2518FD max": 0.020, "LEDs, pull-ups, logic": 0.030}
tot = sum(loads.values())
for k, v in loads.items():
    print(f"  {k:28s} {v*1e3:4.0f} mA")
print(f"  total peak {tot*1e3:.0f} mA")
check("3.3 V load within 1 A", tot < 1.0, f"{tot:.2f} A")
i5 = 1.0 * 3.3 / (5 * 0.88)
check("5 V current with 1 A on 3.3 V", i5 < IOUT, f"{i5:.2f} A < {IOUT} A (88 % efficiency assumed)")
di3 = 3.3 * (1 - 3.3 / 5) / (3.9e-6 * 1.1e6)
print(f"  ripple current {di3:.2f} A at 3.9 uH, 1.1 MHz")

print("3. VIN clamp, SMCJ60CA (bidirectional)")
VBRMIN, VBRMAX, VC, IPP = 66.7, 73.7, 96.8, 15.5
TC = 0.001                               # /K, typical for a 60 V avalanche TVS (assumption)
cold = VBRMIN * (1 - TC * 65)
hot = VBRMAX * (1 + TC * 45)
rd = (VC - VBRMAX) / IPP
check("no conduction at 60 V, -40 C", cold > 60, f"VBR min {cold:.1f} V")
check("clamp below 100 V at rated Ipp, 25 C", VC < 100, f"{VC} V at {IPP} A (margin {100-VC:.1f} V)")
i90 = (90 - hot) / rd
print(f"  Rdyn {rd:.2f} ohm; hot (70 C) VBR max {hot:.1f} V; 90 V reached at {i90:.1f} A; "
      f"100 V reached at {(100-hot)/rd:.1f} A")

print("4. Inrush")
C = 10e-6 + 4 * 2.2e-6 * 0.45            # bulk + 4 ceramics, 45 % left at 48 V (assumption)
E = 0.5 * C * 48 ** 2
i2t = E / (R_FUSE + 0.1)
print(f"  C = {C*1e6:.1f} uF, E = {E*1e3:.1f} mJ at 48 V; without soft start I2t <= {i2t:.3f} A2s")
check("fuse survives unlimited inrush", i2t < 0.22 * 3.65, f"{i2t:.3f} < 22 % of 3.65 A2s")
print(f"  soft start for 0.5 A: dV/dt = {0.5/C/1e3:.0f} V/ms, {48/(0.5/C)*1e3:.1f} ms at 48 V")

print("5. Bus switch enable, TPS3808G30 on VTREF, TLV803EA29 on 3V3")
VIT, ACC, HYS = 2.79, 0.015, 0.03
fall_min, fall_max = VIT * (1 - ACC), VIT * (1 + ACC)
rise_max = fall_max + VIT * HYS
check("disconnects at or above 2.7 V", fall_min >= 2.7, f"falling threshold {fall_min:.3f}-{fall_max:.3f} V")
check("connected at 3.0 V", rise_max <= 3.0, f"rising threshold max {rise_max:.3f} V")
check("release delay covers ESP32 power-up glitch", 180 > 10, "180 ms min vs 60 us glitch")

print("6. CAN FD timing and clock tolerance")


def tol(nbt, ps1n, ps2n, sjwn, dbt, ps2d, sjwd):
    """Oscillator tolerance limits, both prescalers equal."""
    return min(sjwn / (20 * nbt), min(ps1n, ps2n) / (2 * (13 * nbt - ps2n)), sjwd / (20 * dbt),
               min(ps1n, ps2n) / (2 * (6 * dbt - ps2d + 7 * nbt)),
               sjwd / (2 * (2 * nbt - ps2n + ps2d + 4 * dbt)))


for nm, f, s1n, s2n, s1d, s2d in (("FDCAN2 50 MHz", 50e6, 79, 20, 19, 5), ("MCP2518FD 40 MHz", 40e6, 63, 16, 15, 4)):
    nbt, dbt = 1 + s1n + s2n, 1 + s1d + s2d
    rn, rd_, spn, spd = f / nbt, f / dbt, (1 + s1n) / nbt, (1 + s1d) / dbt
    t = tol(nbt, s1n, s2n, s2n, dbt, s2d, s2d)
    check(nm, rn == 500e3 and rd_ == 2e6 and abs(spn - .8) < 1e-9 and abs(spd - .8) < 1e-9,
          f"{rn/1e3:.0f} kbit/s, {rd_/1e6:.0f} Mbit/s, sample {spn:.0%}/{spd:.0%}, clock tolerance +/-{t:.2%}")
hsi = 0.3 / 64 + 0.01
check("HSI is not accurate enough (expected)", hsi > t, f"HSI +/-{hsi:.2%} at -20..105 C > +/-{t:.2%}")
check("crystal 20 ppm + 30 ppm drift", 50e-6 < t, "0.005 %")
print(f"  TDC: loop delay max 180 ns vs data sample point {0.8/2e6*1e9:.0f} ns; TDCO = 20 (50 MHz), 16 (40 MHz)")
print(f"  SPI: 0.85*(40/2) = {0.85*20:.0f} MHz max; use 16 MHz (80 MHz / 5)")
words = 1 + 1 * 4 + 8 * 4
print(f"  FDCAN1 message RAM in use: {words} of 2560 words")

print("7. Soft start, Q2 = IRFR5410, C1 = 1 uF gate-source, C2 = 22 nF gate-drain, R1 = 100 kohm")
R1, C1, C2, VTH_MIN, VTH_MAX = 100e3, 1e-6, 22e-9, 2.0, 4.0
COUT_IN = 10e-6 + 4 * 2.2e-6 + 0.1e-6   # no DC bias loss at the start: worst case for current


def soft_start(vin, vth, c1=C1, dt=1e-6):
    """Step VIN from 0 to vin. Return the peak current, peak power, on time and pulse length."""
    gm = 8.0                             # A/V near threshold; the result hardly depends on it
    step = vin * C2 / (C1 + C2)          # capacitive divider while the output is still at 0 V
    vgs, vout, t, ipk, ppk, t0, t1 = step, 0.0, 0.0, 0.0, 0.0, None, 0.0
    while vout < 0.98 * vin and t < 0.2:
        i = max(0.0, gm * (vgs - vth))
        dvout = i / COUT_IN
        zener = 0.0 if vgs < 12 else 1.0
        # Gate node: R1 pulls it down, C2 pushes it up while the output rises.
        dvgs = 0.0 if zener else ((vin - vgs) / R1 - C2 * dvout) / (c1 + C2)
        vgs, vout, t = vgs + dvgs * dt, vout + dvout * dt, t + dt
        if i > 0.01:
            t0 = t if t0 is None else t0
            t1 = t
        ipk, ppk = max(ipk, i), max(ppk, i * (vin - vout))
    return step, ipk, ppk, t, (t1 - (t0 or 0))


for vin in (9, 24, 48, 60):
    for vth in (VTH_MIN, VTH_MAX):
        step, ipk, ppk, ton, width = soft_start(vin, vth)
        print(f"  VIN {vin:2d} V, VGS(th) {vth:.0f} V: gate step {step:.2f} V, inrush {ipk:.2f} A, "
              f"peak {ppk:.0f} W for {width*1e3:.1f} ms, output up after {ton*1e3:.0f} ms")
        if vin == 60:
            check(f"60 V hot plug keeps Q2 off, VGS(th) {vth:.0f} V", step < VTH_MIN, f"{step:.2f} V < {VTH_MIN} V")
        check(f"inrush at {vin} V", ipk < 0.6, f"{ipk:.2f} A < 0.6 A")
        # Datasheet figure 8, read from the plot: about 2 A at 48 V for a 10 ms pulse, 25 C case.
        check(f"SOA at {vin} V", ppk < 0.5 * 2 * 48 and width < 10e-3, f"{ppk:.0f} W < 48 W (half of the curve)")
# After unplugging, Q2 stays on and VIN_P holds its gate, so the limiter re-arms only when VIN_P is low.
# Below the UVLO level the buck is off: R1 in parallel with R2 + R3 is the only load. Capacitors at +20 %.
r_hold = 1 / (1 / R1 + 1 / ((RU1 + RU2) * 1e3))
c_hold = 1.2 * (COUT_IN + C1)
v_off = 1.4 * (1 + RU1 / RU2)
left = {t: v_off * math.exp(-t / (r_hold * c_hold)) for t in (2, 5)}
print(f"  Re-plug: VGS still {left[2]:.1f} V after 2 s, {left[5]:.1f} V after 5 s; "
      f"{VTH_MIN:.0f} V reached after {r_hold * c_hold * math.log(v_off / VTH_MIN):.1f} s")
check("limiter ready again after 5 s", left[5] < 0.5 * VTH_MIN, f"{left[5]:.2f} V < {0.5 * VTH_MIN:.0f} V")
print(f"  Steady VGS: {min(12.7, 9):.0f} V at 9 V, 12.7 V max from 13 V up (limit 20 V)")

print("8. USB hot plug, 5.25 V source, 1 m cable")
for lc in (0.5e-6, 1.0e-6, 2.0e-6):
    peak = {}
    for name, rd in (("without R10", 0.03), ("with R10", 1.0)):
        il = v1 = v2 = pk = 0.0
        dt = 1e-9
        for _ in range(40000):           # C16 keeps 6 uF at 5 V bias (assumption); C15 = 0.1 uF
            idamp = (v1 - v2) / rd
            il += (5.25 - 0.15 * il - v1) / lc * dt
            v1 += (il - idamp) / 0.1e-6 * dt
            v2 += idamp / 6e-6 * dt
            pk = max(pk, v1)
        peak[name] = pk
    print(f"  L = {lc*1e6:.1f} uH: peak {peak['without R10']:.2f} V without R10, {peak['with R10']:.2f} V with R10")
    if lc <= 1e-6:
        check(f"VBUS peak at {lc*1e6:.1f} uH", peak["with R10"] < 6.0, f"{peak['with R10']:.2f} V < 6 V (TPS2116)")

print("9. LM5164 feedback and ripple network")
RFB1, RFB2, RA, CA, CB = 158e3, 49.9e3, 100e3, 3.3e-9, 100e-12
lo, hi = 1.181 * (1 + RFB1 / RFB2 * 0.98), 1.218 * (1 + RFB1 / RFB2 * 1.02)
check("5 V output range, 1 % resistors", lo > 4.8 and hi < 5.5, f"{lo:.2f}-{hi:.2f} V")
par = RFB1 * RFB2 / (RFB1 + RFB2)
check("CA large enough", CA >= 10 / (fsw * par), f"3.3 nF >= {10/(fsw*par)*1e9:.2f} nF")
for vin in (9, 24, 48):
    ton = RON_K / (vin * 2.5) * 1e-6
    rip = (vin - VOUT) * ton / (RA * CA)
    check(f"FB ripple at {vin} V", rip >= 12e-3, f"{rip*1e3:.0f} mV >= 12 mV")
print(f"  CB gives {3*RFB1*CB*1e6:.0f} us settling")

print("10. 40 MHz crystal, X322540MMB4SI, MCP2518FD oscillator")
W, GM = 2 * 3.14159265 * 40e6, 2040e-6
CLOAD, CSTRAY = 15e-12, 2.5e-12          # stray per pin is an assumption
print(f"  load {(CLOAD+CSTRAY)/2*1e12:.1f} pF with 15 pF + 2.5 pF stray (specified 10 pF)")
for name, esr, c0 in (("worst case", 40, 3e-12), ("typical (assumed)", 20, 1.5e-12)):
    need = 4 * esr * W * W * (c0 + (CLOAD + CSTRAY) / 2) ** 2
    print(f"  {name}: ESR {esr} ohm, C0 {c0*1e12:.1f} pF: gain margin {GM/need:.1f}")
    check(f"oscillation condition, {name}", GM > need, f"gm {GM*1e6:.0f} > {need*1e6:.0f} uA/V")
print("  Usual target is 5; test start-up on the first boards (docs/parts.md)")

print("11. Enable logic levels")
vol = 3.3 * 470 / (10e3 + 470)
check("EN low level through R12", vol < 0.25 * 3.3, f"{vol:.2f} V < {0.25*3.3:.2f} V")
check("BUS_EN pull-up current below TPS3808 VPOR limit", 1.3 / 100e3 < 15e-6, f"{1.3/100e3*1e6:.0f} uA < 15 uA")
check("BSS138 fully on", 3.3 > 1.6 * 1.5, "gate 3.3 V, VGS(th) max 1.6 V")
print(f"  C26, R11: EN time constant {10e3*1e-6*1e3:.0f} ms after the 200 ms of U7")

print("RESULT:", "FAIL " + ", ".join(fails) if fails else "all checks pass")
sys.exit(bool(fails))
