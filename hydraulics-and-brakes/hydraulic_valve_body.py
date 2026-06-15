# hydraulic_valve_body.py
# A hydraulic DIRECTIONAL CONTROL VALVE body / manifold block (4-port, spool type).
# Demonstrates the design language ZF Off-Highway looks for:
#   * precision SPOOL BORE (sliding fit, tight tolerance -> controls leakage/stiction)
#   * annular RELIEF GROOVES in the bore where each port meets it (flow routing)
#   * 4 work PORTS (P pump, A & B work, T tank) drilled to intersect the bore
#   * threaded PORT COUNTERBORES (SAE/BSP boss representation)
#   * MOUNTING holes
# Body would be cast (aluminium/ductile iron) then machined - note draft/datums in talk.
#   exec(open(r"C:\Users\madhu\Documents\hydraulic_valve_body.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os

# ---- block ----
L, W, H = 150.0, 70.0, 60.0
# ---- spool bore (precision) ----
RB = 8.0                      # bore radius (16 mm spool)
# ---- relief grooves ----
RG, GW = 11.0, 8.0            # groove radius, width
# ---- ports ----
RP = 4.0                      # port drilling radius
RC, CD = 7.0, 12.0           # port counterbore radius, depth (threaded boss)
PORT_X = [35.0, 65.0, 95.0, 125.0]   # P / A / B / T positions along the bore
PORT_LBL = ["P (pump)", "A (work)", "B (work)", "T (tank)"]
# ---- mounting ----
RM = 4.5

YC, ZC = W / 2.0, H / 2.0
doc = App.newDocument("HydraulicValveBody")

body = Part.makeBox(L, W, H)

# precision spool bore along X
body = body.cut(Part.makeCylinder(RB, L + 20, Vector(-10, YC, ZC), Vector(1, 0, 0)))

# annular relief grooves + vertical port drillings + threaded counterbores
for px in PORT_X:
    body = body.cut(Part.makeCylinder(RG, GW, Vector(px - GW / 2, YC, ZC), Vector(1, 0, 0)))   # groove
    body = body.cut(Part.makeCylinder(RP, H, Vector(px, YC, ZC - 2), Vector(0, 0, 1)))          # port -> bore
    body = body.cut(Part.makeCylinder(RC, CD + 1, Vector(px, YC, H - CD), Vector(0, 0, 1)))      # counterbore

# 4 corner mounting holes
for x in (18.0, L - 18.0):
    for y in (14.0, W - 14.0):
        body = body.cut(Part.makeCylinder(RM, H + 20, Vector(x, y, -10), Vector(0, 0, 1)))

# light chamfer on the two spool-bore mouths (deburr / lead-in) - guarded
import math
def is_bore_mouth(e):
    if not hasattr(e, "Curve") or not isinstance(e.Curve, Part.Circle): return False
    c = e.Curve.Center
    return abs(c.y - YC) < 1e-6 and abs(c.z - ZC) < 1e-6 and abs(e.Curve.Radius - RB) < 1e-3 \
        and (abs(c.x) < 1e-6 or abs(c.x - L) < 1e-6)
try:
    body = body.makeChamfer(1.0, [e for e in body.Edges if is_bore_mouth(e)])
except Exception as ex:
    print("(bore chamfer skipped:", ex, ")")

obj = doc.addObject("Part::Feature", "ValveBody"); obj.Shape = body
doc.recompute()

out = r"C:\Users\madhu\Documents"
Part.export([obj], os.path.join(out, "hydraulic_valve_body.step"))
Mesh.export([obj], os.path.join(out, "hydraulic_valve_body.stl"))
doc.saveAs(os.path.join(out, "hydraulic_valve_body.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
print("ValveBody valid:", body.isValid(), " block %.0fx%.0fx%.0f mm, bore dia %.0f" % (L, W, H, 2 * RB))
print("Ports:", ", ".join(PORT_LBL))
print("Exported hydraulic_valve_body .step/.stl/.FCStd")
