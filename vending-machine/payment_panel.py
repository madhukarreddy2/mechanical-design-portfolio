# payment_panel.py - standalone printable PAYMENT PANEL subassembly.
# Backing plate + bill acceptor (cash) + card insert reader + contactless tap pad,
# with corner mounting holes. Devices protrude forward (-Y); plate face is the X-Z plane.
#   exec(open(r"C:\Users\madhu\Documents\payment_panel.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os

PW, PH, PT = 360.0, 360.0, 6.0      # plate width / height / thickness
doc = App.newDocument("PaymentPanel")

def box(x, z, dx, dz, y0, dy):       # helper: block on the X-Z panel, depth along Y
    return Part.makeBox(dx, dy, dz, Vector(x, y0, z))

plate = box(-PW / 2, 0, PW, PH, 0, PT)

# bill acceptor (cash) - top, horizontal intake slot
bill = box(-65, 225, 130, 90, -22, 22)
bill = bill.cut(box(-50, 262, 100, 16, -25, 30))
# card insert reader - middle, vertical slot
card = box(-45, 110, 90, 100, -22, 22)
card = card.cut(box(-4, 130, 8, 60, -25, 30))
# contactless tap pad - bottom, raised pad with engraved ring
tap = box(-55, 15, 110, 90, -12, 12)
tap = tap.cut(Part.makeCylinder(28, 4, Vector(0, -2, 60), Vector(0, 1, 0)))

panel = plate.fuse(bill).fuse(card).fuse(tap).removeSplitter()

# corner mounting holes Ø5 through the plate
for x in (-PW / 2 + 20, PW / 2 - 20):
    for z in (20, PH - 20):
        panel = panel.cut(Part.makeCylinder(2.5, PT + 4, Vector(x, -2, z), Vector(0, 1, 0)))

obj = doc.addObject("Part::Feature", "PaymentPanel"); obj.Shape = panel
doc.recompute()

out = r"C:\Users\madhu\Documents"
Part.export([obj], os.path.join(out, "payment_panel.step"))
Mesh.export([obj], os.path.join(out, "payment_panel.stl"))
doc.saveAs(os.path.join(out, "payment_panel.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
print("PaymentPanel valid:", panel.isValid(), " size %.0fx%.0f mm" % (PW, PH))
print("Exported payment_panel .step/.stl/.FCStd")
