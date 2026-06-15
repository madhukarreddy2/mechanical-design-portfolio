# hydraulic_cylinder.py
# Double-acting HYDRAULIC CYLINDER (linear actuator) - tie-rod construction.
# Demonstrates: hydraulics (Force = P x Area), precision honed bore + rod gland,
# sealing, castings/machined heads, ports, tolerances - per the ZF requirements.
#   Bore 63 mm, rod 36 mm, stroke 200 mm.  exec(open(r"...hydraulic_cylinder.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os

BORE_R, ROD_R, TUBE_OR = 31.5, 18.0, 37.5     # bore 63, rod 36, tube OD 75
CAP_T, HEAD = 30.0, 85.0                       # head thickness / square head size
tube0, tubeL = 30.0, 260.0; tube1 = tube0+tubeL
front0 = tube1; front1 = front0+CAP_T
pist0, PIST_T = 150.0, 30.0
rod0, rod1 = 150.0, 400.0
TIE_R, TIE = 8.0, 34.0
doc = App.newDocument("HydraulicCylinder")
def cylX(r,x,L,y=0.0,z=0.0): return Part.makeCylinder(r,L,Vector(x,y,z),Vector(1,0,0))
def box(x,y,z,dx,dy,dz): return Part.makeBox(dx,dy,dz,Vector(x,y,z))

# ---- Barrel (tube) + 2 ports ----
barrel = cylX(TUBE_OR,tube0,tubeL).cut(cylX(BORE_R,tube0-1,tubeL+2))
for xc in (50.0,270.0):
    barrel = barrel.fuse(Part.makeCylinder(9.0,18.0,Vector(xc,0,TUBE_OR-2),Vector(0,0,1)))  # port boss
for xc in (50.0,270.0):
    barrel = barrel.cut(Part.makeCylinder(5.0,80.0,Vector(xc,0,-40),Vector(0,0,1)))           # port hole
b=doc.addObject("Part::Feature","Barrel"); b.Shape=barrel.removeSplitter()

# ---- Heads (rear cap + clevis, front gland) ----
rear = box(0,-HEAD/2,-HEAD/2,CAP_T,HEAD,HEAD)
clev = box(-45,-16,-22,45,32,44).cut(Part.makeCylinder(10.0,60,Vector(-30,0,-30),Vector(0,0,1)))
rear = rear.fuse(clev)
front = box(front0,-HEAD/2,-HEAD/2,CAP_T,HEAD,HEAD).cut(cylX(19.0,front0-1,CAP_T+2))  # rod gland hole
heads = rear.fuse(front).removeSplitter()
h=doc.addObject("Part::Feature","Heads"); h.Shape=heads

# ---- Piston + rod (with simple rod clevis tip) ----
piston = cylX(BORE_R-1.0,pist0,PIST_T)
rod = cylX(ROD_R,rod0,rod1-rod0)
tip = box(rod1-30,-12,-22,30,24,44).cut(Part.makeCylinder(9.0,60,Vector(rod1-12,0,-30),Vector(0,0,1)))
pr = piston.fuse(rod).fuse(tip).removeSplitter()
p=doc.addObject("Part::Feature","PistonRod"); p.Shape=pr

# ---- 4 tie rods ----
ties=None
for sy in (1,-1):
    for sz in (1,-1):
        t=cylX(TIE_R,-5.0,330.0,sy*TIE,sz*TIE)
        ties = t if ties is None else ties.fuse(t)
tr=doc.addObject("Part::Feature","TieRods"); tr.Shape=ties

doc.recompute()
objs=[b,h,p,tr]
out=r"C:\Users\madhu\Documents"
Part.export(objs, os.path.join(out,"hydraulic_cylinder.step"))
Mesh.export(objs, os.path.join(out,"hydraulic_cylinder.stl"))
doc.saveAs(os.path.join(out,"hydraulic_cylinder.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception: pass
# analytical force at 200 bar
import math
A_bore=math.pi*BORE_R**2; A_ann=math.pi*(BORE_R**2-ROD_R**2)
print("Bore 63 / rod 36 / stroke 200 mm")
print("Push force @200 bar = %.0f kN | Pull force = %.0f kN" % (20*A_bore/1000, 20*A_ann/1000))
for o in objs: print("  %-10s valid=%s"%(o.Name,o.Shape.isValid()))
print("Exported hydraulic_cylinder .step/.stl/.FCStd")
