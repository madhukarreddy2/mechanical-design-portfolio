# cereal_bag_tray.py
# Shelf-tray ASSEMBLY for vending 1 lb cereal BAGS (13 x 15 cm face).
#   * Tray - base + side guide rails + rear NEMA-17 motor plate + gussets + mount holes
#   * Coil - keyed helical spiral, rounded tip, rides just above the shelf (no sag)
# Drive: bolt a NEMA-17 gearmotor to the rear plate (shaft -> coil bore), OR turn the
#        keyed bore by hand/coupling.  "works on coil or motor".
#   exec(open(r"C:\Users\madhu\Documents\cereal_bag_tray.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os, math

# ---------------- Bag (13 x 15 cm) ----------------
BAG_W   = 130.0   # 13 cm -> width across the tray
BAG_H   = 150.0   # 15 cm -> upright height (sets guide-rail height proportion)
BAG_T   = 45.0    # bag thickness -> coil pitch  (MEASURE & SET your bag)
N_BAGS  = 8       # bags per coil

# ---------------- Coil ----------------
COIL_R  = 35.0    # spiral radius (cradles the bag bottom); coil dia 70
WIRE_R  = 3.5     # rod radius
R_HUB   = 14.0; HUB_L = 18.0          # drive hub
BORE_D  = 8.0                          # motor-shaft bore
KEY_W   = 3.0; KEY_H = 2.5             # keyway

# ---------------- Tray ----------------
WALL_T  = 4.0; CLEAR = 8.0; BASE_T = 5.0
RAIL_H  = 80.0    # side guide-rail height
PLATE_T = 6.0     # rear motor-plate thickness
GUSSET  = 30.0    # rear brace size
CHAMF   = 3.0; FILLET = 3.0

# ---------------- NEMA-17 motor mount ----------------
NEMA    = 31.0; SCREW_D = 3.2; CBORE_D = 12.0

PITCH  = BAG_T; TURNS = N_BAGS
HEIGHT = PITCH * TURNS
AXIS_Z = COIL_R + 2.0                   # loops sit ~2 mm above the shelf
TRAY_W = BAG_W + 2 * WALL_T + 2 * CLEAR
Y_COIL = HUB_L + 2.0
TRAY_L = HEIGHT + Y_COIL + 25.0
PLATE_H = AXIS_Z + NEMA / 2.0 + 12.0

doc = App.newDocument("CerealBagTray")

# ===================== COIL =====================
helix = Part.makeHelix(PITCH, HEIGHT, COIL_R)
start = Vector(COIL_R, 0.0, 0.0)
tangent = Vector(0.0, COIL_R, PITCH / (2.0 * math.pi)); tangent.normalize()
profile = Part.Wire(Part.makeCircle(WIRE_R, start, tangent))
coil = helix.makePipeShell([profile], True, True)

hub = Part.makeCylinder(R_HUB, HUB_L, Vector(0, 0, -HUB_L))
spoke = Part.makeCylinder(WIRE_R, COIL_R - R_HUB + WIRE_R,
                          Vector(R_HUB - WIRE_R, 0, 0), Vector(1, 0, 0))
tip = Part.makeSphere(WIRE_R * 1.25, Vector(COIL_R, 0, HEIGHT))   # rounded release tip
coil = coil.fuse(hub).fuse(spoke).fuse(tip).removeSplitter()

bore = Part.makeCylinder(BORE_D / 2.0, HUB_L + 20, Vector(0, 0, -HUB_L - 10))
coil = coil.cut(bore)
key = Part.makeBox(KEY_H + 0.5, KEY_W, HUB_L + 20,
                   Vector(BORE_D / 2.0 - 0.5, -KEY_W / 2.0, -HUB_L - 10))
coil = coil.cut(key)

coil.rotate(Vector(0, 0, 0), Vector(1, 0, 0), -90)   # lay axis along +Y, hub to -Y
coil.translate(Vector(0, Y_COIL, AXIS_Z))
coil_obj = doc.addObject("Part::Feature", "Coil"); coil_obj.Shape = coil

# ===================== TRAY =====================
tray = Part.makeBox(TRAY_W, TRAY_L, BASE_T, Vector(-TRAY_W / 2.0, 0, -BASE_T))   # base
tray = tray.fuse(Part.makeBox(WALL_T, TRAY_L, RAIL_H, Vector(-TRAY_W / 2.0, 0, 0)))          # L rail
tray = tray.fuse(Part.makeBox(WALL_T, TRAY_L, RAIL_H, Vector(TRAY_W / 2.0 - WALL_T, 0, 0)))  # R rail
tray = tray.fuse(Part.makeBox(TRAY_W, PLATE_T, PLATE_H + BASE_T, Vector(-TRAY_W / 2.0, -PLATE_T, -BASE_T)))  # rear plate

# rear gussets (triangular braces, one each side, clear of the coil)
def gusset(xpos):
    w = Part.makePolygon([Vector(xpos, 0, 0), Vector(xpos, GUSSET, 0),
                          Vector(xpos, 0, GUSSET), Vector(xpos, 0, 0)])
    return Part.Face(w).extrude(Vector(WALL_T, 0, 0))
tray = tray.fuse(gusset(-TRAY_W / 2.0 + WALL_T)).fuse(gusset(TRAY_W / 2.0 - 2 * WALL_T))
tray = tray.removeSplitter()

# strengthen base/rail inner corners (guarded)
def along_y(e):
    if not isinstance(e.Curve, Part.Line): return False
    d = e.Curve.Direction
    return abs(d.x) < 1e-6 and abs(d.z) < 1e-6 and abs(abs(d.y) - 1) < 1e-6
inner = TRAY_W / 2.0 - WALL_T
corners = [e for e in tray.Edges if along_y(e)
           and abs(e.Vertexes[0].Point.z) < 1e-6
           and abs(abs(e.Vertexes[0].Point.x) - inner) < 1e-6]
try:
    tray = tray.makeFillet(FILLET, corners)
except Exception as ex:
    print("(corner fillet skipped:", ex, ")")

# rail-top lead-in chamfers (guarded)
tops = [e for e in tray.Edges if along_y(e)
        and abs(e.Vertexes[0].Point.z - RAIL_H) < 1e-6
        and abs(abs(e.Vertexes[0].Point.x) - inner) < 1e-6]
try:
    tray = tray.makeChamfer(CHAMF, tops)
except Exception as ex:
    print("(rail chamfer skipped:", ex, ")")

# NEMA-17 mount: center clearance bore + 4 screw holes through the plate (along Y)
def drill_Y(shape, x, z, d):
    return shape.cut(Part.makeCylinder(d / 2.0, PLATE_T + 20, Vector(x, -PLATE_T - 10, z), Vector(0, 1, 0)))
tray = drill_Y(tray, 0, AXIS_Z, CBORE_D)
for sx in (-1, 1):
    for sz in (-1, 1):
        tray = drill_Y(tray, sx * NEMA / 2.0, AXIS_Z + sz * NEMA / 2.0, SCREW_D)

# counterbored base mounting holes (4 corners), drilled from below
def mount_hole(shape, x, y):
    shape = shape.cut(Part.makeCylinder(2.5, BASE_T + 4, Vector(x, y, -BASE_T - 2), Vector(0, 0, 1)))   # Ø5 through
    shape = shape.cut(Part.makeCylinder(5.0, 3.3, Vector(x, y, -BASE_T - 0.1), Vector(0, 0, 1)))         # Ø10 c'bore
    return shape
mx = TRAY_W / 2.0 - 12.0
for y in (16.0, TRAY_L - 16.0):
    for x in (-mx, mx):
        tray = mount_hole(tray, x, y)

tray_obj = doc.addObject("Part::Feature", "Tray"); tray_obj.Shape = tray
doc.recompute()

# ===================== Export =====================
out = r"C:\Users\madhu\Documents"
Part.export([tray_obj, coil_obj], os.path.join(out, "cereal_bag_tray.step"))
Mesh.export([tray_obj, coil_obj], os.path.join(out, "cereal_bag_tray.stl"))
doc.saveAs(os.path.join(out, "cereal_bag_tray.FCStd"))

try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass

print("Tray:  %.0f x %.0f mm, rails %.0f mm, gussets+mount holes" % (TRAY_W, TRAY_L, RAIL_H))
print("Coil:  %d bags, dia %.0f mm, length %.0f mm, NEMA-17 + keyed bore" % (TURNS, 2 * COIL_R, HEIGHT))
print("Tray valid:", tray.isValid(), " Coil valid:", coil.isValid())
print("Exported cereal_bag_tray .step/.stl/.FCStd to", out)
