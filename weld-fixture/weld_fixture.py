# weld_fixture.py
# Welding jig / fixture for a sheet-metal BODY PANEL (matches Mahindra fixture project).
# Demonstrates the 3-2-1 locating principle, round + diamond locating pins, rest pads,
# and toggle clamps - core automotive body-shop fixture design + GD&T datum scheme.
#   exec(open(r"C:\Users\madhu\Documents\weld_fixture.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os

def box(x,y,z,dx,dy,dz): return Part.makeBox(dx,dy,dz,Vector(x,y,z))
def cyl(r,x,y,z,h): return Part.makeCylinder(r,h,Vector(x,y,z),Vector(0,0,1))

doc=App.newDocument("WeldFixture")
PANEL_Z=120.0

# ---- Base plate ----
base=box(-300,-200,0,600,400,25)
b=doc.addObject("Part::Feature","BasePlate"); b.Shape=base

# ---- Primary datum: 3 rest pads on risers (the '3' of 3-2-1) ----
supports=None
for (x,y) in [(-180,-100),(180,-100),(0,120)]:
    s=cyl(15,x,y,25,PANEL_Z-30).fuse(cyl(12,x,y,PANEL_Z-5,5))
    supports = s if supports is None else supports.fuse(s)
sp=doc.addObject("Part::Feature","RestPads"); sp.Shape=supports.removeSplitter()

# ---- Secondary/tertiary datum: round pin (4-way) + diamond pin (2-way) ----
# round pin
rp = cyl(15,-150,80,25,PANEL_Z-25).fuse(cyl(6,-150,80,PANEL_Z,22))
# diamond pin: round pin with two flats so it only constrains rotation (1 DOF)
dp = cyl(15,150,80,25,PANEL_Z-25).fuse(cyl(6,150,80,PANEL_Z,22))
dp = dp.cut(box(150+3,80-12,PANEL_Z-1,12,24,26)).cut(box(150-15,80-12,PANEL_Z-1,12,24,26))  # flats
pins = rp.fuse(dp)
pn=doc.addObject("Part::Feature","LocatingPins"); pn.Shape=pins.removeSplitter()

# ---- Toggle clamps (the clamping mechanism) ----
clamps=None
for x in (-100,100):
    post=box(x-15,-185,25,30,30,150)                       # vertical post
    arm =box(x-12,-185,160,24,90,22)                        # arm cantilevers over panel
    spin=cyl(7,x,-120,PANEL_Z,40)                           # spindle presses panel down
    c=post.fuse(arm).fuse(spin)
    clamps = c if clamps is None else clamps.fuse(c)
cl=doc.addObject("Part::Feature","Clamps"); cl.Shape=clamps.removeSplitter()

# ---- The sheet-metal body panel being held (L-section, 2 mm) ----
panel=box(-250,-150,PANEL_Z,500,300,2)                      # main face
panel=panel.fuse(box(-250,148,PANEL_Z-35,500,2,37))         # down-turned flange
for (x,y) in [(-150,80),(150,80)]:                          # locating holes
    panel=panel.cut(cyl(6.2,x,y,PANEL_Z-2,8))
pa=doc.addObject("Part::Feature","BodyPanel"); pa.Shape=panel.removeSplitter()

doc.recompute()
objs=[b,sp,pn,cl,pa]
out=r"C:\Users\madhu\Documents"
Part.export(objs, os.path.join(out,"weld_fixture.step"))
doc.saveAs(os.path.join(out,"weld_fixture.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception: pass
print("Weld fixture: base 600x400, panel 500x300, 3-2-1 locating, round+diamond pins, 2 clamps")
for o in objs: print("  %-12s valid=%s"%(o.Name,o.Shape.isValid()))
print("Exported weld_fixture .step/.FCStd")
