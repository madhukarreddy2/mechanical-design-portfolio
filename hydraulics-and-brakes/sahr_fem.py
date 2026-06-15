import FreeCAD as App
import Part, ObjectsFem, os
from femmesh.gmshtools import GmshTools
from femtools import ccxtools
D=r"C:\Users\madhu\Documents"; BIN=r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\bin"
PRESSURE_MPA=5.0   # 50 bar hydraulic release pressure
YIELD=276.0
p=App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Ccx")
p.SetBool("UseStandardCcxLocation",False); p.SetString("ccxBinaryPath",os.path.join(BIN,"ccx.exe"))
App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Gmsh").SetString("gmshBinaryPath",os.path.join(BIN,"gmsh.exe"))
doc=App.openDocument(os.path.join(D,"sahr_actuator.FCStd"))
obj=doc.getObject("Housing"); doc.recompute()
fixed_idx,minz=None,1e9; pres=[]
for i,f in enumerate(obj.Shape.Faces):
    s=f.Surface
    if isinstance(s,Part.Plane):
        if abs(s.Axis.z)>0.9 and f.CenterOfMass.z<minz: minz=f.CenterOfMass.z; fixed_idx=i+1
    elif isinstance(s,Part.Cylinder):
        r=s.Radius
        if (37<r<39) or (12<r<14) or (3.5<r<4.5): pres.append("Face%d"%(i+1))
print("fixed Face%d z=%.1f  pressurized faces=%d"%(fixed_idx,minz,len(pres)))
an=ObjectsFem.makeAnalysis(doc,"Analysis")
sv=ObjectsFem.makeSolverCalculiXCcxTools(doc,"CalculiX"); sv.GeometricalNonlinearity="linear"
sv.ThermoMechSteadyState=False; sv.MatrixSolverType="default"; sv.IterationsControlParameterTimeUse=False; an.addObject(sv)
mat=ObjectsFem.makeMaterialSolid(doc,"DI"); m=mat.Material
m["Name"]="Ductile Iron"; m["YoungsModulus"]="170000 MPa"; m["PoissonRatio"]="0.28"; m["Density"]="7100 kg/m^3"; mat.Material=m; an.addObject(mat)
fx=ObjectsFem.makeConstraintFixed(doc,"Fixed"); fx.References=[(obj,"Face%d"%fixed_idx)]; an.addObject(fx)
pr=ObjectsFem.makeConstraintPressure(doc,"Pressure"); pr.References=[(obj,fn) for fn in pres]
pr.Pressure="%f MPa"%PRESSURE_MPA; pr.Reversed=False; an.addObject(pr)
me=ObjectsFem.makeMeshGmsh(doc,"Mesh"); me.Shape=obj; me.CharacteristicLengthMax=5.0; me.CharacteristicLengthMin=1.5; me.ElementOrder="1st"; an.addObject(me)
doc.recompute(); GmshTools(me).create_mesh()
print("mesh nodes=%d vols=%d"%(me.FemMesh.NodeCount,me.FemMesh.VolumeCount))
wd=os.path.join(D,"fem_sahr"); os.makedirs(wd,exist_ok=True)
fea=ccxtools.FemToolsCcx(an,sv); fea.setup_working_dir(wd); fea.update_objects(); fea.setup_ccx()
if not fea.check_prerequisites():
    fea.purge_results(); fea.write_inp_file(); fea.ccx_run()
    from feminout import importCcxFrdResults
    try: importCcxFrdResults.importFrd(os.path.join(wd,"Mesh.frd"),an)
    except Exception as e: print("frd:",e)
res=[o for o in doc.Objects if o.isDerivedFrom("Fem::FemResultObject") and getattr(o,"vonMises",None)]
if res:
    vm=max(res[0].vonMises); dp=max(res[0].DisplacementLengths)
    print("RESULT vonMises=%.1f MPa  disp=%.4f mm  FOS=%.1f"%(vm,dp,YIELD/vm))
    doc.save()
else: print("NO RESULTS")
