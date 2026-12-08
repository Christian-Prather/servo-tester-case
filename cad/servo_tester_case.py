# Case for the Treedix 6-ch LCD servo tester (TRX10-0075, Amazon B0G3X138V7).
# Base tray (board on 4 M3 heat-set inserts) + snap-fit lid + 6 button plungers.
# Run headless from the repo root: tools/build.sh
#
# Board frame: x along the 83.1 edge (x=0 = port edge: switch/USB-C/terminal),
# PY = distance from the header edge (photo y). CAD y = BH - PY.
# XY positions were scaled from the listing's top-down photo (10.79 px/mm),
# ALL HEIGHTS ARE ESTIMATES until the board is calipered (see H_* below).
import os, sys, math
import FreeCAD as App
import Part, Mesh

ROOT = os.environ.get("SERVO_CASE_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "stl")
BUILD = os.path.join(ROOT, "build")
os.makedirs(BUILD, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(BUILD, "build.log"), "w")
def say(*a):
    s = " ".join(str(x) for x in a)
    print(s); LOG.write(s + "\n"); LOG.flush()

V = App.Vector
# ---------------------------------------------------------------- parameters
BW, BH, PCB_T = 83.1, 60.7, 1.6
HOLE_DX, HOLE_DY = 77.3, 54.8           # mounting hole spacing (photo est.)
HOLE_D = 3.2
# component heights above PCB top (ESTIMATES -> caliper these)
H_SLIDER_BODY = 7.0
H_LEVER_TIP = 12.0
H_BTN_BODY, H_BTN_TOP = 3.5, 8.0        # print test: 5.0 guess left the lid ~3 mm open
H_HEADER = 8.5
H_LCD = 3.5
H_TERM = 10.0
H_SWITCH = 6.0
H_USB = 3.2
UNDER = 2.5                             # pins/solder below the board

GAP, GAP_L = 0.5, 1.0                   # board edge -> cavity wall (L = port side)
FLOOR = 2.0
LIP, CLR, SKIRT = 1.6, 0.1, 1.6         # base lip | clearance | lid skirt (wall 3.3)
R_OUT = 4.0
TOP_T = 4.5                             # thick enough to recess the plunger seat
LID_CLR = 1.0                           # lid underside above tallest covered part

INS_D, INS_DEPTH, BOSS_D = 4.0, 6.7, 7.4  # ruthex RX-M3x5.7, one insert type

Z_BOARD = max(FLOOR + UNDER + 1.0, INS_DEPTH + 1.0)       # board bottom (7.7)
Z_TOP = Z_BOARD + PCB_T                                   # board top
Z_UNDER = Z_TOP + max(H_SLIDER_BODY, H_LCD, H_BTN_BODY) + LID_CLR  # lid underside
Z_LID = Z_UNDER + TOP_T
Z_SHOULDER = 6.0                         # base full wall top / skirt bottom
Z_LIPTOP = Z_SHOULDER + 8.0
# snap latch
TAB_W, SLOT_W, TAB_L = 10.0, 1.0, 10.0
BUMP, BUMP_W, ZC = 0.4, 5.6, Z_SHOULDER + 2.6
WIN_W = 6.6   # < 7 mm bridge when the lid prints upside down
# plunger
PL_STEM, PL_HOLE, PL_FLANGE = 6.0, 6.4, 8.5
PL_FL_H = 0.8                           # flange disc, flat bottom on the button (no nib)
PL_PROUD = 1.5                          # stem above the lid at nominal button height
PL_PLAY = 1.2                           # free lift before the cone hits its seat
# slider caps: stem rides in the slot, cross socket grips the lever blade
LEVER_W, LEVER_T = 1.6, 3.1             # flat lever tab: 1.6 across x 3.1 along the slot (photo, 43 px/mm)
CAP_FITS = (0.1, 0.2, 0.3)              # socket oversize, test set
CAP_FIT = 0.05                          # chosen: +0.1 fit best but a bit loose
SLOT_XW = 5.0                           # lid slot width
CAP_STEM = 4.4                          # square stem
CAP_W, CAP_L, CAP_H, CAP_GAP = 8.0, 7.0, 4.0, 0.5

SL_X = [18.6, 29.8, 40.9, 52.0, 63.1, 74.2]   # slider lever / button centres
SL_PY = (26.0, 39.4)                          # lever slot travel (PY)
SL_BODY_PY = (23.2, 42.9)
BTN_PY = 54.4

def Y(py): return BH - py

# --------------------------------------------------------------- helpers
def rbox(x0, y0, x1, y1, z0, h, r):
    b = Part.makeBox(x1 - x0, y1 - y0, h, V(x0, y0, z0))
    if r > 0.01:
        es = [e for e in b.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6]
        b = b.makeFillet(r, es)
    return b

def pbox(x0, py0, x1, py1, z0, z1):
    """box from photo coords (x, PY)"""
    ya, yb = sorted((Y(py0), Y(py1)))
    return Part.makeBox(x1 - x0, yb - ya, z1 - z0, V(x0, ya, z0))

def cut(a, b, what):
    r = a.cut(b)
    if r.isNull() or not r.isValid() or len(r.Solids) != 1:
        raise RuntimeError(f"cut failed: {what} solids={len(r.Solids)} valid={r.isValid()}")
    if abs(r.Volume - a.Volume) < 1e-6 and a.common(b).Volume > 1e-3:
        raise RuntimeError(f"cut did nothing: {what}")
    return r

def fuse(a, b):
    return a.fuse(b).removeSplitter()

# outline rectangles
IX0, IY0, IX1, IY1 = -GAP_L, -GAP, BW + GAP, BH + GAP            # cavity
LX0, LY0, LX1, LY1 = IX0 - LIP, IY0 - LIP, IX1 + LIP, IY1 + LIP  # lip outer
SX0, SY0, SX1, SY1 = LX0 - CLR, LY0 - CLR, LX1 + CLR, LY1 + CLR  # skirt inner
OX0, OY0, OX1, OY1 = SX0 - SKIRT, SY0 - SKIRT, SX1 + SKIRT, SY1 + SKIRT
W = LIP + CLR + SKIRT
r_in = max(R_OUT - W, 0.5)
r_lip = R_OUT - SKIRT - CLR
r_sk = R_OUT - SKIRT

# --------------------------------------------------------------- reference board
holes = [(BW / 2 + sx * HOLE_DX / 2, BH / 2 + sy * HOLE_DY / 2) for sx in (-1, 1) for sy in (-1, 1)]
pcb = rbox(0, 0, BW, BH, Z_BOARD, PCB_T, 2.5)
for hx, hy in holes:
    pcb = pcb.cut(Part.makeCylinder(HOLE_D / 2, 5, V(hx, hy, Z_BOARD - 1)))
comps = {
    "header": pbox(11.7, 0.0, 27.3, 7.6, Z_TOP, Z_TOP + H_HEADER),
    "switch": pbox(-0.3, 7.7, 6.1, 21.0, Z_TOP, Z_TOP + H_SWITCH),
    "usbc": pbox(-0.5, 24.0, 7.5, 32.9, Z_TOP, Z_TOP + H_USB),
    "terminal": pbox(-0.1, 36.0, 9.2, 46.8, Z_TOP, Z_TOP + H_TERM),
    "mcu": pbox(32.0, 3.7, 41.8, 13.4, Z_TOP, Z_TOP + 1.2),
    "lcd": pbox(46.7, 1.9, 75.2, 15.6, Z_TOP, Z_TOP + H_LCD),
    "under": pbox(0.5, 0.5, BW - 0.5, BH - 0.5, Z_BOARD - UNDER, Z_BOARD),
}
for hx, hy in holes:   # mounting pads carry no pins underneath
    comps["under"] = comps["under"].cut(Part.makeCylinder(BOSS_D / 2 + 0.2, 10, V(hx, hy, Z_BOARD - 5)))
for i, x in enumerate(SL_X):
    comps[f"slider{i+1}"] = pbox(x - 3.2, SL_BODY_PY[0], x + 3.2, SL_BODY_PY[1], Z_TOP, Z_TOP + H_SLIDER_BODY)
    comps[f"lever{i+1}"] = pbox(x - 1.0, SL_PY[0], x + 1.0, SL_PY[0] + 2.0, Z_TOP, Z_TOP + H_LEVER_TIP)
    comps[f"button{i+1}"] = pbox(x - 3.5, BTN_PY - 3.0, x + 3.5, BTN_PY + 3.0, Z_TOP, Z_TOP + H_BTN_BODY)
    comps[f"btnact{i+1}"] = Part.makeCylinder(1.75, H_BTN_TOP - H_BTN_BODY, V(x, Y(BTN_PY), Z_TOP + H_BTN_BODY))

# --------------------------------------------------------------- base
base = rbox(OX0, OY0, OX1, OY1, 0, Z_SHOULDER, R_OUT)
base = fuse(base, rbox(LX0, LY0, LX1, LY1, Z_SHOULDER, Z_LIPTOP - Z_SHOULDER, r_lip))
base = cut(base, rbox(IX0, IY0, IX1, IY1, FLOOR, 50, r_in), "cavity")
for hx, hy in holes:
    boss = Part.makeCylinder(BOSS_D / 2, Z_BOARD - FLOOR + 0.01, V(hx, hy, FLOOR - 0.01))
    base = fuse(base, boss.common(rbox(IX0 - 1, IY0 - 1, IX1 + 1, IY1 + 1, 0, 50, 0)))
for hx, hy in holes:
    base = cut(base, Part.makeCylinder(INS_D / 2, INS_DEPTH + 0.01, V(hx, hy, Z_BOARD - INS_DEPTH)), "insert pilot")

# latch positions: (wall, along-coordinate)
LATCHES = [("back", 40.0), ("back", 66.0), ("front", 25.0), ("front", 60.0), ("right", BH / 2)]

def bump_solid(wall, s):
    # trapezoid profile in (n outward, z): 45deg underside, lead-in on top
    prof = [(-0.3, ZC - 0.9), (BUMP, ZC - 0.2), (BUMP, ZC + 0.1), (-0.3, ZC + 1.425)]  # 45deg under, ~27deg lead-in; starts 0.3 inside the lip
    if wall in ("back", "front"):
        yface = LY1 if wall == "back" else LY0
        sgn = 1 if wall == "back" else -1
        pts = [V(s - BUMP_W / 2, yface + sgn * n, z) for n, z in prof]
        f = Part.Face(Part.makePolygon(pts + [pts[0]]))
        return f.extrude(V(BUMP_W, 0, 0))
    xface = LX1
    pts = [V(xface + n, s - BUMP_W / 2, z) for n, z in prof]
    f = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return f.extrude(V(0, BUMP_W, 0))

for wall, s in LATCHES:
    base = fuse(base, bump_solid(wall, s))

# port-side notches (open at top, from the shoulder up)
USB_PY = (22.0, 34.4)
TERM_PY = (35.4, 47.6)
for (p0, p1), nm in ((USB_PY, "usb"), (TERM_PY, "terminal")):
    base = cut(base, pbox(OX0 - 1, p0, IX0 + 0.5, p1, Z_SHOULDER, 50), nm + " notch")

# --------------------------------------------------------------- lid
lid = rbox(OX0, OY0, OX1, OY1, Z_SHOULDER, Z_LID - Z_SHOULDER, R_OUT)
lid = cut(lid, rbox(SX0, SY0, SX1, SY1, Z_SHOULDER - 1, Z_UNDER - Z_SHOULDER + 1, r_sk), "lid hollow")
for (p0, p1), nm in ((USB_PY, "usb"), (TERM_PY, "terminal")):
    lid = cut(lid, pbox(OX0 - 1, p0, SX0 + 0.5, p1, Z_SHOULDER - 1, Z_UNDER), nm + " skirt notch")

def through(x0, py0, x1, py1, ch=0.0, what=""):
    """opening through the top plate; optional 45deg chamfer on the top face"""
    global lid
    t = pbox(x0, py0, x1, py1, Z_UNDER - 1, Z_LID + 1)
    lid = cut(lid, t, what)
    if ch > 0:
        ya, yb = sorted((Y(py0), Y(py1)))
        lo = Part.Face(Part.makePolygon([V(x0, ya, Z_LID - ch), V(x1, ya, Z_LID - ch), V(x1, yb, Z_LID - ch), V(x0, yb, Z_LID - ch), V(x0, ya, Z_LID - ch)]))
        hi_w = Part.makePolygon([V(x0 - ch - .3, ya - ch - .3, Z_LID + .3), V(x1 + ch + .3, ya - ch - .3, Z_LID + .3), V(x1 + ch + .3, yb + ch + .3, Z_LID + .3), V(x0 - ch - .3, yb + ch + .3, Z_LID + .3), V(x0 - ch - .3, ya - ch - .3, Z_LID + .3)])
        lo_w = lo.OuterWire
        loft = Part.makeLoft([lo_w, hi_w], True)
        lid = cut(lid, loft, what + " chamfer")

through(10.2, -0.5, 28.8, 8.6, 0.8, "header window")  # 6 plugs up to 2.9 wide + 0.9/side
through(49.5, 2.5, 75.0, 15.0, 0.8, "lcd window")
through(IX0, 7.2, 6.8, 21.5, 0.8, "switch window")
through(IX0, TERM_PY[0], 10.0, TERM_PY[1], 0.0, "terminal top")
lid = cut(lid, Part.makeCylinder(1.25, 10, V(28.8, Y(18.2), Z_UNDER - 1)), "led")
for i, x in enumerate(SL_X):
    through(x - SLOT_XW / 2, SL_PY[0] + 1.0 - CAP_STEM / 2 - 0.3, x + SLOT_XW / 2,
            SL_PY[1] - 1.0 + CAP_STEM / 2 + 0.3, 0.8, f"slot{i+1}")

# plunger holes: counterbore from the underside up to the flange's top
# travel limit, then a 45deg cone (prints as a roof) down to the stem hole
SEAT_D = PL_FLANGE + 0.4
SEAT_Z0 = Z_TOP + H_BTN_TOP + PL_FL_H + PL_PLAY         # counterbore top
SEAT_Z1 = SEAT_Z0 + (SEAT_D - PL_HOLE) / 2
assert SEAT_Z1 + 1.2 <= Z_LID, "top plate too thin over the plunger seat"
for x in SL_X:
    c = V(x, Y(BTN_PY), 0)
    lid = cut(lid, Part.makeCylinder(PL_HOLE / 2, 20, V(c.x, c.y, Z_UNDER - 1)), "plunger hole")
    lid = cut(lid, Part.makeCylinder(SEAT_D / 2, SEAT_Z0 - Z_UNDER + 1, V(c.x, c.y, Z_UNDER - 1)), "plunger counterbore")
    lid = cut(lid, Part.makeCone(SEAT_D / 2, PL_HOLE / 2, SEAT_Z1 - SEAT_Z0, V(c.x, c.y, SEAT_Z0)), "plunger seat")

# snap tabs: two slots + a window per latch
def tab_cuts(wall, s):
    sh = []
    zb, zt = Z_SHOULDER - 1, Z_SHOULDER + TAB_L
    if wall in ("back", "front"):
        y0, y1 = (SY1 - 0.5, OY1 + 1) if wall == "back" else (OY0 - 1, SY0 + 0.5)
        for xs in (s - TAB_W / 2 - SLOT_W, s + TAB_W / 2):
            sh.append(Part.makeBox(SLOT_W, y1 - y0, zt - zb, V(xs, y0, zb)))
        sh.append(Part.makeBox(WIN_W, y1 - y0, 1.9, V(s - WIN_W / 2, y0, ZC - 0.8)))
    else:
        x0, x1 = SX1 - 0.5, OX1 + 1
        for ys in (s - TAB_W / 2 - SLOT_W, s + TAB_W / 2):
            sh.append(Part.makeBox(x1 - x0, SLOT_W, zt - zb, V(x0, ys, zb)))
        sh.append(Part.makeBox(x1 - x0, WIN_W, 1.9, V(x0, s - WIN_W / 2, ZC - 0.8)))
    return sh

for wall, s in LATCHES:
    for t in tab_cuts(wall, s):
        lid = cut(lid, t, f"tab {wall}")

# --------------------------------------------------------------- plungers
plungers = []
z_btn = Z_TOP + H_BTN_TOP
for x in SL_X:
    cx, cy = x, Y(BTN_PY)
    z_fl = z_btn                               # flat flange bottom sits on the button
    fl_h = PL_FL_H
    cone_h = (PL_FLANGE - PL_STEM) / 2         # 45deg
    p = Part.makeCylinder(PL_FLANGE / 2, fl_h, V(cx, cy, z_fl))
    p = fuse(p, Part.makeCone(PL_FLANGE / 2, PL_STEM / 2, cone_h, V(cx, cy, z_fl + fl_h)))
    p = fuse(p, Part.makeCylinder(PL_STEM / 2, Z_LID + PL_PROUD - (z_fl + fl_h), V(cx, cy, z_fl + fl_h)))
    plungers.append(p)

# --------------------------------------------------------------- slider caps
def cross(w, t, h, z0, cx, cy):
    a = Part.makeBox(w, t, h, V(cx - w / 2, cy - t / 2, z0))
    b = Part.makeBox(t, w, h, V(cx - t / 2, cy - w / 2, z0))
    return a.fuse(b).removeSplitter()

Z_STEM0 = Z_TOP + H_SLIDER_BODY + 0.5                  # stem bottom over the pot body
def make_cap(cx, cy, fit, grooves=0):
    zb = Z_LID + CAP_GAP
    c = rbox(cx - CAP_W / 2, cy - CAP_L / 2, cx + CAP_W / 2, cy + CAP_L / 2, zb, CAP_H, 1.5)
    c = fuse(c, Part.makeBox(CAP_STEM, CAP_STEM, zb - Z_STEM0 + 0.01, V(cx - CAP_STEM / 2, cy - CAP_STEM / 2, Z_STEM0)))
    sw, sl = LEVER_W + fit, LEVER_T + fit              # rectangular socket, long side along the slot
    c = cut(c, Part.makeBox(sw, sl, zb + CAP_H - 1.2 - Z_STEM0 + 1, V(cx - sw / 2, cy - sl / 2, Z_STEM0 - 1)), "cap socket")
    for g in range(grooves):                            # size marks on the +x side
        gy = cy + (g - (grooves - 1) / 2) * 1.6
        c = cut(c, Part.makeBox(0.8, 0.6, CAP_H - 1.0, V(cx + CAP_W / 2 - 0.5, gy - 0.3, zb + 1.0)), "cap mark")
    return c

lever_mid = (SL_PY[0] + 1.0 + SL_PY[1] - 1.0) / 2
caps = [make_cap(x, Y(lever_mid), CAP_FIT) for x in SL_X]

# --------------------------------------------------------------- checks
ok = True
def chk(cond, msg):
    global ok
    say(("PASS " if cond else "FAIL ") + msg)
    ok = ok and cond

for nm, s in (("base", base), ("lid", lid), ("plunger1", plungers[0])):
    bb = s.BoundBox
    say(f"{nm}: valid={s.isValid()} solids={len(s.Solids)} vol={s.Volume/1000:.1f}cm3 "
        f"bbox={bb.XLength:.1f}x{bb.YLength:.1f}x{bb.ZLength:.1f}")
    chk(s.isValid() and len(s.Solids) == 1, f"{nm} single valid solid")

pcb_all = pcb
chk(base.common(lid).Volume < 1e-3, f"base/lid overlap {base.common(lid).Volume:.4f}")
chk(lid.common(pcb).Volume < 1e-3, "lid vs pcb")
base_pcb = base.common(pcb).Volume
chk(base_pcb < 1e-3, f"base vs pcb {base_pcb:.4f}")
for nm, c in comps.items():
    if nm.startswith("lever"):
        continue  # levers pass through the slots by design
    for pn, part in (("base", base), ("lid", lid)):
        v = part.common(c).Volume
        if v > 1e-3:
            chk(False, f"{pn} hits {nm} ({v:.3f} mm3)")
for i, p in enumerate(plungers):
    chk(p.common(lid).Volume < 1e-3, f"plunger{i+1} vs lid")
    chk(p.common(comps[f"slider{i+1}"]).Volume < 1e-3, f"plunger{i+1} vs slider")
# lever slot: lever box (moved along travel) must sit inside the slot opening
for i, x in enumerate(SL_X):
    for py in (SL_PY[0], SL_PY[1] - 2.0):
        lev = pbox(x - 1.0, py, x + 1.0, py + 2.0, Z_TOP, Z_TOP + H_LEVER_TIP)
        chk(lev.common(lid).Volume < 1e-3, f"lever{i+1} @PY{py:.1f} clears lid")
# slider caps over the full lever travel: clear lid, slider body, neighbours
for i, x in enumerate(SL_X):
    for py_c in (SL_PY[0] + 1.0, SL_PY[1] - 1.0):
        cp = make_cap(x, Y(py_c), CAP_FIT)
        chk(cp.common(lid).Volume < 1e-3, f"cap{i+1} @PY{py_c:.1f} clears lid")
        chk(cp.common(comps[f"slider{i+1}"]).Volume < 1e-3, f"cap{i+1} @PY{py_c:.1f} clears pot body")
say(f"cap socket depth {Z_LID + CAP_GAP + CAP_H - 1.2 - Z_STEM0:.1f} mm from stem bottom (z {Z_STEM0:.1f}); "
    f"lever tip estimate z {Z_TOP + H_LEVER_TIP:.1f}")
# plunger travel: seated on the button with PL_PLAY of lift before the cone seats
for i, p in enumerate(plungers):
    up = p.copy(); up.translate(V(0, 0, PL_PLAY - 0.05))
    chk(up.common(lid).Volume < 1e-3, f"plunger{i+1} lifts {PL_PLAY - 0.05:.2f} free")
    up2 = p.copy(); up2.translate(V(0, 0, PL_PLAY + 0.3))
    chk(up2.common(lid).Volume > 1e-3, f"plunger{i+1} captive (seat stops it)")
# servo plugs: 6 housings side by side on the header (2.54 pitch), wires up
hcx = (11.7 + 27.3) / 2
for pw in (2.54, 2.9):
    hit = 0.0
    for i in range(6):
        x0 = hcx + (i - 2.5) * 2.54 - pw / 2
        plug = Part.makeBox(pw, 7.9, 14.0 + 20, V(x0, Y(3.8) - 3.95, Z_TOP + 2.5))
        hit += lid.common(plug).Volume
    chk(hit < 1e-3, f"6 servo plugs {pw} wide pass the header window ({hit:.3f} mm3)")
say(f"stack: floor 0..{FLOOR}, board {Z_BOARD:.1f}..{Z_TOP:.1f}, lid underside {Z_UNDER:.1f}, top {Z_LID:.1f}")
say(f"lever tip proud of lid top: {Z_TOP + H_LEVER_TIP - Z_LID:+.1f} mm")
say(f"plunger proud: {PL_PROUD} mm, button actuator top z {z_btn:.1f}")
say(f"screw M3x6 into insert: grip {PCB_T} engagement {6 - PCB_T:.1f} (insert 3..6.5)")
chk(3 <= 6 - PCB_T <= 6.5, "M3x6 engagement")
# latch strain (cantilever, deflection = bump + clr)
eps = 1.5 * SKIRT * (BUMP + CLR) / TAB_L ** 2
say(f"latch tab strain {eps*100:.2f}% (PLA keep < 1.5%)")
chk(eps < 0.015, "latch strain")

# --------------------------------------------------------------- export
def export(shape, name, flip=False):
    s = shape.copy()
    if flip:
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    bb = s.BoundBox
    s.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, 0))
    m = Mesh.Mesh(s.tessellate(0.03))
    m.translate(0, 0, -m.BoundBox.ZMin)
    assert abs(m.BoundBox.ZMin) < 1e-6
    p = os.path.join(OUT, name)
    m.write(p)
    say(f"wrote {p} ({m.CountFacets} facets, h={m.BoundBox.ZLength:.1f})")

# plunger printed stem-top down: the 45deg flange cone then grows outward upward
export(base, "servo_tester_base.stl")
export(lid, "servo_tester_lid.stl", flip=True)
pl = plungers[0].copy()
pl.translate(V(-plungers[0].BoundBox.Center.x, -plungers[0].BoundBox.Center.y, 0))
plset = None
for i in range(6):
    q = pl.copy(); q.translate(V((i % 3) * 12.0, (i // 3) * 12.0, 0))
    plset = q if plset is None else plset.fuse(q)
export(plset, "servo_tester_plunger_x6.stl", flip=True)
# caps print top face down, stem + socket open upward
for fit in CAP_FITS:
    export(make_cap(0, 0, fit), f"servo_tester_slider_cap_fit{int(fit*100):02d}.stl", flip=True)
capset = None
for k, fit in enumerate(CAP_FITS):
    q = make_cap(k * 12.0, 0, fit, grooves=k + 1)
    capset = q if capset is None else capset.fuse(q)
export(capset, "servo_tester_slider_cap_testset.stl", flip=True)
capx6 = None
for i in range(6):
    q = make_cap((i % 3) * 12.0, (i // 3) * 11.0, CAP_FIT)
    capx6 = q if capx6 is None else capx6.fuse(q)
export(capx6, "servo_tester_slider_cap_x6.stl", flip=True)

doc = App.newDocument("ServoTesterCase")
for nm, s in (("Base", base), ("Lid", lid)):
    doc.addObject("Part::Feature", nm).Shape = s
for i, p in enumerate(plungers):
    doc.addObject("Part::Feature", f"Plunger{i+1}").Shape = p
for i, c in enumerate(caps):
    doc.addObject("Part::Feature", f"SliderCap{i+1}").Shape = c
doc.addObject("Part::Feature", "Board_ref").Shape = Part.makeCompound([pcb] + list(comps.values()))
doc.saveAs(os.path.join(ROOT, "cad", "servo_tester_case.FCStd"))
for nm, s in (("base", base), ("lid", lid), ("pcb", pcb)):
    s.exportBrep(os.path.join(BUILD, nm + ".brep"))
Part.makeCompound(list(comps.values())).exportBrep(os.path.join(BUILD, "comps.brep"))
Part.makeCompound(plungers).exportBrep(os.path.join(BUILD, "plungers.brep"))
for nm, s in (("base", base), ("lid", lid), ("board", Part.makeCompound([pcb] + [c for k, c in comps.items() if k != "under"])),
              ("plungers", Part.makeCompound(plungers + caps))):
    Mesh.Mesh(s.tessellate(0.05)).write(os.path.join(BUILD, f"asm_{nm}.stl"))
say("ALL CHECKS PASS" if ok else "SOME CHECKS FAILED")
say("BUILD DONE")
