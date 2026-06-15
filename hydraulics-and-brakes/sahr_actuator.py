# sahr_actuator.py
# SAHR = Spring-Applied, Hydraulically-Released brake actuator (fail-safe park brake).
#   * Springs push the piston/rod OUT -> APPLY the brake (no power needed)
#   * Hydraulic pressure in the release chamber pushes the piston back -> RELEASE
#   * Lose pressure -> springs apply automatically => fail-safe
# Assembly: Housing + Piston/Rod + Spring.  Verified; exports STEP/STL/FCStd.
#   exec(open(r"C:\Users\madhu\Documents\sahr_actuator.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os, math

R_OUT, R_BORE, R_FLANGE, L = 50.0, 38.0, 66.0, 160.0   # housing OD/bore/flange radius, length
BWALL, TWALL = 20.0, 12.0          # bottom wall (gland) & top wall thickness
R_ROD, GLAND = 12.0, 13.0          # output rod radius, gland hole radius
PIST_T, PIST_Z = 26.0, 30.0        # piston thickness, piston-bottom Z (applied position)
SPR_MR, SPR_WR = 26.0, 4.0         # spring mean radius, wire radius
PORT_R = 4.0                       # hydraulic release port
BOLT_R, BOLT_HOLE, N_BOLT = 58.0, 5.0, 6

doc = App.newDocument("SAHR_Actuator")

# ---- Housing ----
housing = Part.makeCylinder(R_OUT, L).fuse(Part.makeCylinder(R_FLANGE, BWALL))   # body + flange
housing = housing.cut(Part.makeCylinder(R_BORE, L - TWALL - BWALL, Vector(0, 0, BWALL)))  # bore cavity
housing = housing.cut(Part.makeCylinder(GLAND, BWALL + 2, Vector(0, 0, -1)))     # rod gland in bottom wall
zport = PIST_Z - 4
housing = housing.cut(Part.makeCylinder(PORT_R, R_OUT + 5, Vector(0, 0, zport), Vector(1, 0, 0)))  # release port
housing = housing.cut(Part.makeCylinder(7.0, 12, Vector(R_OUT - 12, 0, zport), Vector(1, 0, 0)))   # port boss
for k in range(N_BOLT):
    a = 2 * math.pi * k / N_BOLT
    housing = housing.cut(Part.makeCylinder(BOLT_HOLE, BWALL + 2,
                          Vector(BOLT_R * math.cos(a), BOLT_R * math.sin(a), -1)))
housing = housing.removeSplitter()

# ---- Piston + output rod ----
piston = Part.makeCylinder(R_BORE - 1.0, PIST_T, Vector(0, 0, PIST_Z))     # sliding piston
rod = Part.makeCylinder(R_ROD, PIST_Z + 35.0, Vector(0, 0, -35.0))          # output rod (exits bottom)
piston_rod = piston.fuse(rod).removeSplitter()

# ---- Spring (compression) ----
spr_h = (L - TWALL) - (PIST_Z + PIST_T) - 4
helix = Part.makeHelix(15.0, spr_h, SPR_MR)
st = Vector(SPR_MR, 0, 0); tan = Vector(0, SPR_MR, 15.0 / (2 * math.pi)); tan.normalize()
spring = helix.makePipeShell([Part.Wire(Part.makeCircle(SPR_WR, st, tan))], True, True)
spring.translate(Vector(0, 0, PIST_Z + PIST_T + 2))

objs = []
for nm, sh in [("Housing", housing), ("PistonRod", piston_rod), ("Spring", spring)]:
    o = doc.addObject("Part::Feature", nm); o.Shape = sh; objs.append(o)
doc.recompute()

out = r"C:\Users\madhu\Documents"
Part.export(objs, os.path.join(out, "sahr_actuator.step"))
Mesh.export(objs, os.path.join(out, "sahr_actuator.stl"))
doc.saveAs(os.path.join(out, "sahr_actuator.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
for o in objs:
    print("  %-10s valid=%s" % (o.Name, o.Shape.isValid()))
print("SAHR actuator: OD %.0f mm, length %.0f mm, %d spring coils" % (2 * R_OUT, L, int(spr_h / 15.0)))
print("Exported sahr_actuator .step/.stl/.FCStd")
