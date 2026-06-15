# cylinder_fix.py - improved barrel (thicker wall + port reinforcement bosses) + re-run FEM.
import FreeCAD as App
from FreeCAD import Vector
import Part, ObjectsFem, os
from femmesh.gmshtools import GmshTools
from femtools import ccxtools
D=r"C:\Users\madhu\Documents"; BIN=r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\bin"
PRESSURE_MPA=20.0; YIELD=355.0
p=App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Ccx")
p.SetBool("UseStandardCcxLocation",False); p.SetString("ccxBinaryPath",os.path.join(BIN,"ccx.exe"))
App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Gmsh").SetString("gmshBinaryPath",os.path.join(BIN,"gmsh.exe"))

BORE_R=31.5; TUBE_OR=42.0; tube0=30.0; tubeL=260.0     # wall 6 -> 10.5 mm
def cylX(r,x,L): return Part.makeCylinder(r,L,Vector(x,0,0),Vector(1,0,0))
doc=App.newDocument("CylBarrelV2")
barrel=cylX(TUBE_OR,tube0,tubeL).cut(cylX(BORE_R,tube0-1,tubeL+2))
for xc in (50.0,270.0):                                  # reinforcing bosses (R16 pad)
    barrel=barrel.fuse(Part.makeCylinder(16.0,18.0,Vector(xc,0,TUBE_OR-3),Vector(0,0,1)))
barrel=barrel.removeSplitter()
for xc in (50.0,270.0):                                  # port holes Ø10
    barrel=barrel.cut(Part.makeCylinder(5.0,90.0,Vector(xc,0,-45),Vector(0,0,1)))
# try to fillet the port-mouth edges (reduces the concentration)
try:
    fe=[e for e in barrel.Edges if isinstance(getattr(e,'Curve',None),Part.Circle)
        and abs(e.Curve.Radius-5.0)<0.3]
    if fe: barrel=barrel.makeFillet(1.5, fe)
except Exception as ex: print("(fillet skipped:",ex,")")
obj=doc.addObject("Part::Feature","Barrel"); obj.Shape=barrel; doc.recompute()
doc.saveAs(os.path.join(D,"cylinder_barrel_v2.FCStd"))

# ---- FEM (same load case as v1) ----
fix_idx,minx=None,1e9; pres=[]
for i,f in enumerate(obj.Shape.Faces):
    s=f.Surface
    if isinstance(s,Part.Plane):
        if abs(s.Axis.x)>0.9 and f.CenterOfMass.x<minx: minx=f.CenterOfMass.x; fix_idx=i+1
    elif isinstance(s,Part.Cylinder):
        r=s.Radius
        if (31.0<r<32.0) or (4.5<r<5.5): pres.append("Face%d"%(i+1))
print("fixed Face%d  pressurized faces=%d"%(fix_idx,len(pres)))
an=ObjectsFem.makeAnalysis(doc,"Analysis")
sv=ObjectsFem.makeSolverCalculiXCcxTools(doc,"CalculiX"); sv.GeometricalNonlinearity="linear"
sv.ThermoMechSteadyState=False; sv.MatrixSolverType="default"; sv.IterationsControlParameterTimeUse=False; an.addObject(sv)
mat=ObjectsFem.makeMaterialSolid(doc,"Steel"); m=mat.Material
m["Name"]="Steel-E355"; m["YoungsModulus"]="210000 MPa"; m["PoissonRatio"]="0.30"; m["Density"]="7850 kg/m^3"
mat.Material=m; an.addObject(mat)
fx=ObjectsFem.makeConstraintFixed(doc,"Fixed"); fx.References=[(obj,"Face%d"%fix_idx)]; an.addObject(fx)
pr=ObjectsFem.makeConstraintPressure(doc,"Pressure"); pr.References=[(obj,fn) for fn in pres]
pr.Pressure="%f MPa"%PRESSURE_MPA; pr.Reversed=False; an.addObject(pr)
me=ObjectsFem.makeMeshGmsh(doc,"Mesh"); me.Shape=obj
me.CharacteristicLengthMax=5.0; me.CharacteristicLengthMin=1.2; me.ElementOrder="1st"; an.addObject(me)
doc.recompute(); GmshTools(me).create_mesh()
print("mesh nodes=%d"%me.FemMesh.NodeCount)
wd=os.path.join(D,"fem_cyl2"); os.makedirs(wd,exist_ok=True)
fea=ccxtools.FemToolsCcx(an,sv); fea.setup_working_dir(wd); fea.update_objects(); fea.setup_ccx()
if not fea.check_prerequisites():
    fea.purge_results(); fea.write_inp_file(); fea.ccx_run()
    from feminout import importCcxFrdResults
    try: importCcxFrdResults.importFrd(os.path.join(wd,"Mesh.frd"),an)
    except Exception as e: print("frd:",e)
res=[o for o in doc.Objects if o.isDerivedFrom("Fem::FemResultObject") and getattr(o,"vonMises",None)]
if res:
    vm=max(res[0].vonMises)
    print("RESULT_V2 vonMises=%.1f MPa  FOS=%.1f (was 280.3 MPa / FOS 1.3)"%(vm,YIELD/vm))
    doc.save()
else: print("NO RESULTS")
