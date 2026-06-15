# cylinder_fem.py - structural FEM of the hydraulic-cylinder BARREL under internal pressure.
import FreeCAD as App
import Part, ObjectsFem, os
from femmesh.gmshtools import GmshTools
from femtools import ccxtools
D=r"C:\Users\madhu\Documents"; BIN=r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\bin"
PRESSURE_MPA=20.0   # 200 bar working
YIELD=355.0         # E355 / ST52 tube steel yield
p=App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Ccx")
p.SetBool("UseStandardCcxLocation",False); p.SetString("ccxBinaryPath",os.path.join(BIN,"ccx.exe"))
App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Gmsh").SetString("gmshBinaryPath",os.path.join(BIN,"gmsh.exe"))

doc=App.openDocument(os.path.join(D,"hydraulic_cylinder.FCStd"))
obj=doc.getObject("Barrel"); doc.recompute()

fix_idx,minx=None,1e9; pres=[]
for i,f in enumerate(obj.Shape.Faces):
    s=f.Surface
    if isinstance(s,Part.Plane):
        if abs(s.Axis.x)>0.9 and f.CenterOfMass.x<minx: minx=f.CenterOfMass.x; fix_idx=i+1
    elif isinstance(s,Part.Cylinder):
        r=s.Radius
        if (31.0<r<32.0) or (4.5<r<5.5): pres.append("Face%d"%(i+1))
print("fixed Face%d x=%.1f  pressurized faces=%d"%(fix_idx,minx,len(pres)))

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

wd=os.path.join(D,"fem_cyl"); os.makedirs(wd,exist_ok=True)
fea=ccxtools.FemToolsCcx(an,sv); fea.setup_working_dir(wd); fea.update_objects(); fea.setup_ccx()
if not fea.check_prerequisites():
    fea.purge_results(); fea.write_inp_file(); fea.ccx_run()
    from feminout import importCcxFrdResults
    try: importCcxFrdResults.importFrd(os.path.join(wd,"Mesh.frd"),an)
    except Exception as e: print("frd:",e)
res=[o for o in doc.Objects if o.isDerivedFrom("Fem::FemResultObject") and getattr(o,"vonMises",None)]
if res:
    vm=max(res[0].vonMises); dp=max(res[0].DisplacementLengths)
    # thick-wall hand check
    a,b=31.5,37.5; hoop=PRESSURE_MPA*(b*b+a*a)/(b*b-a*a)
    print("RESULT vonMises=%.1f MPa  disp=%.4f mm  FOS=%.1f"%(vm,dp,YIELD/vm))
    print("HANDCHECK Lame hoop=%.1f MPa (inner wall)"%hoop)
    doc.save()
else: print("NO RESULTS")
