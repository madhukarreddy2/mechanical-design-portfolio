# cereal_dispenser.py
# Rotary paddle-drum dispenser for a CEREAL vending machine.
# A hub with N radial vanes rotates inside a housing tube: each pocket fills with
# cereal at the top inlet and dumps a fixed volume out the bottom per rotation.
# (Candy machines use an auger/coil; drinks use a chute - granular cereal needs paddles.)
#
# Build + export. Verified headless; also installed as a FreeCAD macro.
#   exec(open(r"C:\Users\madhu\Documents\cereal_dispenser.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os, math

# ---------------- Parameters (tweak these) ----------------
L         = 120.0   # drum length (mm) - wider = more cereal per turn
R_HUB     = 12.0    # central hub radius
R_OUT     = 35.0    # vane tip radius (sets pocket outer wall)
N_VANES   = 6       # number of paddles -> N pockets
VANE_T    = 4.0     # vane thickness
BORE_D    = 8.0     # motor-shaft bore diameter (through hole)
KEY_W     = 3.0     # keyway width (torque transfer to shaft)
KEY_H     = 2.5     # keyway depth (radially outward from bore)
TIP_FILLET = 1.5    # round the vane tips so flakes aren't crushed
# ----------------------------------------------------------

doc = App.newDocument("CerealDispenser")

# 1) Hub cylinder, axis along +Z from z=0..L
drum = Part.makeCylinder(R_HUB, L)

# 2) N radial vanes (boxes) fused onto the hub
for i in range(N_VANES):
    vane = Part.makeBox(R_OUT, VANE_T, L, Vector(0, -VANE_T / 2.0, 0))  # x:0..R_OUT
    vane.rotate(Vector(0, 0, 0), Vector(0, 0, 1), i * 360.0 / N_VANES)
    drum = drum.fuse(vane)
drum = drum.removeSplitter()   # merge coplanar faces from the fuses

# 3) Shaft bore straight through the axis
bore = Part.makeCylinder(BORE_D / 2.0, L + 20, Vector(0, 0, -10))
drum = drum.cut(bore)

# 4) Keyway slot in the bore (+X side) for a keyed motor shaft
key = Part.makeBox(KEY_H + 0.5, KEY_W, L + 20, Vector(BORE_D / 2.0 - 0.5, -KEY_W / 2.0, -10))
drum = drum.cut(key)

# 5) Fillet the outer vane-tip edges (vertical edges at radius ~R_OUT)
def along_z(e):
    if not isinstance(e.Curve, Part.Line):
        return False
    d = e.Curve.Direction
    return abs(d.x) < 1e-6 and abs(d.y) < 1e-6 and abs(abs(d.z) - 1) < 1e-6

tips = [e for e in drum.Edges
        if along_z(e) and abs(math.hypot(e.Vertexes[0].Point.x, e.Vertexes[0].Point.y) - R_OUT) < 0.6]
try:
    drum = drum.makeFillet(TIP_FILLET, tips)
except Exception as ex:
    print("(tip fillet skipped:", ex, ")")

# 6) Put it in the document
obj = doc.addObject("Part::Feature", "CerealDrum")
obj.Shape = drum
doc.recompute()

# 7) Export STEP / STL / FCStd
out = r"C:\Users\madhu\Documents"
Part.export([obj], os.path.join(out, "cereal_dispenser.step"))
Mesh.export([obj], os.path.join(out, "cereal_dispenser.stl"))
doc.saveAs(os.path.join(out, "cereal_dispenser.FCStd"))

# fit view if in the GUI
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass

# report drum volume and approx cereal per pocket (empty sector volume)
sector = math.pi * (R_OUT**2 - R_HUB**2) * (1.0 / N_VANES) * L
print("Drum solid volume (mm^3):", round(obj.Shape.Volume, 1))
print("Approx cereal per pocket (mL):", round(sector / 1000.0, 1),
      "  pockets:", N_VANES)
print("Exported cereal_dispenser .step/.stl/.FCStd to", out)
