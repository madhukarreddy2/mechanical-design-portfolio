# Conveyor System - Phase 2: parametric 3D model (FreeCAD Part module).
# Belt conveyor: frame + legs, drive & tail pulleys, belt loop, slider bed, gearmotor, guide rails.
#   exec(open(r"C:\Users\madhu\Documents\conveyor_cad.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, Mesh, os, math

# ---- params (mm) ----
L = 3000.0; BELT_W = 500.0
FR_T, FR_H = 40.0, 120.0          # side-frame cross section
AXIS_Z = 800.0                    # pulley axis height
PR = 50.0                          # pulley radius
C1, C2 = 120.0, L - 120.0          # tail / drive pulley X
SIDE_Y = BELT_W/2 + 20            # inner face of side frame (=270)
BED_Z0 = 843.0                     # slider-bed top region
LEG = 60.0                         # leg post size
FLOOR_TO_FRAME = AXIS_Z - FR_H/2 - 70   # leg height to underside of frame

doc = App.newDocument("Conveyor")
def box(x,y,z,dx,dy,dz): return Part.makeBox(dx,dy,dz,Vector(x,y,z))
def cylY(r,x,y,z,Ln): return Part.makeCylinder(r,Ln,Vector(x,y,z),Vector(0,1,0))

# ===== Structure: 2 side frames + cross members + 4 legs + feet =====
fr_z0 = AXIS_Z - FR_H/2
left  = box(0, -SIDE_Y-FR_T, fr_z0, L, FR_T, FR_H)
right = box(0,  SIDE_Y,      fr_z0, L, FR_T, FR_H)
struct = left.fuse(right)
for x in (200.0, 1000.0, 1800.0, 2600.0):                    # cross members
    struct = struct.fuse(box(x, -SIDE_Y, fr_z0-10, FR_T, 2*SIDE_Y, FR_T))
leg_h = fr_z0
for x in (180.0, L-180.0):
    for y in (-SIDE_Y-FR_T, SIDE_Y+FR_T-LEG):
        struct = struct.fuse(box(x, y, 0, LEG, LEG, leg_h))        # leg post
        struct = struct.fuse(box(x-30, y-30, 0, LEG+60, LEG+60, 12))  # foot
struct = struct.removeSplitter()
o1=doc.addObject("Part::Feature","Frame"); o1.Shape=struct

# ===== Pulleys + shafts =====
pulleys = cylY(PR, C1, -BELT_W/2, AXIS_Z, BELT_W).fuse(cylY(PR, C2, -BELT_W/2, AXIS_Z, BELT_W))
for cx in (C1, C2):
    pulleys = pulleys.fuse(cylY(15.0, cx, -SIDE_Y-FR_T-40, AXIS_Z, BELT_W+2*(SIDE_Y+FR_T+40-BELT_W/2)))  # shaft
o2=doc.addObject("Part::Feature","Pulleys"); o2.Shape=pulleys.removeSplitter()

# ===== Belt loop (stadium band wrapping both pulleys) =====
def stadium(R):
    s = box(C1, -BELT_W/2, AXIS_Z-R, C2-C1, BELT_W, 2*R)
    return s.fuse(cylY(R, C1, -BELT_W/2, AXIS_Z, BELT_W)).fuse(cylY(R, C2, -BELT_W/2, AXIS_Z, BELT_W))
belt = stadium(PR+4.0).cut(stadium(PR)).removeSplitter()
o3=doc.addObject("Part::Feature","Belt"); o3.Shape=belt

# ===== Slider bed =====
bed = box(C1+60, -(BELT_W/2+5), BED_Z0, (C2-C1)-120, BELT_W+10, 6.0)
o4=doc.addObject("Part::Feature","SliderBed"); o4.Shape=bed

# ===== Gearmotor at the drive end (outboard of right frame) =====
gm = cylY(45.0, C2, SIDE_Y+FR_T+10, AXIS_Z, 170.0)                 # motor body
gm = gm.fuse(box(C2-70, SIDE_Y+FR_T, AXIS_Z-70, 140, 70, 140))     # gearbox
o5=doc.addObject("Part::Feature","Gearmotor"); o5.Shape=gm.removeSplitter()

# ===== Guide rails along belt edges =====
rails = box(C1, -(BELT_W/2+8), AXIS_Z+PR+4, C2-C1, 8, 35)
rails = rails.fuse(box(C1, BELT_W/2, AXIS_Z+PR+4, C2-C1, 8, 35))
o6=doc.addObject("Part::Feature","GuideRails"); o6.Shape=rails.removeSplitter()

doc.recompute()
objs=[o1,o2,o3,o4,o5,o6]
out=r"C:\Users\madhu\Documents"
Part.export(objs, os.path.join(out,"conveyor.step"))
doc.saveAs(os.path.join(out,"conveyor.FCStd"))
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception: pass
print("Conveyor: L=%.0f mm, belt=%.0f mm, belt-top=%.0f mm" % (L,BELT_W,AXIS_Z+PR+4))
for o in objs: print("  %-10s valid=%s"%(o.Name,o.Shape.isValid()))
print("Exported conveyor .step/.FCStd")
