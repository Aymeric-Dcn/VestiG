# OPA2192 — what the datasheet says and what it changes for VestiG

Source: TI OPAx192 datasheet, rev. E — https://www.ti.com/lit/ds/symlink/opa192.pdf

The OPA2192 is the op-amp planned for the PCB (phase 4). The breadboard bench uses the OPA2277PA (DIP-8).

| Parameter (VS = ±18 V, 25 °C) | Datasheet | Consequence for the project |
| --- | --- | --- |
| Absolute maximum supply | ±20 V | ±18 V leaves 2 V of margin. Check the no-load voltage of the TMA 0515D (unregulated, it rises at light load). |
| Open-loop gain | 134 dB typ., 120 dB min. at 2 kΩ | Simulation redone at 120 dB: no visible change in accuracy. |
| Output swing | 500 mV from the rails typ. at 2 kΩ, 110 mV at 10 kΩ | 0.5 V margin used in the simulation: max load 6.9 kΩ at ±18 V, 5.7 kΩ at ±15 V. |
| Short-circuit current | ±65 mA | If the op-amp fails, the current is only limited by Rs and the skin: the hardware cut-off is mandatory. |
| Capacitive load | up to 1 nF at unity gain; beyond, a 10 to 20 Ω series resistor RISO is recommended | Here Rs = 100 Ω already separates the output from the cable and the skin. Stability checked in LTspice with the TI model. |
| GBW / slew rate | 10 MHz / 20 V/µs | Far more than needed for a 0–30 Hz command. |
| Input common mode | rail to rail (±0.1 V beyond the rails) | The + node rises to about 11 V at full load: within range. |
| Simulation model | the datasheet points to TINA-TI (free) | PSpice model downloaded from the TI product page, used in `spice/howland_1ch_opa2192.cir`. |

Corrected mistake: the first simulation used 140 dB of open-loop gain, a figure read on a distributor page that was actually the CMRR. It now uses the datasheet minimum.

Not covered by the datasheet: no specific recommendation for a Howland source. For the differential input voltage the datasheet contradicts itself (absolute limit vs section 8.3.1); no impact here, both inputs stay close.
