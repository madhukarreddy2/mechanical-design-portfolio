# chute_bin.py - standalone CURVED CHUTE + DELIVERY BIN subassembly (printable catchment).
# The concave trough cushions falling bags; the bin holds them at the pickup opening.
#   exec(open(r"C:\Users\madhu\Documents\chute_bin.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os

cw, CHUTE_T = 800.0, 14.0
doc = App.newDocument("ChuteBin")

def panel(x0, y0, z0, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, Vector(x0, y0, z0))

# concave-up trough (bags land in the curve and slide)
edge = Part.Arc(Vector(-cw / 2, 30, 160), Vector(-cw / 2, 180, 70), Vector(-cw / 2, 330, 150)).toShape()
chute = edge.extrude(Vector(cw, 0, 0)).extrude(Vector(0, 0, CHUTE_T))
chute = chute.fuse(panel(-cw / 2 - 8, 30, 60, 10, 300, 90))    # left side wall
chute = chute.fuse(panel(cw / 2 - 2, 30, 60, 10, 300, 90))     # right side wall

# delivery bin under the front of the trough
ST, bx, bz0 = 12.0, 360.0, 40.0
bin_ = panel(-bx / 2, 10, bz0, bx, 320, ST)                     # bin floor
bin_ = bin_.fuse(panel(-bx / 2, 320, bz0, bx, ST, 150))        # back wall
bin_ = bin_.fuse(panel(-bx / 2 - ST, 10, bz0, ST, 320, 150))   # left wall
bin_ = bin_.fuse(panel(bx / 2, 10, bz0, ST, 320, 150))         # right wall

unit = chute.fuse(bin_).removeSplitter()
obj = doc.addObject("Part::Feature", "ChuteBin"); obj.Shape = unit
doc.recompute()

out = r"C:\Users\madhu\Documents"
Part.export([obj], os.path.join(out, "chute_bin.step"))
Mesh.export([obj], os.path.join(out, "chute_bin.stl"))
doc.saveAs(os.path.join(out, "chute_bin.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
print("ChuteBin valid:", unit.isValid())
print("Exported chute_bin .step/.stl/.FCStd")
