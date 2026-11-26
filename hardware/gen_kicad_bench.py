"""Generate the Phase 2 bench schematic for KiCad 7+ as a hierarchical project.

    vestig_bench.kicad_sch   root sheet: the 5 blocks and the signals between them
    current_source.kicad_sch improved Howland source + VMID buffer + output relay contact
    measurement.kicad_sch    current-sense and load-voltage amplifiers, ADC clamps
    safety.kicad_sch         window comparator, fault latch, relay drive, E-STOP, LEDs
    mcu_dac.kicad_sch        NUCLEO-F072RB + MCP4922 DAC
    power.kicad_sch          TMA 0515D +/-15 V converter

Symbols are embedded (no external library needed). Power rails use power symbols (global),
signals between sheets use hierarchical labels. Run: python3 gen_kicad_bench.py

Checks done before writing (the script stops on any error):
  * connectivity computed from the drawn geometry (wires, junctions, power symbols, labels,
    sheet pins) is compared pin by pin with the expected netlist EXPECTED below
  * no dangling wire end, no unconnected pin, no pin sitting in the middle of a wire
  * no text overlapping another text, a symbol body or a wire; nothing in the title block
"""
import os, uuid, json, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "vestig_bench")
PROJECT = "vestig_bench"
DATE = "2026-11-26"
os.makedirs(OUT, exist_ok=True)
U = lambda: str(uuid.uuid4())
FS = 1.27
CW = 0.9          # estimated character width / font size (KiCad stroke font), used by the overlap check


def eff(size=FS, justify=None, hide=False, bold=False):
    s = f'(effects (font (size {size} {size}){" bold" if bold else ""})'
    if justify:
        s += f' (justify {justify})'
    return s + (' hide' if hide else '') + ')'


ST = '(stroke (width 0.254) (type default)) (fill (type none))'
STB = '(stroke (width 0.254) (type default)) (fill (type background))'
STW = '(stroke (width 0) (type default)) (fill (type none))'


def poly(*pts, st=ST):
    return '(polyline (pts ' + ' '.join(f'(xy {x} {y})' for x, y in pts) + f') {st})'


def pin(num, name, x, y, ang, length, etype="passive", hide=False):
    return (f'(pin {etype} line (at {x} {y} {ang}) (length {length}){" hide" if hide else ""} '
            f'(name "{name}" {eff()}) (number "{num}" {eff()}))')


# ====================================================================== symbol library
class Sym:
    def __init__(self, name, units, graphics, pins_by_unit, bbox_by_unit, ref="U", nums=True, names=False, power=False):
        self.name, self.pins, self.bbox, self.power = name, {}, bbox_by_unit, power
        sub = []
        if graphics.get(0):
            sub.append(f'(symbol "{name}_0_1" {graphics[0]})')
        for u in units:
            body = graphics.get(u, "") + " " + " ".join(p[0] for p in pins_by_unit[u])
            sub.append(f'(symbol "{name}_{u}_1" {body})')
            self.pins[u] = {p[1]: (p[2], p[3]) for p in pins_by_unit[u]}
        flags = ('(power) ' if power else '') + ('' if nums else '(pin_numbers hide) ')
        flags += f'(pin_names (offset 0.508){"" if names else " hide"}) '
        refv = "#PWR" if power else ref
        self.lib = (f'(symbol "vestig:{name}" {flags}(in_bom {"no" if power else "yes"}) (on_board yes)\n'
                    f'  (property "Reference" "{refv}" (at 0 0 0) {eff(hide=power)})\n'
                    f'  (property "Value" "{name}" (at 0 0 0) {eff()})\n'
                    f'  (property "Footprint" "" (at 0 0 0) {eff(hide=True)})\n'
                    f'  (property "Datasheet" "" (at 0 0 0) {eff(hide=True)})\n  ' + "\n  ".join(sub) + ')')


def P(num, name, x, y, ang, length, **k):
    return (pin(num, name, x, y, ang, length, **k), num, x, y)


LIB = {}
H2 = [P("1", "1", -3.81, 0, 0, 1.27), P("2", "2", 3.81, 0, 180, 1.27)]
V2 = [P("1", "1", 0, 3.81, 270, 1.27), P("2", "2", 0, -3.81, 90, 1.27)]
V2_LED = [P("1", "K", 0, -3.81, 90, 1.27), P("2", "A", 0, 3.81, 270, 1.27)]


def two(name, body, pins, bbox, ref):
    LIB[name] = Sym(name, [1], {0: body}, {1: pins}, {1: bbox}, ref=ref, nums=False)


two("R", f'(rectangle (start -2.54 -0.889) (end 2.54 0.889) {ST})', H2, (-2.54, -0.889, 2.54, 0.889), "R")
two("R_V", f'(rectangle (start -0.889 -2.54) (end 0.889 2.54) {ST})', V2, (-0.889, -2.54, 0.889, 2.54), "R")
two("C_V", poly((-1.524, 0.508), (1.524, 0.508)) + poly((-1.524, -0.508), (1.524, -0.508)) + poly((0, 2.54), (0, 0.508)) + poly((0, -0.508), (0, -2.54)),
    V2, (-1.524, -2.54, 1.524, 2.54), "C")
two("C", poly((-0.508, -1.524), (-0.508, 1.524)) + poly((0.508, -1.524), (0.508, 1.524)) + poly((-2.54, 0), (-0.508, 0)) + poly((0.508, 0), (2.54, 0)),
    H2, (-2.54, -1.524, 2.54, 1.524), "C")
two("CP_V", poly((-1.524, 0.508), (1.524, 0.508)) + poly((-1.524, -0.762), (1.524, -0.762), st='(stroke (width 0.508) (type default)) (fill (type none))')
    + poly((0, 2.54), (0, 0.508)) + poly((0, -0.762), (0, -2.54)) + f'(text "+" (at -1.27 1.524 0) {eff(1.0)})',
    V2, (-1.9, -2.54, 1.524, 2.54), "C")
two("D_V", poly((-1.27, 1.27), (1.27, 1.27)) + poly((-1.27, -1.27), (1.27, -1.27), (0, 1.27), (-1.27, -1.27)) + poly((0, -2.54), (0, 2.54)),
    V2, (-1.27, -2.54, 1.27, 2.54), "D")
two("LED_V", poly((-1.27, -1.27), (1.27, -1.27)) + poly((-1.27, 1.27), (1.27, 1.27), (0, -1.27), (-1.27, 1.27)) + poly((0, -2.54), (0, 2.54))
    + poly((1.524, 0.508), (2.54, -0.508)) + poly((1.524, -0.508), (2.54, -1.524)),
    V2_LED, (-1.27, -2.54, 2.54, 2.54), "LED")
two("SW", f'(circle (center -1.778 0) (radius 0.508) {ST}) (circle (center 1.778 0) (radius 0.508) {ST})'
    + poly((-2.286, 1.524), (2.286, 1.524)) + poly((0, 1.524), (0, 2.54)), H2, (-2.54, -0.6, 2.54, 2.54), "SW")
two("SW_NC", f'(circle (center -1.778 0) (radius 0.508) {ST}) (circle (center 1.778 0) (radius 0.508) {ST})'
    + poly((-2.286, 0.508), (2.286, 0.508)) + poly((0, 0.508), (0, 1.778)) + poly((-0.762, 1.778), (0.762, 1.778)), H2, (-2.54, -0.6, 2.54, 1.9), "SW")
two("CONN2", f'(rectangle (start -2.54 -1.27) (end 2.54 1.27) {STB})' + f'(text "LOAD" (at 0 0 0) {eff(0.9)})', H2, (-2.54, -1.27, 2.54, 1.27), "J")


def dual_amp(name):
    tri = poly((-5.08, 5.08), (5.08, 0), (-5.08, -5.08), (-5.08, 5.08), st=STB) + f'(text "+" (at -3.81 -2.54 0) {eff()}) (text "-" (at -3.81 2.54 0) {eff()})'
    pw = f'(rectangle (start -2.54 3.81) (end 2.54 -3.81) {STB}) (text "V+" (at 0 2.032 0) {eff(0.9)}) (text "V-" (at 0 -2.032 0) {eff(0.9)})'
    pins = {1: [P("3", "+", -7.62, -2.54, 0, 2.54), P("2", "-", -7.62, 2.54, 0, 2.54), P("1", "OUT", 7.62, 0, 180, 2.54)],
            2: [P("5", "+", -7.62, -2.54, 0, 2.54), P("6", "-", -7.62, 2.54, 0, 2.54), P("7", "OUT", 7.62, 0, 180, 2.54)],
            3: [P("8", "V+", 0, 6.35, 270, 2.54), P("4", "V-", 0, -6.35, 90, 2.54)]}
    LIB[name] = Sym(name, [1, 2, 3], {1: tri, 2: tri, 3: pw}, pins,
                    {1: (-5.08, -5.08, 5.08, 5.08), 2: (-5.08, -5.08, 5.08, 5.08), 3: (-2.54, -3.81, 2.54, 3.81)})


dual_amp("OPA2277")
dual_amp("LM393")

nand = (poly((0, 3.175), (-3.81, 3.175), (-3.81, -3.175), (0, -3.175), st=STB)
        + f'(arc (start 0 3.175) (mid 3.175 0) (end 0 -3.175) {STB}) (circle (center 3.81 0) (radius 0.635) {ST})')
pw5 = f'(rectangle (start -2.54 3.81) (end 2.54 -3.81) {STB}) (text "VCC" (at 0 2.032 0) {eff(0.9)}) (text "GND" (at 0 -2.032 0) {eff(0.9)})'
NP = {}
for u, (a, b, y) in enumerate([("1", "2", "3"), ("4", "5", "6"), ("9", "10", "8"), ("12", "13", "11")], 1):
    NP[u] = [P(a, "A", -7.62, 1.27, 0, 3.81), P(b, "B", -7.62, -1.27, 0, 3.81), P(y, "Y", 7.62, 0, 180, 3.175)]
NP[5] = [P("14", "VCC", 0, 6.35, 270, 2.54), P("7", "GND", 0, -6.35, 90, 2.54)]
LIB["74HCT00"] = Sym("74HCT00", [1, 2, 3, 4, 5], {1: nand, 2: nand, 3: nand, 4: nand, 5: pw5}, NP,
                     {u: (-3.81, -3.175, 4.445, 3.175) for u in (1, 2, 3, 4)} | {5: (-2.54, -3.81, 2.54, 3.81)})

nmos = (poly((-1.27, -1.905), (-1.27, 1.905)) + poly((-0.508, 0.762), (-0.508, 1.778)) + poly((-0.508, -0.508), (-0.508, 0.508))
        + poly((-0.508, -1.778), (-0.508, -0.762)) + poly((-0.508, 1.27), (2.54, 1.27), (2.54, 2.54)) + poly((-0.508, -1.27), (2.54, -1.27), (2.54, -2.54))
        + poly((-0.508, 0), (2.54, 0), (2.54, -1.27)) + poly((0.254, 0.508), (-0.508, 0), (0.254, -0.508), (0.254, 0.508), st=STB)
        + f'(circle (center 0.762 0) (radius 2.794) (stroke (width 0.254) (type default)) (fill (type none)))')
LIB["2N7000"] = Sym("2N7000", [1], {1: nmos}, {1: [P("2", "G", -5.08, 0, 0, 3.81), P("3", "D", 2.54, 5.08, 270, 2.54), P("1", "S", 2.54, -5.08, 90, 2.54)]},
                    {1: (-2.1, -2.8, 3.6, 2.8)}, ref="Q")

coil = f'(rectangle (start -1.905 2.54) (end 1.905 -2.54) {STB})' + poly((-1.905, -2.54), (1.905, 2.54))
contact = poly((-2.54, 0), (2.032, 1.524)) + poly((2.54, 0), (2.032, 0)) + poly((0, 0.762), (0, 1.905), st='(stroke (width 0.254) (type dash)) (fill (type none))')
LIB["REED_RELAY"] = Sym("REED_RELAY", [1, 2], {1: coil, 2: contact},
                        {1: [P("2", "COIL", 0, 5.08, 270, 2.54), P("6", "COIL", 0, -5.08, 90, 2.54)],
                         2: [P("1", "SW", -5.08, 0, 0, 2.54), P("7", "SW", 5.08, 0, 180, 2.54)]},
                        {1: (-1.905, -2.54, 1.905, 2.54), 2: (-2.54, -0.3, 2.54, 1.9)}, ref="K")


def box(name, left, right, top=(), bottom=(), w=7.62, ref="U"):
    n = max(len(left), len(right))
    ty = round((n - 1) * 1.27, 2)
    h = round(ty + 2.54 + (3.81 if (top or bottom) else 0), 2)
    pins = []
    for i, p in enumerate(left):
        if p:
            pins.append(P(p[0], p[1], round(-(w + 2.54), 2), round(ty - i * 2.54, 2), 0, 2.54, etype=p[2] if len(p) > 2 else "passive"))
    for i, p in enumerate(right):
        if p:
            pins.append(P(p[0], p[1], round(w + 2.54, 2), round(ty - i * 2.54, 2), 180, 2.54, etype=p[2] if len(p) > 2 else "passive"))
    for lst, yy, ang in ((top, h + 2.54, 270), (bottom, -h - 2.54, 90)):
        k = len(lst)
        for i, p in enumerate(lst):
            pins.append(P(p[0], p[1], round((i - (k - 1) / 2) * 7.62, 2), round(yy, 2), ang, 2.54, etype=p[2] if len(p) > 2 else "passive"))
    LIB[name] = Sym(name, [1], {1: f'(rectangle (start {-w} {h}) (end {w} {-h}) {STB})'}, {1: pins}, {1: (-w, -h, w, h)}, ref=ref, names=True)


box("TMA0515D", [("1", "+VIN"), ("2", "-VIN")], [("6", "+VOUT", "power_out"), ("5", "COM"), ("4", "-VOUT", "power_out")])
box("MCP4922", [("4", "SCK"), ("5", "SDI"), ("3", "~{CS}"), None, None, ("9", "~{SHDN}"), None, None, ("8", "~{LDAC}")],
    [("14", "VOUTA"), None, None, None, ("13", "VREFA"), ("11", "VREFB"), None, ("10", "VOUTB"), ("2", "NC"), ("6", "NC"), ("7", "NC")],
    top=[("1", "VDD")], bottom=[("12", "VSS")])
box("NUCLEO_F072RB", [], [("4", "PA5 SCK (D13)"), ("5", "PA7 MOSI (D11)"), ("6", "PB6 CS (D10)"), None, ("7", "PA0 ADC (A0)"),
                          ("8", "PA1 ADC (A1)"), ("9", "PA9 (D8)"), ("10", "PA8 (D7)")],
    top=[("1", "5V", "power_out"), ("2", "3V3", "power_out")], bottom=[("3", "GND", "power_out")], w=12.7, ref="J")


def power_sym(name, down):
    if name == "GND":
        g = poly((0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27), st=STW)
        pins, bb = [P("1", name, 0, 0, 270, 0, etype="power_in", hide=True)], (-1.27, -2.54, 1.27, 0)
    elif down:
        g = poly((0, 0), (0, -2.54)) + poly((-0.762, -1.27), (0, -2.54), (0.762, -1.27))
        pins, bb = [P("1", name, 0, 0, 270, 0, etype="power_in", hide=True)], (-0.762, -2.54, 0.762, 0)
    else:
        g = poly((0, 0), (0, 2.54)) + poly((-0.762, 1.27), (0, 2.54), (0.762, 1.27))
        pins, bb = [P("1", name, 0, 0, 90, 0, etype="power_in", hide=True)], (-0.762, 0, 0.762, 2.54)
    LIB[name] = Sym(name, [1], {0: g}, {1: pins}, {1: bb}, power=True)


for nm, dn in (("GND", True), ("+5V", False), ("+3V3", False), ("+15V", False), ("-15V", True)):
    power_sym(nm, dn)


# ====================================================================== sheets
class Sheet:
    def __init__(self, key, name, file, page, title):
        self.key, self.name, self.file, self.page, self.title = key, name, file, page, title
        self.uuid, self.sym_uuid = U(), U()
        self.parts, self.wires, self.hls, self.notes, self.ncs, self.pwr = [], [], [], [], [], []

    # --- placement helpers
    def add(self, ref, sym, val, x, y, unit=1, side=None, ref_at=None, val_at=None, hide_val=False):
        s = LIB[sym]
        x1, y1, x2, y2 = s.bbox[unit]
        if ref_at is None:
            if sym in ("R", "C", "CONN2"):
                ref_at, val_at = (x, y - 2.54, "center"), (x, y + 2.54, "center")
            elif sym in ("SW", "SW_NC"):
                ref_at, val_at = (x, y + 2.54, "center"), (x, y + 5.08, "center")
            elif sym in ("OPA2277", "LM393") and unit < 3:
                ref_at, val_at = (x, y + 7.62, "center"), (x, y + 10.16, "center")
            elif sym == "74HCT00" and unit < 5:
                ref_at, val_at, hide_val = (x, y - 5.08, "center"), (x, y + 5.08, "center"), True
            elif sym == "REED_RELAY" and unit == 2:
                ref_at, val_at = (x, y - 3.81, "center"), (x, y + 2.54, "center")
            else:   # vertical parts, power units, transistor, coil: text beside the body
                d = (x2 + 1.651) if side != "left" else (x1 - 1.651)
                j = "left" if side != "left" else "right"
                ref_at, val_at = (round(x + d, 2), y - 1.27, j), (round(x + d, 2), y + 1.27, j)
        self.parts.append(dict(ref=ref, sym=sym, val=val, x=x, y=y, unit=unit, ref_at=ref_at, val_at=val_at, hide_val=hide_val, uuid=U()))

    def p(self, ref, num):
        for q in self.parts:
            pm = LIB[q["sym"]].pins[q["unit"]]
            if q["ref"] == ref and num in pm:
                lx, ly = pm[num]
                return (round(q["x"] + lx, 2), round(q["y"] - ly, 2))
        raise KeyError(f"{self.key}: {ref}.{num}")

    def w(self, *pts):
        pts = [self.p(*q) if isinstance(q[0], str) else (round(q[0], 2), round(q[1], 2)) for q in pts]
        for a, b in zip(pts, pts[1:]):
            assert a[0] == b[0] or a[1] == b[1], (self.key, "diagonal wire", a, b)
            self.wires.append((a, b))

    def pw(self, net, x, y):
        self.pwr.append(dict(net=net, x=round(x, 2), y=round(y, 2), uuid=U()))

    def pwp(self, net, ref, num):
        self.pw(net, *self.p(ref, num))

    def hl(self, name, x, y, shape, side):
        self.hls.append(dict(name=name, x=round(x, 2), y=round(y, 2), shape=shape, side=side, uuid=U()))

    def ll(self, name, x, y, side):
        """local net label (same name = same net, on this sheet only)"""
        self.hls.append(dict(name=name, x=round(x, 2), y=round(y, 2), shape=None, side=side, uuid=U()))

    def note(self, text, x, y, size=1.27, bold=False):
        self.notes.append(dict(text=text.replace('"', "'"), x=x, y=y, size=size, bold=bold))

    def nc(self, ref, num):
        self.ncs.append(self.p(ref, num))


SHEETS = []
# ---------------------------------------------------------------------- current source
cs = Sheet("cs", "Current source", "current_source.kicad_sch", 3, "Current source (improved Howland) + VMID buffer + output relay")
SHEETS.append(cs)
cs.add("U1", "OPA2277", "OPA2277PA", 50.8, 50.8, unit=2)
cs.add("RD1", "R_V", "10k 0.1%", 27.94, 45.72)
cs.add("RD2", "R_V", "10k 0.1%", 27.94, 60.96)
cs.pwp("+3V3", "RD1", "1"); cs.pwp("GND", "RD2", "2")
cs.w(("RD1", "2"), ("RD2", "1")); cs.w((27.94, 53.34), ("U1", "5"))
cs.w(("U1", "6"), (40.64, 48.26), (40.64, 40.64), (66.04, 40.64), (66.04, 50.8))
cs.w(("U1", "7"), (66.04, 50.8)); cs.w((66.04, 50.8), (66.04, 73.66))
cs.w((66.04, 73.66), (55.88, 73.66)); cs.hl("VMID", 55.88, 73.66, "output", "left")
for i, cx in enumerate((87.63, 100.33, 113.03)):
    cs.add(f"R3{'abc'[i]}", "R", "22.1k 0.1%", cx, 73.66)
    cs.add(f"R1{'abc'[i]}", "R", "22.1k 0.1%", cx, 93.98)
cs.w((66.04, 73.66), ("R3a", "1")); cs.w(("R3a", "2"), ("R3b", "1")); cs.w(("R3b", "2"), ("R3c", "1"))
cs.add("U1", "OPA2277", "OPA2277PA", 139.7, 76.2, unit=1)
cs.w(("R3c", "2"), (121.92, 73.66)); cs.w((121.92, 73.66), ("U1", "2"))
cs.add("R4a", "R", "10k 0.1%", 128.27, 58.42)
cs.add("R4b", "R", "100R 0.1%", 140.97, 58.42)
cs.add("C13", "C", "100p C0G", 128.27, 45.72)
cs.w((121.92, 73.66), (121.92, 58.42)); cs.w((121.92, 58.42), (121.92, 45.72), ("C13", "1")); cs.w((121.92, 58.42), ("R4a", "1"))
cs.w(("R4a", "2"), ("R4b", "1")); cs.w(("R4b", "2"), (152.4, 58.42))
cs.w(("C13", "2"), (152.4, 45.72), (152.4, 58.42)); cs.w((152.4, 58.42), (152.4, 76.2))
cs.add("RS", "R", "100R 0.1%", 160.02, 76.2)
cs.w(("U1", "1"), (152.4, 76.2)); cs.w((152.4, 76.2), ("RS", "1")); cs.w(("RS", "2"), (170.18, 76.2))
cs.w((66.04, 93.98), ("R1a", "1")); cs.hl("VCMD", 66.04, 93.98, "input", "left")
cs.w(("R1a", "2"), ("R1b", "1")); cs.w(("R1b", "2"), ("R1c", "1")); cs.w(("R1c", "2"), (124.46, 93.98))
cs.w((124.46, 93.98), (124.46, 78.74), ("U1", "3"))
cs.add("R2", "R", "10k 0.1%", 147.32, 104.14)
cs.w((124.46, 93.98), (124.46, 104.14), ("R2", "1")); cs.w(("R2", "2"), (170.18, 104.14), (170.18, 76.2))
cs.add("K1", "REED_RELAY", "DIP05-1A72-12L", 180.34, 76.2, unit=2)
cs.w((170.18, 76.2), ("K1", "1"))
cs.add("J2", "CONN2", "DUMMY LOAD", 196.85, 76.2)
cs.w(("K1", "7"), (189.23, 76.2)); cs.w((189.23, 76.2), ("J2", "1"))
cs.w((189.23, 76.2), (189.23, 63.5), (213.36, 63.5)); cs.hl("LOAD+", 213.36, 63.5, "output", "right")
cs.add("RRET", "R_V", "100R 0.1%", 205.74, 83.82)
cs.w(("J2", "2"), (205.74, 76.2)); cs.w((205.74, 76.2), (213.36, 76.2)); cs.w((205.74, 76.2), ("RRET", "1"))
cs.hl("VSENSE", 213.36, 76.2, "output", "right"); cs.pwp("GND", "RRET", "2")
cs.add("U1", "OPA2277", "OPA2277PA", 241.3, 63.5, unit=3)
cs.pwp("+15V", "U1", "8"); cs.pwp("-15V", "U1", "4")
cs.add("C7", "C_V", "100n", 266.7, 58.42); cs.add("C8", "C_V", "100n", 266.7, 69.85)
cs.pwp("+15V", "C7", "1"); cs.pwp("-15V", "C8", "2")
cs.w(("C7", "2"), (266.7, 63.5)); cs.w((266.7, 63.5), ("C8", "1")); cs.w((266.7, 63.5), (271.78, 63.5)); cs.pw("GND", 271.78, 63.5)
cs.note("IMPROVED HOWLAND CURRENT SOURCE", 25.4, 22.86, 2.0, True)
cs.note("I_out = (VCMD - VMID) x R4 / (R3 x RS) = +/-2.51 mA for VCMD = 0...3.3 V", 25.4, 27.94, 1.5)
cs.note("Balance: R1 = R3 (3 x 22.1k), R2 = R4 - RS. R4 = R4a + R4b = 10.1k. Use 0.1 % parts everywhere in this loop.", 25.4, 31.75)
cs.note("U1B buffers VMID = 1.65 V (half of 3V3): the DAC and the ADC see the same reference.", 25.4, 120.65)
cs.note("C13 stabilises the loop. K1 contact (pins 1-7, = 14-8 inside) disconnects the load when the safety drops the relay.", 25.4, 124.46)
cs.note("J2 = dummy load (1k...4.7k). The return current flows through RRET: VSENSE = I x 100R, read by the measurement sheet.", 25.4, 128.27)
cs.note("U1C supply: C7/C8 right at pins 8/4.", 228.6, 45.72)

# ---------------------------------------------------------------------- measurement
ms = Sheet("ms", "Measurement", "measurement.kicad_sch", 4, "Measurement: load current (U2A) and load voltage (U2B)")
SHEETS.append(ms)


def channel(sh, unit, cy, inp, rg, rf, rp1, rp2, rc, dup, ddn, names, vals, out):
    pi, pm, po = {1: ("2", "3", "1"), 2: ("6", "5", "7")}[unit]
    sh.add("U2", "OPA2277", "OPA2277PA", 127, cy, unit=unit)
    sh.add(rg, "R", vals[0], 104.14, cy - 7.62)
    sh.add(rf, "R", vals[1], 115.57, cy - 15.24)
    sh.add(rp1, "R", vals[2], 104.14, cy + 2.54)
    sh.add(rp2, "R_V", vals[3], 113.03, cy + 8.89, side="left")
    sh.add(rc, "R", "10k", 147.32, cy)
    sh.add(dup, "D_V", "1N4148", 157.48, cy - 6.35)
    sh.add(ddn, "D_V", "1N4148", 157.48, cy + 6.35)
    sh.w((86.36, cy - 7.62), (rg, "1")); sh.hl(inp, 86.36, cy - 7.62, "input", "left")
    sh.w((rg, "2"), (111.76, cy - 7.62))
    sh.w((rf, "1"), (111.76, cy - 7.62)); sh.w((111.76, cy - 7.62), (111.76, cy - 2.54), ("U2", pi))
    sh.w((rf, "2"), (139.7, cy - 15.24), (139.7, cy))
    sh.w(("U2", po), (139.7, cy)); sh.w((139.7, cy), (rc, "1"))
    sh.w((rc, "2"), (157.48, cy)); sh.w((157.48, cy), (172.72, cy)); sh.hl(out, 172.72, cy, "output", "right")
    sh.w((dup, "2"), (157.48, cy)); sh.w((157.48, cy), (ddn, "1"))
    sh.pwp("+3V3", dup, "1"); sh.pwp("GND", ddn, "2")
    sh.w((86.36, cy + 2.54), (rp1, "1")); sh.hl("VMID", 86.36, cy + 2.54, "input", "left")
    sh.w((rp1, "2"), (113.03, cy + 2.54)); sh.w((113.03, cy + 2.54), ("U2", pm)); sh.w((113.03, cy + 2.54), (rp2, "1"))
    sh.pwp("GND", rp2, "2")
    for i, t in enumerate(names):
        sh.note(t, 25.4, cy - 15.24 + i * 3.81 + (6.35 if i else 0), 1.5 if i == 0 else 1.27, i == 0)


channel(ms, 1, 55.88, "VSENSE", "RGI", "RFI", "RPI1", "RPI2", "RCI", "D1", "D2",
        ["CURRENT SENSE", "ISENSE = 1.65 - 3.92 x VSENSE", "= 1.65 V at 0 mA,", "-/+ 0.98 V at +/-2.5 mA"], ["12k 1%", "47k 1%", "47k 1%", "12k 1%"], "ISENSE")
channel(ms, 2, 127.0, "LOAD+", "RGV", "RFV", "RPV1", "RPV2", "RCV", "D3", "D4",
        ["LOAD VOLTAGE", "VVL = 1.65 - 0.1 x VLOAD", "+/-12 V on the load", "-> 0.45...2.85 V"], ["1M 1%", "100k 1%", "100k 1%", "1M 1%"], "VVL")
ms.add("U2", "OPA2277", "OPA2277PA", 241.3, 63.5, unit=3)
ms.pwp("+15V", "U2", "8"); ms.pwp("-15V", "U2", "4")
ms.add("C9", "C_V", "100n", 266.7, 58.42); ms.add("C10", "C_V", "100n", 266.7, 69.85)
ms.pwp("+15V", "C9", "1"); ms.pwp("-15V", "C10", "2")
ms.w(("C9", "2"), (266.7, 63.5)); ms.w((266.7, 63.5), ("C10", "1")); ms.w((266.7, 63.5), (271.78, 63.5)); ms.pw("GND", 271.78, 63.5)
ms.note("RC + D clamps: 10k series and 1N4148 to 3V3/GND keep the ADC pins safe if U2 swings to +/-15 V.", 86.36, 147.32)
ms.note("ISENSE also feeds the hardware window comparator (safety sheet).", 86.36, 151.13)

# ---------------------------------------------------------------------- safety
sf = Sheet("sf", "Safety", "safety.kicad_sch", 5, "Safety: window comparator, fault latch, relay drive (works without the MCU)")
SHEETS.append(sf)
sf.add("RT1", "R_V", "1.5k 1%", 50.8, 46.99, side="left")
sf.add("RT2", "R_V", "8.2k 1%", 50.8, 63.5, side="left")
sf.add("RT3", "R_V", "1.5k 1%", 50.8, 80.01, side="left")
sf.pwp("+3V3", "RT1", "1"); sf.pwp("GND", "RT3", "2")
sf.w(("RT1", "2"), ("RT2", "1")); sf.w(("RT2", "2"), ("RT3", "1"))
sf.add("U3", "LM393", "LM393P", 88.9, 50.8, unit=1)
sf.add("U3", "LM393", "LM393P", 88.9, 76.2, unit=2)
sf.w((50.8, 53.34), ("U3", "3")); sf.w((50.8, 73.66), ("U3", "6"))
sf.w(("U3", "2"), (68.58, 48.26)); sf.hl("ISENSE", 68.58, 48.26, "input", "left")
sf.w(("U3", "5"), (68.58, 78.74)); sf.hl("ISENSE", 68.58, 78.74, "input", "left")
sf.w(("U3", "1"), (104.14, 50.8), (104.14, 76.2)); sf.w((104.14, 76.2), ("U3", "7"))
sf.add("RPU1", "R_V", "10k", 111.76, 55.88); sf.pwp("+5V", "RPU1", "1")
sf.add("CPU", "C_V", "1u", 119.38, 71.12); sf.pwp("GND", "CPU", "2")
sf.add("U4", "74HCT00", "SN74HCT00N", 154.94, 64.77, unit=1)
sf.add("U4", "74HCT00", "SN74HCT00N", 154.94, 81.28, unit=2)
sf.w((104.14, 63.5), (111.76, 63.5)); sf.w((111.76, 63.5), (119.38, 63.5)); sf.w((119.38, 63.5), ("U4", "1"))
sf.w(("RPU1", "2"), (111.76, 63.5)); sf.w(("CPU", "1"), (119.38, 63.5))
# latch: FAULTED = N1 out -> N2 A ; OK = N2 out -> N1 B
sf.w(("U4", "3"), (167.64, 64.77)); sf.w((167.64, 50.8), (167.64, 64.77)); sf.w((167.64, 64.77), (167.64, 73.66), (142.24, 73.66), (142.24, 80.01), ("U4", "4"))
sf.w(("U4", "6"), (172.72, 81.28)); sf.w((172.72, 69.85), (172.72, 81.28)); sf.w((172.72, 69.85), (144.78, 69.85), (144.78, 66.04), ("U4", "2"))
sf.add("RPU2", "R_V", "10k", 129.54, 74.93); sf.pwp("+5V", "RPU2", "1")
sf.w(("RPU2", "2"), (129.54, 82.55)); sf.w((129.54, 82.55), ("U4", "5")); sf.w((129.54, 82.55), (129.54, 88.9))
sf.add("SW1", "SW", "RESET (NO)", 135.89, 88.9)
sf.w((129.54, 88.9), ("SW1", "1")); sf.w(("SW1", "2"), (144.78, 88.9), (144.78, 91.44)); sf.pw("GND", 144.78, 91.44)
# fault LED + FAULT_IN divider to the MCU (5 V -> 3.2 V)
sf.add("RLED1", "R_V", "1k", 180.34, 57.15); sf.add("LED1", "LED_V", "RED = FAULTED", 180.34, 67.31)
sf.w((167.64, 50.8), (180.34, 50.8)); sf.w((180.34, 50.8), ("RLED1", "1")); sf.w(("RLED1", "2"), ("LED1", "2")); sf.pwp("GND", "LED1", "1")
sf.add("RF1", "R", "10k", 193.04, 50.8); sf.add("RF2", "R_V", "18k", 203.2, 57.15)
sf.w((180.34, 50.8), ("RF1", "1")); sf.w(("RF1", "2"), (203.2, 50.8)); sf.w((203.2, 50.8), (213.36, 50.8)); sf.w((203.2, 50.8), ("RF2", "1"))
sf.pwp("GND", "RF2", "2"); sf.hl("FAULT_IN", 213.36, 50.8, "output", "right")
# DRIVE = OK AND ENABLE
sf.add("U4", "74HCT00", "SN74HCT00N", 154.94, 106.68, unit=3)
sf.add("U4", "74HCT00", "SN74HCT00N", 177.8, 106.68, unit=4)
sf.w((172.72, 81.28), (172.72, 97.79), (142.24, 97.79), (142.24, 105.41), ("U4", "9"))
sf.w(("U4", "10"), (134.62, 107.95)); sf.w((134.62, 107.95), (124.46, 107.95)); sf.hl("ENABLE", 124.46, 107.95, "input", "left")
sf.add("RPD", "R_V", "100k", 134.62, 114.3); sf.w((134.62, 107.95), ("RPD", "1")); sf.pwp("GND", "RPD", "2")
sf.w(("U4", "8"), (166.37, 106.68)); sf.w((166.37, 105.41), (166.37, 106.68)); sf.w((166.37, 106.68), (166.37, 107.95))
sf.w((166.37, 105.41), ("U4", "12")); sf.w((166.37, 107.95), ("U4", "13"))
sf.add("Q1", "2N7000", "2N7000", 203.2, 106.68)
sf.w(("U4", "11"), ("Q1", "2"))
# Q2 in series with Q1, gate = FAULT_N: an over-current present right now opens the relay whatever the latch does
sf.add("Q2", "2N7000", "2N7000", 203.2, 119.38)
sf.w(("Q1", "1"), ("Q2", "3")); sf.pwp("GND", "Q2", "1")
sf.w(("Q2", "2"), (190.5, 119.38)); sf.ll("FAULT_N", 190.5, 119.38, "left")
sf.w((104.14, 76.2), (104.14, 86.36)); sf.ll("FAULT_N", 104.14, 86.36, "right")
# relay coil, E-STOP, flyback diode, output-ON LED
sf.add("SW2", "SW_NC", "E-STOP (NC)", 193.04, 78.74); sf.pwp("+5V", "SW2", "1")
sf.add("K1", "REED_RELAY", "DIP05-1A72-12L", 205.74, 88.9, unit=1, side="left")
sf.add("D5", "D_V", "1N4148", 218.44, 88.9)
sf.add("RLED2", "R_V", "330R", 233.68, 83.82); sf.add("LED2", "LED_V", "GREEN = OUTPUT ON", 233.68, 93.98)
sf.w(("SW2", "2"), (205.74, 78.74)); sf.w((205.74, 78.74), (218.44, 78.74)); sf.w((218.44, 78.74), (233.68, 78.74))
sf.w((205.74, 78.74), ("K1", "2")); sf.w((218.44, 78.74), ("D5", "1")); sf.w((233.68, 78.74), ("RLED2", "1"))
sf.w(("RLED2", "2"), ("LED2", "2"))
sf.w(("K1", "6"), (205.74, 99.06)); sf.w((205.74, 99.06), ("Q1", "3"))
sf.w(("D5", "2"), (218.44, 99.06)); sf.w((218.44, 99.06), (205.74, 99.06)); sf.w(("LED2", "1"), (233.68, 99.06), (218.44, 99.06))
sf.add("U3", "LM393", "LM393P", 38.1, 137.16, unit=3); sf.pwp("+5V", "U3", "8"); sf.pwp("GND", "U3", "4")
sf.add("U4", "74HCT00", "SN74HCT00N", 63.5, 137.16, unit=5); sf.pwp("+5V", "U4", "14"); sf.pwp("GND", "U4", "7")
sf.add("C11", "C_V", "100n", 88.9, 137.16); sf.pwp("+5V", "C11", "1"); sf.pwp("GND", "C11", "2")
sf.add("C12", "C_V", "100n", 104.14, 137.16); sf.pwp("+5V", "C12", "1"); sf.pwp("GND", "C12", "2")
sf.note("HARDWARE SAFETY (independent of the firmware)", 25.4, 22.86, 2.0, True)
sf.note("U3 window comparator: FAULT_N goes low when |I| > 3.1 mA (ISENSE < 0.44 V or > 2.86 V). Open-collector outputs, wired-OR.", 25.4, 27.94)
sf.note("U4A/U4B latch: powers up FAULTED (CPU holds FAULT_N low at power-on). Only RESET re-arms it.", 25.4, 31.75)
sf.note("DRIVE = OK AND ENABLE (U4C + U4D). Q1 drives the K1 coil (2-6). E-STOP (NC) cuts the coil supply directly.", 25.4, 35.56)
sf.note("Q2 (gate = FAULT_N) in series with Q1: an over-current present now opens the relay even if RESET is held down.", 118.11, 139.7)
sf.note("Check with a meter before wiring: K1 coil 2-6 = 500R, 1-14 = 0R, 7-8 = 0R. Q1/Q2 2N7000 pins: 1 = S, 2 = G, 3 = D.", 118.11, 135.89)
sf.note("U3C / U4E: supply pins, decoupled by C11 and C12.", 25.4, 124.46)

# ---------------------------------------------------------------------- MCU + DAC
mc = Sheet("mc", "MCU and DAC", "mcu_dac.kicad_sch", 2, "NUCLEO-F072RB (bench controller) + MCP4922 DAC")
SHEETS.append(mc)
mc.add("J1", "NUCLEO_F072RB", "NUCLEO-F072RB", 63.5, 88.9, ref_at=(48.26, 87.63, "right"), val_at=(48.26, 90.17, "right"))
mc.pwp("+5V", "J1", "1"); mc.pwp("+3V3", "J1", "2"); mc.pwp("GND", "J1", "3")
mc.add("U5", "MCP4922", "MCP4922-E/P", 134.62, 92.71, ref_at=(132.08, 72.39, "right"), val_at=(137.16, 72.39, "left"))
mc.pwp("+3V3", "U5", "1"); mc.pwp("GND", "U5", "12")
for a, b in (("4", "4"), ("5", "5"), ("6", "3")):
    mc.w(("J1", a), ("U5", b))
for pn, net, shape in (("7", "ISENSE", "input"), ("8", "VVL", "input"), ("9", "ENABLE", "output"), ("10", "FAULT_IN", "input")):
    x, y = mc.p("J1", pn)
    mc.w((x, y), (x + 5.08, y)); mc.hl(net, x + 5.08, y, shape, "right")
x, y = mc.p("U5", "9"); mc.w((x, y), (x - 5.08, y)); mc.pw("+3V3", x - 5.08, y)
x, y = mc.p("U5", "8"); mc.w((x, y), (x - 5.08, y)); mc.pw("GND", x - 5.08, y)
x, y = mc.p("U5", "14"); mc.w((x, y), (x + 15.24, y)); mc.hl("VCMD", x + 15.24, y, "output", "right")
xa, ya = mc.p("U5", "13"); xb, yb = mc.p("U5", "11")
mc.w((xa, ya), (xa + 5.08, ya)); mc.w((xb, yb), (xb + 5.08, yb)); mc.w((xb + 5.08, yb), (xb + 5.08, ya)); mc.w((xb + 5.08, ya), (xb + 5.08, ya - 2.54))
mc.pw("+3V3", xb + 5.08, ya - 2.54)
for pn in ("10", "2", "6", "7"):
    mc.nc("U5", pn)
mc.add("C6", "C_V", "100n", 180.34, 66.04); mc.pwp("+3V3", "C6", "1"); mc.pwp("GND", "C6", "2")
mc.note("BENCH CONTROLLER", 25.4, 22.86, 2.0, True)
mc.note("SPI1 drives the MCP4922 channel A: VCMD = 0...3.3 V (VREFA = 3V3). Channel B is unused.", 25.4, 27.94)
mc.note("PA0 / PA1 read ISENSE and VVL (12-bit ADC). PA9 = ENABLE request, PA8 = FAULT_IN (latch state).", 25.4, 31.75)
mc.note("/SHDN must be tied to 3V3, else VOUTA stays off. /LDAC tied low: outputs update on /CS rising edge.", 25.4, 35.56)
mc.note("The MCU can only ASK for the output (ENABLE): the hardware latch on the safety sheet has the last word.", 25.4, 124.46)
mc.note("C6: 100n right at U5 VDD.", 170.18, 52.07)

# ---------------------------------------------------------------------- power
pwr = Sheet("pw", "Power", "power.kicad_sch", 6, "Power: NUCLEO USB 5 V -> TMA 0515D -> +/-15 V")
SHEETS.append(pwr)
pwr.add("U6", "TMA0515D", "TMA 0515D", 101.6, 76.2, ref_at=(101.6, 69.85, "center"), val_at=(101.6, 82.55, "center"))
pwr.add("C5", "CP_V", "10u", 81.28, 80.01)
pwr.w(("U6", "1"), (81.28, 73.66)); pwr.w((81.28, 73.66), (76.2, 73.66)); pwr.w((81.28, 73.66), ("C5", "1"))
pwr.pw("+5V", 76.2, 73.66); pwr.pwp("GND", "C5", "2")
pwr.w(("U6", "2"), (88.9, 76.2), (88.9, 83.82)); pwr.pw("GND", 88.9, 83.82)
pwr.add("C1", "CP_V", "10u", 127, 69.85); pwr.add("C2", "C_V", "100n", 139.7, 69.85)
pwr.add("C3", "CP_V", "10u", 127, 82.55); pwr.add("C4", "C_V", "100n", 139.7, 82.55)
pwr.w(("U6", "6"), (116.84, 73.66), (116.84, 63.5), (127, 63.5)); pwr.w((127, 63.5), (139.7, 63.5)); pwr.w((139.7, 63.5), (154.94, 63.5))
pwr.w(("U6", "5"), (127, 76.2)); pwr.w((127, 76.2), (139.7, 76.2)); pwr.w((139.7, 76.2), (154.94, 76.2))
pwr.w(("U6", "4"), (116.84, 78.74), (116.84, 88.9), (127, 88.9)); pwr.w((127, 88.9), (139.7, 88.9)); pwr.w((139.7, 88.9), (154.94, 88.9))
for c, top, bot in (("C1", 63.5, 76.2), ("C2", 63.5, 76.2), ("C3", 76.2, 88.9), ("C4", 76.2, 88.9)):
    x = 127 if c in ("C1", "C3") else 139.7
    pwr.w(((x, top)), (c, "1")); pwr.w((c, "2"), (x, bot))
pwr.pw("+15V", 154.94, 63.5); pwr.pw("GND", 154.94, 76.2); pwr.pw("-15V", 154.94, 88.9)
pwr.note("POWER", 25.4, 22.86, 2.0, True)
pwr.note("+5V comes from the NUCLEO (USB). TMA 0515D: 5 V in, +/-15 V out, 1 W. COM is tied to GND (no isolation used here).", 25.4, 27.94)
pwr.note("Before plugging the op-amps: check the unloaded outputs stay below +/-20 V (OPA2277 abs. max = 36 V total).", 25.4, 31.75)
pwr.note("The bench is NOT isolated from the PC: dummy load only, never connect it to a person.", 25.4, 35.56, 1.5, True)

# ---------------------------------------------------------------------- root
ROOT_UUID = U()
BY = {s.key: s for s in SHEETS}
ROOT_SHEETS = [  # sheet, x, y, w, h, pins (name, shape, side, y)
    (BY["mc"], 25.4, 50.8, 40.64, 35.56, [("VCMD", "output", "right", 55.88), ("VVL", "input", "right", 66.04), ("ISENSE", "input", "right", 71.12),
                                          ("FAULT_IN", "input", "right", 76.2), ("ENABLE", "output", "right", 81.28)]),
    (BY["cs"], 101.6, 38.1, 40.64, 22.86, [("VCMD", "input", "left", 55.88), ("VMID", "output", "right", 45.72), ("LOAD+", "output", "right", 50.8),
                                           ("VSENSE", "output", "right", 55.88)]),
    (BY["ms"], 177.8, 38.1, 40.64, 27.94, [("VMID", "input", "left", 45.72), ("LOAD+", "input", "left", 50.8), ("VSENSE", "input", "left", 55.88),
                                           ("ISENSE", "output", "right", 45.72), ("VVL", "output", "right", 50.8)]),
    (BY["sf"], 101.6, 99.06, 40.64, 20.32, [("ISENSE", "input", "left", 104.14), ("FAULT_IN", "output", "left", 109.22), ("ENABLE", "input", "left", 114.3)]),
    (BY["pw"], 177.8, 104.14, 40.64, 15.24, []),
]
RW = []
def rw(*pts):
    for a, b in zip(pts, pts[1:]):
        RW.append(((round(a[0], 2), round(a[1], 2)), (round(b[0], 2), round(b[1], 2))))
rw((66.04, 55.88), (101.6, 55.88))
for y in (45.72, 50.8, 55.88):
    rw((142.24, y), (177.8, y))
rw((218.44, 50.8), (228.6, 50.8), (228.6, 88.9), (83.82, 88.9), (83.82, 66.04), (66.04, 66.04))            # VVL
rw((218.44, 45.72), (233.68, 45.72), (233.68, 93.98), (96.52, 93.98)); rw((96.52, 93.98), (78.74, 93.98), (78.74, 71.12), (66.04, 71.12))  # ISENSE
rw((96.52, 93.98), (96.52, 104.14), (101.6, 104.14))
rw((66.04, 76.2), (73.66, 76.2), (73.66, 109.22), (101.6, 109.22))                                           # FAULT_IN
rw((66.04, 81.28), (68.58, 81.28), (68.58, 114.3), (101.6, 114.3))                                           # ENABLE
ROOT_NOTES = [
    ("VestiG - Phase 2: single-channel GVS bench on a dummy load", 25.4, 22.86, 2.5, True),
    ("Each box is a sheet: double-click it to open. Wires here = signals between sheets. Power rails are global (power symbols).", 25.4, 29.21, 1.5, False),
    ("NOT isolated from the PC: dummy load only, NEVER connect this bench to a person.", 25.4, 33.02, 1.5, True),
    ("Tip: select the highlight-net tool (shortcut `) and click a wire: every point of that net lights up, on every sheet.", 25.4, 135.89, 1.27, False),
    ("Full description: docs/phase2_bench_design.md, pin-by-pin list: docs/phase2_netlist.md.", 25.4, 139.7, 1.27, False),
]

# ====================================================================== expected netlist (ground truth)
EXPECTED = {
    "+5V": "U6.1 J1.1 U3.8 U4.14 C5.1 C11.1 C12.1 RPU1.1 RPU2.1 SW2.1",
    "+3V3": "J1.2 U5.1 U5.9 U5.13 U5.11 C6.1 RD1.1 D1.1 D3.1 RT1.1",
    "+15V": "U6.6 C1.1 C2.1 U1.8 U2.8 C7.1 C9.1",
    "-15V": "U6.4 C3.2 C4.2 U1.4 U2.4 C8.2 C10.2",
    "GND": "U6.2 U6.5 C1.2 C2.2 C3.1 C4.1 C5.2 J1.3 U5.12 U5.8 C6.2 RRET.2 RD2.2 C7.2 C8.1 C9.2 C10.1 RPI2.2 RPV2.2 D2.2 D4.2 "
           "RT3.2 CPU.2 C11.2 C12.2 SW1.2 RPD.2 LED1.1 RF2.2 Q2.1 U3.4 U4.7",
    "SPI_SCK": "J1.4 U5.4", "SPI_MOSI": "J1.5 U5.5", "DAC_CS": "J1.6 U5.3",
    "VCMD": "U5.14 R1a.1", "VMID": "U1.7 U1.6 R3a.1 RPI1.1 RPV1.1", "VDIV": "RD1.2 RD2.1 U1.5",
    "R3_A": "R3a.2 R3b.1", "R3_B": "R3b.2 R3c.1", "N": "R3c.2 U1.2 R4a.1 C13.1", "R4MID": "R4a.2 R4b.1",
    "HOUT": "R4b.2 C13.2 U1.1 RS.1", "R1_A": "R1a.2 R1b.1", "R1_B": "R1b.2 R1c.1", "P": "R1c.2 U1.3 R2.1",
    "L": "RS.2 R2.2 K1.1", "LOAD+": "K1.7 J2.1 RGV.1", "VSENSE": "J2.2 RRET.1 RGI.1",
    "ISN": "RGI.2 RFI.1 U2.2", "ISENSE_RAW": "RFI.2 U2.1 RCI.1", "ISP": "RPI1.2 RPI2.1 U2.3",
    "ISENSE": "RCI.2 D1.2 D2.1 J1.7 U3.2 U3.5",
    "VLN": "RGV.2 RFV.1 U2.6", "VVL_RAW": "RFV.2 U2.7 RCV.1", "VLP": "RPV1.2 RPV2.1 U2.5", "VVL": "RCV.2 D3.2 D4.1 J1.8",
    "VTH_HI": "RT1.2 RT2.1 U3.3", "VTH_LO": "RT2.2 RT3.1 U3.6", "FAULT_N": "U3.1 U3.7 RPU1.2 CPU.1 U4.1 Q2.2", "Q1_S": "Q1.1 Q2.3",
    "FAULTED": "U4.3 U4.4 RLED1.1 RF1.1", "OK": "U4.6 U4.2 U4.9", "RESET_N": "RPU2.2 SW1.1 U4.5",
    "ENABLE": "J1.9 U4.10 RPD.1", "N3OUT": "U4.8 U4.12 U4.13", "DRIVE": "U4.11 Q1.2",
    "LED1_A": "RLED1.2 LED1.2", "FAULT_IN": "RF1.2 RF2.1 J1.10",
    "COIL_HI": "SW2.2 K1.2 D5.1 RLED2.1", "LED2_A": "RLED2.2 LED2.2", "COIL_LO": "K1.6 D5.2 LED2.1 Q1.3",
}
EXPECTED_NC = {"U5.10", "U5.2", "U5.6", "U5.7"}

# ====================================================================== checks
ERR = []
K = lambda p: (round(p[0], 2), round(p[1], 2))


def on_interior(p, a, b):
    if a[0] == b[0] == p[0]:
        return min(a[1], b[1]) < p[1] < max(a[1], b[1])
    if a[1] == b[1] == p[1]:
        return min(a[0], b[0]) < p[0] < max(a[0], b[0])
    return False


class UF:
    def __init__(self): self.p = {}
    def f(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]; a = self.p[a]
        return a
    def u(self, a, b): self.p[self.f(a)] = self.f(b)


uf = UF()
JUNCTIONS = {}


def sheet_geometry(key, wires, pin_pts, extra_pts, ncs):
    """pin_pts: {id: point}; extra_pts: [(id, point)] labels / power pins / sheet pins. Returns junction list."""
    ends = defaultdict(int)
    for a, b in wires:
        ends[a] += 1; ends[b] += 1
    conn_pts = defaultdict(list)          # point -> things attached (pins, labels, power)
    for i, p in pin_pts.items():
        conn_pts[p].append(i)
    for i, p in extra_pts:
        conn_pts[p].append(i)
    junc = set()
    allpts = set(ends) | set(conn_pts)
    for p in allpts:
        interior = [s for s in wires if on_interior(p, *s)]
        if interior:
            if any(not str(i).startswith(("lab", "pwr", "spin")) for i in conn_pts.get(p, [])) and ends[p] == 0:
                ERR.append(f"{key}: pin sitting in the middle of a wire at {p}")
            if ends[p] == 0 and conn_pts.get(p):
                ERR.append(f"{key}: label/power on wire interior at {p} ({conn_pts[p]})")
            if ends[p]:
                junc.add(p)
        n = ends[p] + sum(1 for i in conn_pts.get(p, []) if not str(i).startswith("lab"))
        if n >= 3:
            junc.add(p)
        for a, b in wires:
            if p == a or p == b or on_interior(p, a, b):
                uf.u((key, p), (key, a))
        for i in conn_pts.get(p, []):
            uf.u((key, p), i)
    # dangling wire ends / unconnected pins
    for p, n in ends.items():
        if n == 1 and not conn_pts.get(p) and not any(on_interior(p, *s) for s in wires):
            ERR.append(f"{key}: dangling wire end at {p}")
    for i, p in pin_pts.items():
        if p in ncs:
            continue
        others = [j for j in conn_pts[p] if j != i]
        if ends[p] == 0 and not others and not any(on_interior(p, *s) for s in wires):
            ERR.append(f"{key}: unconnected pin {i} at {p}")
    return sorted(junc)


PIN_OWNER = {}   # node id -> "REF.pin"
for sh in SHEETS:
    pin_pts, extra = {}, []
    for q in sh.parts:
        for num, (lx, ly) in LIB[q["sym"]].pins[q["unit"]].items():
            nid = ("pin", q["ref"], num)
            pin_pts[nid] = K((q["x"] + lx, q["y"] - ly))
            PIN_OWNER[nid] = f"{q['ref']}.{num}"
    for i, w in enumerate(sh.pwr):
        extra.append(((f"pwr{i}", sh.key), (w["x"], w["y"])))
        uf.u((f"pwr{i}", sh.key), ("PWR", w["net"]))
    for i, h in enumerate(sh.hls):
        extra.append(((f"lab{i}", sh.key), (h["x"], h["y"])))
        uf.u((f"lab{i}", sh.key), ("HL" if h["shape"] else "LL", sh.key, h["name"]))
    JUNCTIONS[sh.key] = sheet_geometry(sh.key, sh.wires, pin_pts, extra, set(sh.ncs))
# root: sheet pins
extra = []
for sh, x, y, w, h, pins in ROOT_SHEETS:
    for name, shape, side, py in pins:
        pt = (x if side == "left" else round(x + w, 2), py)
        nid = (f"spin:{sh.key}:{name}",)
        extra.append((nid, pt)); uf.u(nid, ("HL", sh.key, name))
    labels_in_sheet = {hh["name"] for hh in sh.hls if hh["shape"]}
    if labels_in_sheet != {p[0] for p in pins}:
        ERR.append(f"root: sheet {sh.key} pins {sorted(p[0] for p in pins)} != labels {sorted(labels_in_sheet)}")
JUNCTIONS["root"] = sheet_geometry("root", RW, {}, extra, set())

# compare with EXPECTED
groups = defaultdict(set)
for nid, owner in PIN_OWNER.items():
    groups[uf.f(nid)].add(owner)
got = {frozenset(g) for g in groups.values() if len(g) > 1}
want = {frozenset(v.split()) for v in EXPECTED.values()}
singles = {next(iter(g)) for g in groups.values() if len(g) == 1}
for g in want - got:
    name = [k for k, v in EXPECTED.items() if frozenset(v.split()) == g][0]
    ERR.append(f"net {name} not drawn as expected: want {sorted(g)}; drawn groups touching it: "
               f"{[sorted(x) for x in got if x & g]}")
for g in got - want:
    ERR.append(f"unexpected drawn net {sorted(g)}")
all_expected_pins = set(" ".join(EXPECTED.values()).split())
if singles - EXPECTED_NC:
    ERR.append(f"pins alone on a net: {sorted(singles - EXPECTED_NC)}")
if set(PIN_OWNER.values()) != all_expected_pins | EXPECTED_NC:
    ERR.append(f"pin set mismatch: missing {sorted((all_expected_pins | EXPECTED_NC) - set(PIN_OWNER.values()))}, "
               f"extra {sorted(set(PIN_OWNER.values()) - all_expected_pins - EXPECTED_NC)}")

# ---------------------------------------------------------------------- overlap check
def tbox(text, x, y, size, just):
    wdt = len(text) * CW * size
    hh = 0.6 * size
    if just == "left":
        return (x, y - hh, x + wdt, y + hh)
    if just == "right":
        return (x - wdt, y - hh, x, y + hh)
    return (x - wdt / 2, y - hh, x + wdt / 2, y + hh)


def inter(a, b, m=0.0):
    return a[0] < b[2] - m and b[0] < a[2] - m and a[1] < b[3] - m and b[1] < a[3] - m


def seg_box(a, b, bx, m=0.25):
    x1, y1, x2, y2 = bx[0] + m, bx[1] + m, bx[2] - m, bx[3] - m
    if x1 >= x2 or y1 >= y2:
        return False
    if a[1] == b[1]:
        return y1 < a[1] < y2 and min(a[0], b[0]) < x2 and max(a[0], b[0]) > x1
    return x1 < a[0] < x2 and min(a[1], b[1]) < y2 and max(a[1], b[1]) > y1


def display_ref(q):
    s = LIB[q["sym"]]
    return q["ref"] + ("ABCDE"[q["unit"] - 1] if len(s.pins) > 1 else "")


def sheet_items(sh):
    items = []   # (kind, owner, box, text)
    for q in sh.parts:
        x1, y1, x2, y2 = LIB[q["sym"]].bbox[q["unit"]]
        items.append(("body", id(q), (q["x"] + x1, q["y"] - y2, q["x"] + x2, q["y"] - y1), q["ref"]))
        items.append(("text", id(q), tbox(display_ref(q), q["ref_at"][0], q["ref_at"][1], FS, q["ref_at"][2]), display_ref(q)))
        if not q["hide_val"]:
            items.append(("text", id(q), tbox(q["val"], q["val_at"][0], q["val_at"][1], FS, q["val_at"][2]), q["val"]))
    for w in sh.pwr:
        x1, y1, x2, y2 = LIB[w["net"]].bbox[1]
        items.append(("body", id(w), (w["x"] + x1, w["y"] - y2, w["x"] + x2, w["y"] - y1), w["net"]))
        if w["net"] != "GND":
            ty = w["y"] + (3.81 if w["net"] == "-15V" else -3.81)
            items.append(("text", id(w), tbox(w["net"], w["x"], ty, FS, "center"), w["net"]))
    for h in sh.hls:
        L = len(h["name"]) * CW * FS + 1.5 * FS
        bx = (h["x"] - L, h["y"] - 0.75, h["x"], h["y"] + 0.75) if h["side"] == "left" else (h["x"], h["y"] - 0.75, h["x"] + L, h["y"] + 0.75)
        items.append(("text", id(h), bx, h["name"]))
    for n in sh.notes:
        items.append(("text", id(n), tbox(n["text"], n["x"], n["y"], n["size"], "left"), n["text"][:30]))
    return items


def overlap_check(key, items, wires):
    for i, a in enumerate(items):
        bx = a[2]
        if bx[0] < 12 or bx[1] < 12 or bx[2] > 285 or bx[3] > 198:
            ERR.append(f"{key}: outside the frame: {a[3]!r} {tuple(round(v, 1) for v in bx)}")
        if inter(bx, (176, 166, 290, 205)):
            ERR.append(f"{key}: in the title block: {a[3]!r}")
        for b in items[i + 1:]:
            if a[0] == "body" and b[0] == "body":
                continue
            if a[1] == b[1] and "body" in (a[0], b[0]):
                continue
            if inter(bx, b[2], 0.05):
                ERR.append(f"{key}: overlap {a[0]} {a[3]!r} / {b[0]} {b[3]!r}")
        for s in wires:
            if seg_box(s[0], s[1], bx):
                ERR.append(f"{key}: wire {s} crosses {a[0]} {a[3]!r}")


for sh in SHEETS:
    overlap_check(sh.key, sheet_items(sh), sh.wires)
root_items = []
for sh, x, y, w, h, pins in ROOT_SHEETS:
    root_items.append(("body", sh.key, (x, y, x + w, y + h), sh.name))
    root_items.append(("text", sh.key + "n", tbox(sh.name, x, y - 0.9, FS, "left"), sh.name))
for t, x, y, s, b in ROOT_NOTES:
    root_items.append(("text", t, tbox(t, x, y, s, "left"), t[:30]))
overlap_check("root", root_items, RW)

if ERR:
    print("\n".join(ERR[:80])); print(f"{len(ERR)} problem(s): nothing written"); sys.exit(1)


# ====================================================================== writer
def title_block(title, page, comment):
    return (f'(title_block (title "{title}") (date "{DATE}") (rev "A") (company "VestiG - open-source GVS headset")'
            f' (comment 1 "{comment}") (comment 2 "Sheet {page} of 6. Generated by hardware/gen_kicad_bench.py: edit the script, not this file."))')


def write_sheet(sh):
    used = sorted({q["sym"] for q in sh.parts} | {w["net"] for w in sh.pwr})
    path = f"/{ROOT_UUID}/{sh.sym_uuid}"
    out = [f'(kicad_sch (version 20230121) (generator eeschema)\n  (uuid {sh.uuid})\n  (paper "A4")\n  '
           + title_block(f"VestiG phase 2 bench - {sh.name}", sh.page, sh.title)
           + '\n  (lib_symbols\n' + "\n".join(LIB[s].lib for s in used) + '\n  )']
    for n in sh.notes:
        out.append(f'(text "{n["text"]}" (at {n["x"]} {n["y"]} 0) {eff(n["size"], "left", bold=n["bold"])} (uuid {U()}))')
    for q in sh.parts:
        rx, ry, rj = q["ref_at"]; vx, vy, vj = q["val_at"]
        rj = None if rj == "center" else rj; vj = None if vj == "center" else vj
        pins = " ".join(f'(pin "{num}" (uuid {U()}))' for num in LIB[q["sym"]].pins[q["unit"]])
        out.append(f'(symbol (lib_id "vestig:{q["sym"]}") (at {q["x"]} {q["y"]} 0) (unit {q["unit"]}) (in_bom yes) (on_board yes) (dnp no) (uuid {q["uuid"]})\n'
                   f'  (property "Reference" "{q["ref"]}" (at {rx} {ry} 0) {eff(justify=rj)})\n'
                   f'  (property "Value" "{q["val"]}" (at {vx} {vy} 0) {eff(justify=vj, hide=q["hide_val"])})\n'
                   f'  (property "Footprint" "" (at {q["x"]} {q["y"]} 0) {eff(hide=True)})\n'
                   f'  (property "Datasheet" "" (at {q["x"]} {q["y"]} 0) {eff(hide=True)})\n'
                   f'  {pins}\n  (instances (project "{PROJECT}" (path "{path}" (reference "{q["ref"]}") (unit {q["unit"]})))))')
    for w in sh.pwr:
        PWRN[0] += 1
        ref = f"#PWR{PWRN[0]:03d}"
        ty = w["y"] + (3.81 if w["net"] == "-15V" else -3.81)
        out.append(f'(symbol (lib_id "vestig:{w["net"]}") (at {w["x"]} {w["y"]} 0) (unit 1) (in_bom no) (on_board yes) (dnp no) (uuid {w["uuid"]})\n'
                   f'  (property "Reference" "{ref}" (at {w["x"]} {w["y"]} 0) {eff(hide=True)})\n'
                   f'  (property "Value" "{w["net"]}" (at {w["x"]} {ty} 0) {eff(hide=w["net"] == "GND")})\n'
                   f'  (property "Footprint" "" (at {w["x"]} {w["y"]} 0) {eff(hide=True)})\n'
                   f'  (property "Datasheet" "" (at {w["x"]} {w["y"]} 0) {eff(hide=True)})\n'
                   f'  (pin "1" (uuid {U()}))\n  (instances (project "{PROJECT}" (path "{path}" (reference "{ref}") (unit 1)))))')
    for h in sh.hls:
        ang, j = (180, "right") if h["side"] == "left" else (0, "left")
        if h["shape"]:
            out.append(f'(hierarchical_label "{h["name"]}" (shape {h["shape"]}) (at {h["x"]} {h["y"]} {ang}) {eff(justify=j)} (uuid {h["uuid"]}))')
        else:
            out.append(f'(label "{h["name"]}" (at {h["x"]} {h["y"]} {ang}) {eff(justify=j)} (uuid {h["uuid"]}))')
    for p in sh.ncs:
        out.append(f'(no_connect (at {p[0]} {p[1]}) (uuid {U()}))')
    for a, b in sh.wires:
        out.append(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid {U()}))')
    for x, y in JUNCTIONS[sh.key]:
        out.append(f'(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid {U()}))')
    return "\n".join(out) + "\n)\n"


def write_root():
    out = [f'(kicad_sch (version 20230121) (generator eeschema)\n  (uuid {ROOT_UUID})\n  (paper "A4")\n  '
           + title_block("VestiG phase 2 bench - overview", 1, "Single-channel GVS current source on a dummy load") + '\n  (lib_symbols)']
    for t, x, y, s, b in ROOT_NOTES:
        out.append(f'(text "{t}" (at {x} {y} 0) {eff(s, "left", bold=b)} (uuid {U()}))')
    for a, b in RW:
        out.append(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid {U()}))')
    for x, y in JUNCTIONS["root"]:
        out.append(f'(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid {U()}))')
    for sh, x, y, w, h, pins in ROOT_SHEETS:
        ps = []
        for name, shape, side, py in pins:
            px, ang, j = (x, 180, "left") if side == "left" else (round(x + w, 2), 0, "right")
            ps.append(f'  (pin "{name}" {shape} (at {px} {py} {ang}) {eff(justify=j)} (uuid {U()}))')
        out.append(f'(sheet (at {x} {y}) (size {w} {h}) (fields_autoplaced)\n'
                   f'  (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {sh.sym_uuid})\n'
                   f'  (property "Sheetname" "{sh.name}" (at {x} {round(y - 0.7, 2)} 0) {eff(justify="left bottom")})\n'
                   f'  (property "Sheetfile" "{sh.file}" (at {x} {round(y + h + 0.6, 2)} 0) {eff(justify="left top")})\n'
                   + "\n".join(ps) +
                   f'\n  (instances (project "{PROJECT}" (path "/{ROOT_UUID}" (page "{sh.page}")))))')
    out.append('(sheet_instances (path "/" (page "1")))')
    return "\n".join(out) + "\n)\n"


def balanced(s):
    d, ins = 0, False
    for ch in s:
        if ch == '"':
            ins = not ins
        elif not ins:
            d += ch == "("; d -= ch == ")"
            if d < 0:
                return False
    return d == 0 and not ins


PWRN = [0]
files = {sh.file: write_sheet(sh) for sh in sorted(SHEETS, key=lambda s: s.page)}
files["vestig_bench.kicad_sch"] = write_root()
for fn, txt in files.items():
    assert balanced(txt), fn
    open(os.path.join(OUT, fn), "w").write(txt)
json.dump({"meta": {"filename": "vestig_bench.kicad_pro", "version": 1}}, open(os.path.join(OUT, "vestig_bench.kicad_pro"), "w"), indent=2)
with open(os.path.join(OUT, "netlist_check.txt"), "w") as f:
    f.write("Nets drawn in the schematic (checked against EXPECTED in gen_kicad_bench.py)\n\n")
    for k in sorted(EXPECTED):
        f.write(f"{k}: {', '.join(EXPECTED[k].split())}\n")
    f.write(f"\nNot connected (NC flag): {', '.join(sorted(EXPECTED_NC))}\n")
n_parts = len({q["ref"] for sh in SHEETS for q in sh.parts})
print(f"{n_parts} parts, {len(EXPECTED)} nets, 6 sheets: connectivity matches the netlist, no dangling end, no overlap")

# geometry dump for the preview script
dump = {"root": {"wires": RW, "junctions": JUNCTIONS["root"], "items": [(k, b, t) for k, _, b, t in root_items],
                 "sheets": [(sh.name, x, y, w, h, [(n, side, py) for n, s, side, py in pins]) for sh, x, y, w, h, pins in ROOT_SHEETS],
                 "texts": [(t, x, y, s, "left") for t, x, y, s, b in ROOT_NOTES]}}
for sh in SHEETS:
    texts = []
    for q in sh.parts:
        texts.append((display_ref(q), *q["ref_at"][:2], FS, q["ref_at"][2]))
        if not q["hide_val"]:
            texts.append((q["val"], *q["val_at"][:2], FS, q["val_at"][2]))
    for w in sh.pwr:
        if w["net"] != "GND":
            texts.append((w["net"], w["x"], w["y"] + (3.81 if w["net"] == "-15V" else -3.81), FS, "center"))
    for h in sh.hls:
        texts.append(("<" + h["name"] if h["side"] == "left" else h["name"] + ">", h["x"], h["y"], FS, "right" if h["side"] == "left" else "left"))
    for n in sh.notes:
        texts.append((n["text"], n["x"], n["y"], n["size"], "left"))
    pins = []
    for q in sh.parts:
        for num, (lx, ly) in LIB[q["sym"]].pins[q["unit"]].items():
            pins.append((q["x"] + lx, q["y"] - ly))
    dump[sh.key] = {"wires": sh.wires, "junctions": JUNCTIONS[sh.key], "texts": texts, "pins": pins,
                    "bodies": [b for k, _, b, t in sheet_items(sh) if k == "body"], "ncs": sh.ncs, "name": sh.name}
json.dump(dump, open(os.path.join(HERE, "_sch_geometry.json"), "w"))
