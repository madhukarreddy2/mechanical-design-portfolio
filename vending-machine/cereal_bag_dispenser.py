# cereal_bag_dispenser.py
# Helical dispensing COIL for a vending machine that sells 1 lb (454 g) BAGS of cereal.
# Bagged product can't be scooped like loose cereal - it rides between the loops of a
# spiral. One motor revolution advances the column and drops the front bag.
#   - pitch  = gap per bag  -> match to the bag's thickness
#   - coil_r = spiral radius -> match to the bag's width/height
#   - turns  = how many bags the coil holds
# Build + export. Verified headless; also installed as a FreeCAD macro.
#   exec(open(r"C:\Users\madhu\Documents\cereal_bag_dispenser.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os, math

# ---------------- Parameters (tweak for your bag) ----------------
COIL_R    = 35.0    # spiral centerline radius (coil dia = 70 mm)
PITCH     = 55.0    # vertical gap per loop = one 1 lb bag's thickness
TURNS     = 8       # loops -> holds 8 bags per coil
WIRE_R    = 3.0     # spiral rod radius (6 mm rod)
R_HUB     = 12.0    # back drive-hub radius
HUB_L     = 18.0    # hub length
BORE_D    = 8.0     # motor-shaft bore
KEY_W     = 3.0     # keyway width
KEY_H     = 2.5     # keyway depth
# ----------------------------------------------------------------

HEIGHT = PITCH * TURNS
doc = App.newDocument("CerealBagDispenser")

# 1) The spiral: sweep a circular rod along a helix
helix = Part.makeHelix(PITCH, HEIGHT, COIL_R)          # starts at (COIL_R, 0, 0), climbs +Z
start = Vector(COIL_R, 0.0, 0.0)
tangent = Vector(0.0, COIL_R, PITCH / (2.0 * math.pi)) # helix tangent at the start point
tangent.normalize()
profile = Part.Wire(Part.makeCircle(WIRE_R, start, tangent))
coil = helix.makePipeShell([profile], True, True)      # makeSolid=True, Frenet=True

# 2) Back drive-hub (cylinder) behind the coil, with bore + keyway
hub = Part.makeCylinder(R_HUB, HUB_L, Vector(0, 0, -HUB_L))
spoke = Part.makeCylinder(WIRE_R, COIL_R - R_HUB + WIRE_R,
                          Vector(R_HUB - WIRE_R, 0, 0), Vector(1, 0, 0))  # hub -> coil start
part = coil.fuse(hub).fuse(spoke).removeSplitter()

# 3) Shaft bore + keyway through the hub
bore = Part.makeCylinder(BORE_D / 2.0, HUB_L + 20, Vector(0, 0, -HUB_L - 10))
part = part.cut(bore)
key = Part.makeBox(KEY_H + 0.5, KEY_W, HUB_L + 20,
                   Vector(BORE_D / 2.0 - 0.5, -KEY_W / 2.0, -HUB_L - 10))
part = part.cut(key)

obj = doc.addObject("Part::Feature", "CerealBagCoil")
obj.Shape = part
doc.recompute()

# 4) Export STEP / STL / FCStd
out = r"C:\Users\madhu\Documents"
Part.export([obj], os.path.join(out, "cereal_bag_dispenser.step"))
Mesh.export([obj], os.path.join(out, "cereal_bag_dispenser.stl"))
doc.saveAs(os.path.join(out, "cereal_bag_dispenser.FCStd"))

try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass

print("Coil capacity:", TURNS, "bags   coil dia:", 2 * COIL_R, "mm   length:", round(HEIGHT), "mm")
print("Solid volume (mm^3):", round(obj.Shape.Volume, 1))
print("Exported cereal_bag_dispenser .step/.stl/.FCStd to", out)
