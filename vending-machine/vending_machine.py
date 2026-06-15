# vending_machine.py
# Full cereal-BAG vending machine (parametric assembly).
#   * Cabinet (panels, lower compartment, header)
#   * 6 shelves x 4 racks = 24 coil dispensers (one coil built, copied 24x)
#   * Per-rack angled slide ramp (eases the bag down)
#   * Curved (concave) drop chute so bags don't burst on landing
#   * Delivery bin + front pickup opening
#   * Payment panel: bill acceptor + card insert reader + contactless tap pad
# Verified headless; exports STEP + FCStd (per-part STLs come from the individual macros).
#   exec(open(r"C:\Users\madhu\Documents\vending_machine.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, os, math

# ===================== Parameters =====================
W, D, H, T = 850.0, 780.0, 1830.0, 15.0      # outer W/D/H and panel thickness
IW = W - 2 * T                               # interior width
LC_H   = 480.0                               # lower compartment (payments + bin)
HEADER = 60.0
BAY_Z0, BAY_Z1 = LC_H, H - HEADER            # product-bay vertical zone
N_SHELF, N_RACK = 6, 4
SP = (BAY_Z1 - BAY_Z0) / N_SHELF             # shelf pitch
ST, DIV_T, RAIL_H = 12.0, 8.0, 150.0         # shelf thk, divider thk, guide height

# coil
COIL_R, WIRE_R, PITCH = 35.0, 3.5, 45.0
FRONT_MARGIN, BACK_PLATE_T = 45.0, 10.0
HUB_L, R_HUB, BORE_D = 18.0, 14.0, 8.0
COIL_LEN = math.floor((D - FRONT_MARGIN - BACK_PLATE_T - 35) / PITCH) * PITCH
TURNS = int(COIL_LEN / PITCH)
AXIS_DZ = COIL_R + 2.0                        # coil axis above shelf top
NEMA, SCREW_D, CBORE_D = 31.0, 3.2, 12.0

rack_x = [(-IW / 2.0) + (j + 0.5) * (IW / N_RACK) for j in range(N_RACK)]   # rack center X
shelf_z = [BAY_Z0 + i * SP for i in range(N_SHELF)]                          # shelf plate Z

doc = App.newDocument("VendingMachine")
objs = []
def add(name, shape):
    o = doc.addObject("Part::Feature", name); o.Shape = shape; objs.append((name, o)); return o

# ===================== Cabinet =====================
def panel(x0, y0, z0, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, Vector(x0, y0, z0))

cab = panel(-W / 2, 0, 0, T, D, H)                       # left side
cab = cab.fuse(panel(W / 2 - T, 0, 0, T, D, H))          # right side
cab = cab.fuse(panel(-W / 2, D - T, 0, W, T, H))         # back
cab = cab.fuse(panel(-W / 2, 0, 0, W, D, T))             # floor
cab = cab.fuse(panel(-W / 2, 0, H - T, W, D, T))         # top
# lower-compartment front panel (below the bays) with a delivery opening on the left
front_lc = panel(-W / 2 + T, 0, T, IW, T, LC_H - T)
front_lc = front_lc.cut(panel(-W / 2 + T + 40, -10, 80, 300, T + 20, 230))   # pickup opening
cab = cab.fuse(front_lc).removeSplitter()
add("Cabinet", cab)

# ===================== One coil (built in Z, laid along +Y) =====================
helix = Part.makeHelix(PITCH, COIL_LEN, COIL_R)
start = Vector(COIL_R, 0, 0)
tan = Vector(0, COIL_R, PITCH / (2 * math.pi)); tan.normalize()
prof = Part.Wire(Part.makeCircle(WIRE_R, start, tan))
pipe = helix.makePipeShell([prof], True, True)
hub = Part.makeCylinder(R_HUB, HUB_L, Vector(0, 0, -HUB_L)).cut(
      Part.makeCylinder(BORE_D / 2, HUB_L + 20, Vector(0, 0, -HUB_L - 10)))   # bored hub
spoke = Part.makeCylinder(WIRE_R, COIL_R - R_HUB + WIRE_R, Vector(R_HUB - WIRE_R, 0, 0), Vector(1, 0, 0))
tip = Part.makeSphere(WIRE_R * 1.25, Vector(COIL_R, 0, COIL_LEN))
coil = Part.makeCompound([pipe, hub, spoke, tip])        # sub-assembly (robust vs. fusing a 15-turn pipe)
coil.rotate(Vector(0, 0, 0), Vector(1, 0, 0), 90)        # +Z tip -> -Y (front), hub -> +Y (back)
coil.translate(Vector(0, FRONT_MARGIN + COIL_LEN, 0))    # tip at FRONT_MARGIN, axis at z=0

# 24 coil copies, one per rack per shelf
coil_shapes = []
for zs in shelf_z:
    for cx in rack_x:
        c = coil.copy(); c.translate(Vector(cx, 0, zs + ST + AXIS_DZ)); coil_shapes.append(c)
add("Coils", Part.makeCompound(coil_shapes))

# ===================== Shelves + dividers + per-rack slide ramps =====================
shelf_parts = []
for zs in shelf_z:
    plate = panel(-IW / 2, FRONT_MARGIN - 10, zs, IW, D - FRONT_MARGIN - T, ST)   # shelf plate
    shelf_parts.append(plate)
    # 3 dividers between the 4 racks
    for j in range(1, N_RACK):
        dx = -IW / 2 + j * (IW / N_RACK)
        shelf_parts.append(panel(dx - DIV_T / 2, FRONT_MARGIN - 10, zs + ST, DIV_T, D - FRONT_MARGIN - T, RAIL_H))
    # per-rack angled slide ramp at the front (a wedge that eases the bag down/out)
    for cx in rack_x:
        ramp_w = IW / N_RACK - DIV_T - 6
        p0 = Vector(cx - ramp_w / 2, 0, zs)            # front low
        prof_pts = [Vector(cx - ramp_w / 2, FRONT_MARGIN + 10, zs),
                    Vector(cx - ramp_w / 2, FRONT_MARGIN + 10, zs - 35),
                    Vector(cx - ramp_w / 2, 0, zs - 70),
                    Vector(cx - ramp_w / 2, 0, zs)]
        wire = Part.makePolygon(prof_pts + [prof_pts[0]])
        ramp = Part.Face(wire).extrude(Vector(ramp_w, 0, 0))
        shelf_parts.append(ramp)
add("Shelves", Part.makeCompound(shelf_parts))

# rear motor plate (one per shelf) with NEMA mounts per rack
mp = []
for zs in shelf_z:
    plate = panel(-IW / 2, D - T - BACK_PLATE_T, zs, IW, BACK_PLATE_T, RAIL_H + AXIS_DZ + 30)
    zc = zs + ST + AXIS_DZ
    for cx in rack_x:
        def drillY(s, x, z, d):
            return s.cut(Part.makeCylinder(d / 2, BACK_PLATE_T + 20, Vector(x, D - T - BACK_PLATE_T - 10, z), Vector(0, 1, 0)))
        plate = drillY(plate, cx, zc, CBORE_D)
        for sx in (-1, 1):
            for sz in (-1, 1):
                plate = drillY(plate, cx + sx * NEMA / 2, zc + sz * NEMA / 2, SCREW_D)
    mp.append(plate)
add("MotorPlates", Part.makeCompound(mp))

# ===================== Curved (concave) drop chute =====================
cw = IW - 20
CHUTE_T = 14.0
# gentle concave-up trough: bags land in the curve and slide, instead of slamming flat
edge = Part.Arc(Vector(-cw / 2, 30, 160), Vector(-cw / 2, 180, 70), Vector(-cw / 2, 330, 150)).toShape()
chute = edge.extrude(Vector(cw, 0, 0)).extrude(Vector(0, 0, CHUTE_T))
chute = chute.fuse(panel(-cw / 2 - 8, 30, 60, 10, 300, 90))   # left side wall (overlaps slab)
chute = chute.fuse(panel(cw / 2 - 2, 30, 60, 10, 300, 90))    # right side wall
add("CurvedChute", chute.removeSplitter())

# ===================== Delivery bin =====================
bx, bz0, bz1 = 320.0, 55.0, 75.0
bin_ = panel(-bx / 2, 20, bz0, bx, 300, ST)                              # bin floor
bin_ = bin_.fuse(panel(-bx / 2, 300, bz0, bx, ST, 170))                  # back wall
bin_ = bin_.fuse(panel(-bx / 2 - ST, 20, bz0, ST, 290, 170))            # left wall
bin_ = bin_.fuse(panel(bx / 2, 20, bz0, ST, 290, 170))                  # right wall
add("DeliveryBin", bin_.removeSplitter())

# ===================== Payment panel (front, right of bin) =====================
pp_x = IW / 2 - 150                       # device column X (right side)
pay = []
def device(label, cz, dx, dy, dz_, slot=None):
    b = panel(pp_x - dx / 2, -dy, cz, dx, dy, dz_)        # protrudes forward (-Y)
    if slot:
        b = b.cut(slot)
    return b
# bill acceptor (horizontal slot)
ba = device("bill", 360, 130, 22, 90)
ba = ba.cut(panel(pp_x - 50, -25, 395, 100, 30, 10))
pay.append(ba)
# card insert reader (vertical slot)
cr = device("card", 240, 90, 22, 100)
cr = cr.cut(panel(pp_x - 4, -25, 255, 8, 30, 70))
pay.append(cr)
# contactless tap pad (raised pad with engraved ring)
tp = panel(pp_x - 55, -12, 130, 110, 12, 90)
tp = tp.cut(Part.makeCylinder(28, 4, Vector(pp_x, -2, 175), Vector(0, 1, 0)))
pay.append(tp)
add("Payments", Part.makeCompound(pay))

# ===================== Front door frame (bay) =====================
fr = panel(-W / 2 + T, 0, BAY_Z0, 25, T, BAY_Z1 - BAY_Z0)           # left stile
fr = fr.fuse(panel(W / 2 - T - 25, 0, BAY_Z0, 25, T, BAY_Z1 - BAY_Z0))  # right stile
fr = fr.fuse(panel(-W / 2 + T, 0, BAY_Z0, IW, T, 25))               # bottom rail
fr = fr.fuse(panel(-W / 2 + T, 0, BAY_Z1 - 25, IW, T, 25))          # top rail
add("DoorFrame", fr.removeSplitter())

doc.recompute()

# ===================== Export =====================
out = r"C:\Users\madhu\Documents"
Part.export([o for _, o in objs], os.path.join(out, "vending_machine.step"))
doc.saveAs(os.path.join(out, "vending_machine.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass

print("Machine: %.0f x %.0f x %.0f mm" % (W, D, H))
print("Bays: %d shelves x %d racks = %d coils, %d bags each (~%d total)"
      % (N_SHELF, N_RACK, N_SHELF * N_RACK, TURNS, N_SHELF * N_RACK * TURNS))
for name, o in objs:
    print("  %-13s valid=%s" % (name, o.Shape.isValid()))
print("Exported vending_machine .step/.FCStd to", out)
