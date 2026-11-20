"""Transient check of the netlist spice/howland_1ch.cir (same one-pole op-amp model), without SPICE.

Steps the command 1.65 V -> 3.3 V -> 0 V -> 1.65 V and reports the settled current and the
peak right after the first step, for two values of the compensation capacitor across R4.
Usage: python3 transient_check.py
"""
import numpy as np
from scipy.integrate import solve_ivp

R1 = R3 = 66.3e3; R4 = 10.1e3; R2 = 10e3; RS = 100; RO = 10; CCAB = 100e-12
RSER = 500; RP = 4.7e3; CP = 100e-9; GM = 1e-3; RG = 1e9; CG = 15.9e-12; VREF = 1.65


def cmd(t):
    return np.interp(t, [0, 1e-3, 1.01e-3, 3e-3, 3.01e-3, 5e-3, 5.01e-3, 6e-3], [1.65, 1.65, 3.3, 3.3, 0, 0, 1.65, 1.65])


def run(C4):
    def f(t, y):
        vn1, vl, va, vc4 = y
        o1 = min(max(vn1, -17.7), 17.7)            # internal node clipped at the rails
        p = (cmd(t) * R2 + vl * R1) / (R1 + R2)
        # KCL at the output node, with n = out + vc4 (vc4 = voltage across C4):
        # (o1-out)/RO + (VREF-out-vc4)/R3 + (vl-out)/RS = 0  -> linear in out
        out = (o1 / RO + (VREF - vc4) / R3 + vl / RS) / (1 / RO + 1 / R3 + 1 / RS)
        n = out + vc4
        iC4 = -(VREF - n) / R3 - (out - n) / R4
        dvc4 = -iC4 / C4 if C4 > 0 else 0.0
        dl = ((out - vl) / RS + (p - vl) / R2 - (vl - va) / RSER) / CCAB
        da = ((vl - va) / RSER - va / RP) / CP
        dn1 = (GM * (p - n) - vn1 / RG) / CG
        return [dn1, dl, da, dvc4]
    # C4 = 0 would make the N node algebraic: a tiny C4 (1 pF) approximates it
    sol = solve_ivp(f, [0, 6e-3], [0, 0, 0, 0], method="LSODA", max_step=2e-7, rtol=1e-7, atol=1e-10)
    I = (sol.y[1] - sol.y[2]) / RSER
    return sol.t, I


for C4 in [1e-12, 100e-12]:
    t, I = run(C4)
    def avg(a, b): m = (t > a) & (t < b); return I[m].mean() * 1e3
    m = (t > 1e-3) & (t < 1.5e-3)
    print(f"C4={C4*1e12:.0f}pF  I+={avg(2e-3, 2.9e-3):.3f} mA  I-={avg(4e-3, 4.9e-3):.3f} mA  peak after step={I[m].max()*1e3:.3f} mA")
