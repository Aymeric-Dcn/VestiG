"""Quick numeric cross-check of relay_drive.cir (no SPICE needed).
Coil = L + 500R, Q1 = 5 ohm switch, D5 = 0.7 V clamp, contact = hysteresis on coil current."""
import numpy as np
R, RON, VD, V = 500.0, 5.0, 0.7, 5.0
I_ON, I_OFF = 7e-3, 1.5e-3
for L in (1e-3, 5e-3, 20e-3):
    dt, t, i, closed = 1e-7, 0.0, 0.0, False
    ev, vpk = {}, 0.0
    while t < 11e-3:
        drive = (1e-3 <= t < 5e-3) or (t >= 6e-3)
        estop = t < 8e-3
        if drive and estop:            # coil energised
            di = (V - i * (R + RON)) / L
            vd = i * RON
        else:                           # freewheel through D5
            di = (-VD - i * R) / L if i > 0 else 0.0
            vd = V + VD if (estop and i > 0) else (VD if i > 0 else (V if estop else 0))
        i = max(i + di * dt, 0.0); t += dt
        if 5e-3 < t < 5.5e-3: vpk = max(vpk, vd)
        if not closed and i > I_ON: closed = True; ev.setdefault("close", t)
        if closed and i < I_OFF:
            closed = False
            ev["open1" if "open1" not in ev else "open2"] = t
        if abs(t - 4.9e-3) < dt / 2: ev["i_on"] = i
    print(f"L={L*1e3:4.0f} mH  I_coil={ev['i_on']*1e3:5.2f} mA  "
          f"close {1e6*(ev['close']-1e-3):6.1f} us after DRIVE  "
          f"open {1e6*(ev['open1']-5e-3):5.1f} us after DRIVE off  "
          f"open {1e6*(ev['open2']-8e-3):5.1f} us after E-STOP  Vd_peak={vpk:.2f} V")
