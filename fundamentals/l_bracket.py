# l_bracket.py - an L-bracket with a filleted inner corner and 4 mounting holes.
# Built with the Part (direct geometry) approach, then auto-exports STEP + STL + FCStd.
# Run in FreeCAD's Python console:
#   exec(open(r"C:\Users\madhu\Documents\l_bracket.py").read())
import FreeCAD as App
import Part, Mesh, os

doc = App.newDocument("LBracket")

W = 40.0          # width / Y-depth of the bracket
HOLE_R = 3.5      # mounting hole radius (~M6 clearance)
FILLET = 8.0      # inner corner fillet radius

# --- 1) Two boxes fused into an L ---
base = Part.makeBox(60, W, 10)                       # flat foot: x0..60, z0..10
wall = Part.makeBox(10, W, 50)                       # upright:   x0..10, z0..50
bracket = base.fuse(wall)

# --- 2) Fillet the inner concave edge (x=10, z=10, running along Y) ---
def is_along_y(e):
    if not isinstance(e.Curve, Part.Line):
        return False
    d = e.Curve.Direction
    return abs(d.x) < 1e-6 and abs(d.z) < 1e-6 and abs(abs(d.y) - 1) < 1e-6

def at_inner_corner(e):
    if not is_along_y(e):
        return False
    p = e.Vertexes[0].Point
    return abs(p.x - 10) < 1e-6 and abs(p.z - 10) < 1e-6

inner = [e for e in bracket.Edges if at_inner_corner(e)]
bracket = bracket.makeFillet(FILLET, inner)

# --- 3) Cut 4 holes: 2 vertical (through the foot), 2 horizontal (through the wall) ---
holes = []
for y in (10, 30):                                   # foot holes, drilled down Z
    holes.append(Part.makeCylinder(HOLE_R, 12, App.Vector(45, y, -1), App.Vector(0, 0, 1)))
for y in (10, 30):                                   # wall holes, drilled along X
    holes.append(Part.makeCylinder(HOLE_R, 12, App.Vector(-1, y, 35), App.Vector(1, 0, 0)))
for h in holes:
    bracket = bracket.cut(h)

obj = doc.addObject("Part::Feature", "LBracket")
obj.Shape = bracket
doc.recompute()

# --- 4) Export STEP (CAD exchange), STL (3D print), and save the FreeCAD file ---
out = r"C:\Users\madhu\Documents"
Part.export([obj], os.path.join(out, "l_bracket.step"))
Mesh.export([obj], os.path.join(out, "l_bracket.stl"))
doc.saveAs(os.path.join(out, "l_bracket.FCStd"))

# fit view if running in the GUI
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass

print("L-bracket volume (mm^3):", round(obj.Shape.Volume, 1))
print("Exported: l_bracket.step / .stl / .FCStd in", out)
