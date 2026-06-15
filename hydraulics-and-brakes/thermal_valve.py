# thermal_valve.py - steady-state THERMAL FEM of the valve body.
# Hot oil (90 C) on internal wetted faces; mounting/base face heat-sunk to 40 C.
import FreeCAD as App
import Part, ObjectsFem, os
from femmesh.gmshtools import GmshTools
from femtools import ccxtools
D=r"C:\Users\madhu\Documents"; BIN=r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\bin"
T_HOT="363.15 K"   # 90 C oil
T_COLD="313.15 K"  # 40 C heat-sink at the base
p=App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Ccx")
p.SetBool("UseStandardCcxLocation",False); p.SetString("ccxBinaryPath",os.path.join(BIN,"ccx.exe"))
App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Gmsh").SetString("gmshBinaryPath",os.path.join(BIN,"gmsh.exe"))

doc=App.openDocument(os.path.join(D,"hydraulic_valve_body.FCStd"))
# remove prior FEM objects so we start clean for the thermal study
for o in list(doc.Objects):
    if o.isDerivedFrom("Fem::FemAnalysis") or o.isDerivedFrom("Fem::FemResultObject") \
       or "Fem::" in o.TypeId or o.Name in ("Mesh","Results","Results_Mesh"):
        try: doc.removeObject(o.Name)
        except Exception: pass
doc.recompute()
obj=doc.getObject("ValveBody")

base_idx,minz=None,1e9; internal=[]
for i,f in enumerate(obj.Shape.Faces):
    s=f.Surface
    if isinstance(s,Part.Plane):
        if abs(s.Axis.z)>0.9 and f.CenterOfMass.z<minz: minz=f.CenterOfMass.z; base_idx=i+1
    elif isinstance(s,Part.Cylinder):
        r=s.Radius
        if (7.5<r<11.5) or (3.6<r<4.3): internal.append("Face%d"%(i+1))
print("base Face%d  internal faces=%d"%(base_idx,len(internal)))

an=ObjectsFem.makeAnalysis(doc,"Thermal")
sv=ObjectsFem.makeSolverCalculiXCcxTools(doc,"CalculiX")
sv.AnalysisType="thermomech"; sv.ThermoMechSteadyState=True; sv.MatrixSolverType="default"
an.addObject(sv)
mat=ObjectsFem.makeMaterialSolid(doc,"DI"); m=mat.Material
m["Name"]="Ductile Iron"; m["YoungsModulus"]="170000 MPa"; m["PoissonRatio"]="0.28"; m["Density"]="7100 kg/m^3"
m["ThermalConductivity"]="50 W/m/K"; m["SpecificHeat"]="460 J/kg/K"; m["ThermalExpansionCoefficient"]="0.000011 m/m/K"
mat.Material=m; an.addObject(mat)

# fixed (mechanical) at base so the coupled solve isn't rigid
fx=ObjectsFem.makeConstraintFixed(doc,"Fixed"); fx.References=[(obj,"Face%d"%base_idx)]; an.addObject(fx)
# hot internal surfaces
th=ObjectsFem.makeConstraintTemperature(doc,"HotOil"); th.References=[(obj,fn) for fn in internal]
try: th.Temperature=T_HOT
except Exception as e: print("hot set:",e)
an.addObject(th)
# cold base
tc=ObjectsFem.makeConstraintTemperature(doc,"ColdBase"); tc.References=[(obj,"Face%d"%base_idx)]
try: tc.Temperature=T_COLD
except Exception as e: print("cold set:",e)
an.addObject(tc)
# initial temperature (required for thermomech)
it=ObjectsFem.makeConstraintInitialTemperature(doc,"InitTemp")
try: it.initialTemperature=293.15
except Exception as e:
    try: it.Temperature="293.15 K"
    except Exception as e2: print("init set:",e,e2)
an.addObject(it)

me=ObjectsFem.makeMeshGmsh(doc,"Mesh"); me.Shape=obj
me.CharacteristicLengthMax=4.0; me.CharacteristicLengthMin=1.0; me.ElementOrder="1st"; an.addObject(me)
doc.recompute(); GmshTools(me).create_mesh()
print("mesh nodes=%d"%me.FemMesh.NodeCount)

wd=os.path.join(D,"fem_thermal"); os.makedirs(wd,exist_ok=True)
fea=ccxtools.FemToolsCcx(an,sv); fea.setup_working_dir(wd); fea.update_objects(); fea.setup_ccx()
msg=fea.check_prerequisites(); print("prereq:",repr(msg))
if not msg:
    fea.purge_results(); fea.write_inp_file(); fea.ccx_run()
    from feminout import importCcxFrdResults
    try: importCcxFrdResults.importFrd(os.path.join(wd,"Mesh.frd"),an)
    except Exception as e: print("frd:",e)
res=[o for o in doc.Objects if o.isDerivedFrom("Fem::FemResultObject") and getattr(o,"Temperature",None)]
if res and res[0].Temperature:
    T=res[0].Temperature
    print("RESULT Temp(K) min=%.1f max=%.1f  => %.0f..%.0f C"%(min(T),max(T),min(T)-273.15,max(T)-273.15))
    doc.saveAs(os.path.join(D,"valve_thermal.FCStd"))
else:
    print("NO TEMPERATURE RESULT")
