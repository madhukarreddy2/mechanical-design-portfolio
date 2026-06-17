# ============================================================================
#  HIGHWAY MACHINERY GEARBOX  -  full two-stage helical/spur reduction unit
#  Models EVERY component: involute gears, stepped shafts, rolling bearings,
#  split housing, bearing caps, oil seals, parallel keys, circlips, bolts,
#  breather/drain plugs, sight glass and gaskets.
#  Headless build with FreeCAD Part API  ->  saves an FCStd assembly.
#  Run:  freecadcmd.exe gearbox_highway.py
# ============================================================================
import FreeCAD as App
import Part
import math
from FreeCAD import Vector, Rotation, Placement

DOC = App.newDocument("Gearbox_Highway")

# ---- registry so the GUI renderer can colour each part -------------------
COLORS = {}   # label -> (r,g,b)
def add(shape, label, color):
    o = DOC.addObject("Part::Feature", label)
    o.Shape = shape
    COLORS[label] = color
    return o

STEEL   = (0.62, 0.64, 0.67)
GEARCLR = (0.80, 0.78, 0.55)
CAST    = (0.40, 0.45, 0.50)
CASTTOP = (0.47, 0.52, 0.57)
BRONZE  = (0.72, 0.55, 0.34)
SEALCLR = (0.15, 0.15, 0.17)
BOLTCLR = (0.30, 0.31, 0.33)
GASKET  = (0.20, 0.55, 0.30)
COPPER  = (0.78, 0.45, 0.20)

# ============================================================================
#  1. INVOLUTE SPUR GEAR  (axis = Z, built in XY plane then extruded)
# ============================================================================
def inv(a):                      # involute function
    return math.tan(a) - a

def gear_blank(module, z, width, pa_deg=20.0, bore=0.0, key_w=0.0, key_h=0.0,
               hub_d=0.0, hub_w=0.0):
    a   = math.radians(pa_deg)
    r   = module * z / 2.0       # pitch radius
    rb  = r * math.cos(a)        # base radius
    ra  = r + module             # addendum (tip) radius
    rf  = r - 1.25 * module      # dedendum (root) radius
    inva = inv(a)
    half = math.pi / (2.0 * z)   # half tooth angle at pitch

    def delta(rho):              # angular offset of a flank point at radius rho
        if rho <= rb:
            return half + inva
        arho = math.acos(max(-1.0, min(1.0, rb / rho)))
        return half + inva - inv(arho)

    NF = 12                      # flank samples
    pts = []
    rlo = max(rf, rb * 0.999)
    radii = [rf] + [rlo + (ra - rlo) * i / (NF - 1) for i in range(NF)]
    for i in range(z):
        base = i * 2.0 * math.pi / z
        # right flank  (root -> tip)
        for rho in radii:
            ang = base - delta(rho)
            pts.append(Vector(rho * math.cos(ang), rho * math.sin(ang), 0))
        # tip arc
        dtip = delta(ra)
        for t in range(1, 4):
            ang = base - dtip + (2 * dtip) * t / 4.0
            pts.append(Vector(ra * math.cos(ang), ra * math.sin(ang), 0))
        # left flank  (tip -> root)
        for rho in reversed(radii):
            ang = base + delta(rho)
            pts.append(Vector(rho * math.cos(ang), rho * math.sin(ang), 0))
        # root arc to next tooth
        nb = (i + 1) * 2.0 * math.pi / z
        a0 = base + (half + inva)
        a1 = nb - (half + inva)
        for t in range(1, 4):
            ang = a0 + (a1 - a0) * t / 4.0
            pts.append(Vector(rf * math.cos(ang), rf * math.sin(ang), 0))
    pts.append(pts[0])
    face = Part.Face(Part.makePolygon(pts))
    solid = face.extrude(Vector(0, 0, width))

    if hub_d > 0 and hub_w > 0:
        hub = Part.makeCylinder(hub_d / 2.0, hub_w, Vector(0, 0, width))
        solid = solid.fuse(hub)
    if bore > 0:
        hole = Part.makeCylinder(bore / 2.0, width + hub_w + 2,
                                 Vector(0, 0, -1))
        solid = solid.cut(hole)
        if key_w > 0:                       # keyway in the bore
            ks = Part.makeBox(key_w, key_h, width + hub_w + 4,
                              Vector(-key_w / 2.0, bore / 2.0 - 0.4, -2))
            solid = solid.cut(ks)
    # lighten with bored holes for the big gears
    if r > 80:
        pcd = (rf + (bore / 2.0 if bore else 20)) / 2.0
        for k in range(6):
            ang = k * math.pi / 3.0
            h = Part.makeCylinder(r * 0.16, width + 4,
                                  Vector(pcd * math.cos(ang),
                                         pcd * math.sin(ang), -2))
            solid = solid.cut(h)
    return solid.removeSplitter(), r, ra

def place_gear(solid, center_x, center_z, y_center, width):
    """rotate gear axis Z->Y and move to (cx, y, cz)."""
    s = solid.copy()
    s.Placement = Placement(Vector(0, 0, 0), Rotation(Vector(1, 0, 0), -90))
    s.translate(Vector(center_x, y_center - width / 2.0, center_z))
    return s

# ============================================================================
#  2. STEPPED SHAFT  (axis = Y)
# ============================================================================
def shaft(segments, cx, cz, y0, keyways=None):
    """segments = list of (diameter, length). keyways = list of (y_pos,w,l,d)."""
    y = y0
    parts = []
    for d, L in segments:
        cyl = Part.makeCylinder(d / 2.0, L, Vector(cx, y, cz),
                                Vector(0, 1, 0))
        parts.append(cyl)
        y += L
    sh = parts[0]
    for p in parts[1:]:
        sh = sh.fuse(p)
    if keyways:
        for (yp, w, L, d) in keyways:
            ks = Part.makeBox(w, L, d, Vector(cx - w / 2.0, yp, cz + d / 2.0))
            # round the ends
            r1 = Part.makeCylinder(w / 2.0, d, Vector(cx, yp, cz + d / 2.0),
                                   Vector(0, 0, 1))
            r2 = Part.makeCylinder(w / 2.0, d, Vector(cx, yp + L, cz + d / 2.0),
                                   Vector(0, 0, 1))
            ks = ks.fuse(r1).fuse(r2)
            sh = sh.cut(ks)
    return sh.removeSplitter(), y

# ============================================================================
#  3. ROLLING BEARING  (outer race + inner race + ball set)
# ============================================================================
def bearing(bore, od, width, cx, cz, y, balls=12):
    outer = Part.makeCylinder(od / 2.0, width, Vector(cx, y, cz),
                              Vector(0, 1, 0))
    outer = outer.cut(Part.makeCylinder((od / 2.0) - width * 0.28, width + 2,
                      Vector(cx, y - 1, cz), Vector(0, 1, 0)))
    inner = Part.makeCylinder((bore / 2.0) + width * 0.28, width,
                              Vector(cx, y, cz), Vector(0, 1, 0))
    inner = inner.cut(Part.makeCylinder(bore / 2.0, width + 2,
                      Vector(cx, y - 1, cz), Vector(0, 1, 0)))
    races = outer.fuse(inner)
    rb = (bore + od) / 4.0
    br = width * 0.30
    ball_solid = None
    for k in range(balls):
        ang = k * 2.0 * math.pi / balls
        b = Part.makeSphere(br, Vector(cx + rb * math.cos(ang),
                                       y + width / 2.0,
                                       cz + rb * math.sin(ang)))
        ball_solid = b if ball_solid is None else ball_solid.fuse(b)
    return races.removeSplitter(), ball_solid

# ============================================================================
#  4. SPLIT HOUSING  (lower + upper) with bearing bores, feet, flanges
# ============================================================================
def make_housing(bx, bz0, bz1, by0, by1, wall, bores):
    """hollow box; split horizontally; returns (lower, upper)."""
    xo = bx + wall
    outer = Part.makeBox(2 * xo, (by1 - by0) + 2 * wall, (bz1 - bz0) + 2 * wall,
                         Vector(-xo, by0 - wall, bz0 - wall))
    cav = Part.makeBox(2 * bx, (by1 - by0), (bz1 - bz0),
                       Vector(-bx, by0, bz0))
    shell = outer.cut(cav)
    # bearing bores through the two Y end walls
    for (cx, cz, d) in bores:
        for yw in (by0 - wall - 1, by1 - 1):
            bore = Part.makeCylinder(d / 2.0, wall + 2, Vector(cx, yw, cz),
                                     Vector(0, 1, 0))
            shell = shell.cut(bore)
    # mounting feet
    foot_z = bz0 - wall
    for sx in (-1, 1):
        foot = Part.makeBox(wall * 1.6, (by1 - by0) + 2 * wall, wall,
                            Vector(sx * xo - (wall * 0.0 if sx > 0 else wall * 1.6),
                                   by0 - wall, foot_z - wall))
        shell = shell.fuse(foot)
        for fy in (by0 + 10, by1 - 10):
            hole = Part.makeCylinder(7, wall + 4,
                                     Vector(sx * (xo + wall * 0.8 - wall * 0.8),
                                            fy, foot_z - wall - 2),
                                     Vector(0, 0, 1))
    split_z = (bz0 + bz1) / 2.0
    big = 4000
    cut_low = Part.makeBox(big, big, split_z - (bz0 - wall) + big * 0,
                           Vector(-big / 2, by0 - wall - big * 0, bz0 - wall))
    # simpler half-spaces
    lower_box = Part.makeBox(3 * xo, (by1 - by0) + 4 * wall, split_z - (bz0 - wall),
                             Vector(-1.5 * xo, by0 - 2 * wall, bz0 - wall))
    upper_box = Part.makeBox(3 * xo, (by1 - by0) + 4 * wall, (bz1 + wall) - split_z,
                             Vector(-1.5 * xo, by0 - 2 * wall, split_z))
    lower = shell.common(lower_box)
    upper = shell.common(upper_box)
    # flange ledges at the split
    flg = Part.makeBox(2 * xo + 2 * wall, (by1 - by0) + 2 * wall, wall * 0.6,
                       Vector(-xo - wall, by0 - wall, split_z - wall * 0.3))
    flg = flg.cut(Part.makeBox(2 * bx, (by1 - by0), wall * 2,
                  Vector(-bx, by0, split_z - wall)))
    lower = lower.fuse(flg.common(lower_box))
    upper = upper.fuse(flg.common(upper_box))
    return lower.removeSplitter(), upper.removeSplitter(), split_z

# ============================================================================
#  5. SMALL STANDARD PARTS
# ============================================================================
def end_cap(d_out, bore, y, cx, cz, thick=14):
    cap = Part.makeCylinder(d_out / 2.0, thick, Vector(cx, y, cz),
                            Vector(0, 1, 0))
    if bore > 0:
        cap = cap.cut(Part.makeCylinder(bore / 2.0, thick + 2,
                      Vector(cx, y - 1, cz), Vector(0, 1, 0)))
    for k in range(6):
        ang = k * math.pi / 3.0
        rb = d_out / 2.0 - 9
        h = Part.makeCylinder(3.5, thick + 2,
                              Vector(cx + rb * math.cos(ang), y - 1,
                                     cz + rb * math.sin(ang)), Vector(0, 1, 0))
        cap = cap.cut(h)
    return cap.removeSplitter()

def oil_seal(d_out, bore, y, cx, cz, w=8):
    s = Part.makeCylinder(d_out / 2.0, w, Vector(cx, y, cz), Vector(0, 1, 0))
    s = s.cut(Part.makeCylinder(bore / 2.0, w + 2, Vector(cx, y - 1, cz),
              Vector(0, 1, 0)))
    return s

def key_block(w, h, L, cx, cz, y, axis_offset):
    k = Part.makeBox(w, L, h, Vector(cx - w / 2.0, y, cz + axis_offset))
    r1 = Part.makeCylinder(w / 2.0, h, Vector(cx, y, cz + axis_offset),
                           Vector(0, 0, 1))
    r2 = Part.makeCylinder(w / 2.0, h, Vector(cx, y + L, cz + axis_offset),
                           Vector(0, 0, 1))
    return k.fuse(r1).fuse(r2).removeSplitter()

def circlip(d_shaft, y, cx, cz, t=3):
    ring = Part.makeCylinder(d_shaft / 2.0 + 4, t, Vector(cx, y, cz),
                             Vector(0, 1, 0))
    ring = ring.cut(Part.makeCylinder(d_shaft / 2.0, t + 2,
                    Vector(cx, y - 1, cz), Vector(0, 1, 0)))
    gap = Part.makeBox(d_shaft, t + 2, 6, Vector(cx - d_shaft / 2.0, y - 1,
                       cz + d_shaft / 2.0 - 1))
    return ring.cut(gap)

def hex_bolt(d, L, cx, cy, cz, axis=Vector(0, 0, 1)):
    shank = Part.makeCylinder(d / 2.0, L, Vector(cx, cy, cz), axis)
    hd = Part.makePrism if False else None
    head = Part.makeCylinder(d * 0.9, d * 0.7, Vector(cx, cy, cz),
                             axis.multiply(-1) if axis.z >= 0 else axis)
    # head at the start, opposite to shank growth
    head = Part.makeCylinder(d * 0.9, d * 0.7,
                             Vector(cx, cy, cz) - axis.normalize().multiply(d * 0.7),
                             axis)
    return shank.fuse(head).removeSplitter()

def plug(d, L, cx, cy, cz, axis):
    body = Part.makeCylinder(d / 2.0, L, Vector(cx, cy, cz), axis)
    head = Part.makeCylinder(d * 0.8, d * 0.6, Vector(cx, cy, cz),
                             axis.multiply(-1))
    return body.fuse(head).removeSplitter()

# ============================================================================
#  ASSEMBLY  -  geometry layout
# ============================================================================
# Stage data : module, teeth
m1, z1, z2 = 4.0, 17, 53          # stage 1
m2, z3, z4 = 5.0, 19, 61          # stage 2
b1, b2 = 40.0, 50.0               # face widths

# shaft XZ centres (axes run along Y)
IN_X,  IN_Z  = 0.0, 0.0
INT_X, INT_Z = 0.0, -140.0        # a1 = m1*(z1+z2)/2 = 140
OUT_X, OUT_Z = 0.0, -340.0        # a2 = m2*(z3+z4)/2 = 200

Y_S1 = 95.0                       # stage-1 gear plane (centre)
Y_S2 = 205.0                      # stage-2 gear plane (centre)

# ---- GEARS ---------------------------------------------------------------
g1, r1g, ra1 = gear_blank(m1, z1, b1, bore=45, key_w=14, key_h=5.5, hub_d=75, hub_w=18)
g2, r2g, ra2 = gear_blank(m1, z2, b1, bore=60, key_w=18, key_h=7,   hub_d=95, hub_w=18)
g3, r3g, ra3 = gear_blank(m2, z3, b2, bore=60, key_w=18, key_h=7,   hub_d=85, hub_w=20)
g4, r4g, ra4 = gear_blank(m2, z4, b2, bore=70, key_w=20, key_h=7.5, hub_d=110, hub_w=20)

add(place_gear(g1, IN_X,  IN_Z,  Y_S1, b1), "Gear1_InputPinion_z17",   GEARCLR)
add(place_gear(g2, INT_X, INT_Z, Y_S1, b1), "Gear2_InterWheel_z53",    GEARCLR)
add(place_gear(g3, INT_X, INT_Z, Y_S2, b2), "Gear3_InterPinion_z19",   GEARCLR)
add(place_gear(g4, OUT_X, OUT_Z, Y_S2, b2), "Gear4_OutputWheel_z61",   GEARCLR)

# ---- SHAFTS --------------------------------------------------------------
# input shaft : runs Y 30..165, output end protrudes
sh_in, _ = shaft([(40, 25), (45, 95), (40, 35)], IN_X, IN_Z, 30,
                 keyways=[(Y_S1 - 16, 14, 32, 5.5)])
add(sh_in, "Shaft_Input", STEEL)
# intermediate shaft : Y 55..255, carries g2 @95 and g3 @205
sh_int, _ = shaft([(55, 30), (60, 70), (60, 70), (55, 30)], INT_X, INT_Z, 55,
                  keyways=[(Y_S1 - 16, 18, 32, 7), (Y_S2 - 20, 18, 40, 7)])
add(sh_int, "Shaft_Intermediate", STEEL)
# output shaft : Y 165..330, output end protrudes
sh_out, _ = shaft([(65, 40), (70, 70), (60, 55)], OUT_X, OUT_Z, 165,
                  keyways=[(Y_S2 - 20, 20, 42, 7.5)])
add(sh_out, "Shaft_Output", STEEL)

# ---- BEARINGS (2 per shaft) ---------------------------------------------
bset = [
    (40, 80, 23, IN_X, IN_Z, 35,  "Bearing_In_A"),
    (40, 80, 23, IN_X, IN_Z, 140, "Bearing_In_B"),
    (55, 100, 25, INT_X, INT_Z, 60,  "Bearing_Int_A"),
    (55, 100, 25, INT_X, INT_Z, 230, "Bearing_Int_B"),
    (65, 120, 28, OUT_X, OUT_Z, 170, "Bearing_Out_A"),
    (60, 110, 28, OUT_X, OUT_Z, 300, "Bearing_Out_B"),
]
for (bore, od, w, cx, cz, y, lbl) in bset:
    races, balls = bearing(bore, od, w, cx, cz, y)
    add(races, lbl + "_Races", STEEL)
    add(balls, lbl + "_Balls", BRONZE)

# ---- KEYS ----------------------------------------------------------------
add(key_block(14, 5.5, 30, IN_X,  IN_Z,  Y_S1 - 15, 40/2 - 1),  "Key_Gear1", STEEL)
add(key_block(18, 7,   30, INT_X, INT_Z, Y_S1 - 15, 55/2 - 1),  "Key_Gear2", STEEL)
add(key_block(18, 7,   38, INT_X, INT_Z, Y_S2 - 19, 60/2 - 1),  "Key_Gear3", STEEL)
add(key_block(20, 7.5, 40, OUT_X, OUT_Z, Y_S2 - 20, 65/2 - 1),  "Key_Gear4", STEEL)

# ---- HOUSING -------------------------------------------------------------
# internal cavity bounds
BX = 185.0
BZ0, BZ1 = -500.0, 55.0
BY0, BY1 = 20.0, 330.0
WALL = 22.0
bores = [(IN_X, IN_Z, 80), (INT_X, INT_Z, 100), (OUT_X, OUT_Z, 120)]
lower, upper, split_z = make_housing(BX, BZ0, BZ1, BY0, BY1, WALL, bores)
add(lower, "Housing_Lower", CAST)
add(upper, "Housing_Upper", CASTTOP)

# split-line gasket
gk = Part.makeBox(2 * (BX + WALL), (BY1 - BY0) + 2 * WALL, 1.2,
                  Vector(-(BX + WALL), BY0 - WALL, split_z - 0.6))
gk = gk.cut(Part.makeBox(2 * BX, (BY1 - BY0), 4, Vector(-BX, BY0, split_z - 2)))
add(gk, "Gasket_Split", GASKET)

# ---- END CAPS + SEALS + COVER GASKETS -----------------------------------
caps = [
    (95, 0,   BY1 + WALL - 14, IN_X, IN_Z,  "Cap_In_Rear"),
    (95, 42,  BY0 - WALL,      IN_X, IN_Z,  "Cap_In_Front"),
    (118, 0,  BY1 + WALL - 14, INT_X, INT_Z, "Cap_Int_Rear"),
    (118, 0,  BY0 - WALL,      INT_X, INT_Z, "Cap_Int_Front"),
    (138, 62, BY1 + WALL - 14, OUT_X, OUT_Z, "Cap_Out_Rear"),
    (138, 0,  BY0 - WALL,      OUT_X, OUT_Z, "Cap_Out_Front"),
]
for (do, bore, y, cx, cz, lbl) in caps:
    add(end_cap(do, bore, y, cx, cz), lbl, CASTTOP)
# seals where shafts exit (input front, output front)
add(oil_seal(60, 40, BY0 - WALL + 2, IN_X, IN_Z),  "Seal_Input",  SEALCLR)
add(oil_seal(86, 60, BY0 - WALL + 2, OUT_X, OUT_Z), "Seal_Output", SEALCLR)

# ---- CIRCLIPS ------------------------------------------------------------
add(circlip(45, Y_S1 + b1/2 + 2, IN_X, IN_Z),  "Circlip_Gear1", STEEL)
add(circlip(60, Y_S2 + b2/2 + 2, OUT_X, OUT_Z), "Circlip_Gear4", STEEL)
add(circlip(40, 22, IN_X, IN_Z),  "Circlip_InBrg", STEEL)

# ---- BOLTS  (housing flange + caps) --------------------------------------
bolts = None
def addbolt(b):
    global bolts
    bolts = b if bolts is None else bolts.fuse(b)
# flange bolts along the split line
for sx in (-1, 1):
    for yy in range(40, 320, 45):
        addbolt(hex_bolt(14, 40, sx * (BX + WALL * 0.6), yy, split_z - 18,
                         Vector(0, 0, 1)))
# cap bolts (ring) on the three front caps
for (do, cx, cz) in [(95, IN_X, IN_Z), (118, INT_X, INT_Z), (138, OUT_X, OUT_Z)]:
    for k in range(6):
        ang = k * math.pi / 3.0
        rb = do / 2.0 - 9
        addbolt(hex_bolt(7, 22, cx + rb*math.cos(ang), BY0 - WALL - 6,
                         cz + rb*math.sin(ang), Vector(0, 1, 0)))
add(bolts, "Bolts_Set", BOLTCLR)

# ---- PLUGS + SIGHT GLASS -------------------------------------------------
add(plug(26, 30, 0, BY1 + WALL - 2, BZ1 + WALL - 8, Vector(0, 0, 1)),
    "Breather_Plug", COPPER)                         # top breather
add(plug(30, 30, 0, 60, BZ0 - WALL + 2, Vector(0, 0, -1)),
    "Drain_Plug", COPPER)                            # bottom drain
sight = Part.makeCylinder(22, 10, Vector(BX + WALL - 4, 120, -250),
                          Vector(1, 0, 0))
add(sight, "Sight_Glass", SEALCLR)

# ============================================================================
DOC.recompute()
import json, os
out = r"C:\Users\madhu\Documents\Gearbox_Highway.FCStd"
DOC.saveAs(out)
with open(r"C:\Users\madhu\Documents\_gearbox_colors.json", "w") as f:
    json.dump(COLORS, f)
print("PARTS:", len(DOC.Objects))
print("SAVED:", out)
