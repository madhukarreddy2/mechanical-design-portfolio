# valve_fem.py - structural FEM of the hydraulic valve body under working pressure.
# Load case: internal hydraulic pressure on the bore + grooves + ports; base fixed.
# Solver: CalculiX (bundled). Mesh: Gmsh (bundled). Outputs von Mises stress + displacement.
import FreeCAD as App
import Part, ObjectsFem, os
from femmesh.gmshtools import GmshTools
from femtools import ccxtools

D = r"C:\Users\madhu\Documents"
BIN = r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\bin"
PRESSURE_MPA = 25.0       # 250 bar working pressure
YIELD_MPA = 276.0         # ductile iron ~grade 65-45-12 yield

# point FreeCAD at the bundled solver/mesher
p = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Ccx")
p.SetBool("UseStandardCcxLocation", False)
p.SetString("ccxBinaryPath", os.path.join(BIN, "ccx.exe"))
App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/Gmsh").SetString("gmshBinaryPath", os.path.join(BIN, "gmsh.exe"))

doc = App.openDocument(os.path.join(D, "hydraulic_valve_body.FCStd"))
obj = doc.getObject("ValveBody")
doc.recompute()

# classify faces by geometry
fixed_idx, minz = None, 1e9
pres_refs = []
for i, f in enumerate(obj.Shape.Faces):
    s = f.Surface
    if isinstance(s, Part.Plane):
        if abs(s.Axis.z) > 0.9 and f.CenterOfMass.z < minz:
            minz = f.CenterOfMass.z; fixed_idx = i + 1
    elif isinstance(s, Part.Cylinder):
        r = s.Radius
        if (7.5 < r < 11.5) or (3.6 < r < 4.3):       # bore+grooves or ports (excl. mounting 4.5 / c'bore 7)
            pres_refs.append("Face%d" % (i + 1))
print("fixed face: Face%d (z=%.1f)  |  pressurized faces: %d" % (fixed_idx, minz, len(pres_refs)))

analysis = ObjectsFem.makeAnalysis(doc, "Analysis")
solver = ObjectsFem.makeSolverCalculiXCcxTools(doc, "CalculiX")
solver.GeometricalNonlinearity = "linear"; solver.ThermoMechSteadyState = False
solver.MatrixSolverType = "default"; solver.IterationsControlParameterTimeUse = False
analysis.addObject(solver)

mat = ObjectsFem.makeMaterialSolid(doc, "DuctileIron")
m = mat.Material
m["Name"] = "Ductile Iron"; m["YoungsModulus"] = "170000 MPa"; m["PoissonRatio"] = "0.28"; m["Density"] = "7100 kg/m^3"
mat.Material = m
analysis.addObject(mat)

fixed = ObjectsFem.makeConstraintFixed(doc, "Fixed")
fixed.References = [(obj, "Face%d" % fixed_idx)]
analysis.addObject(fixed)

pres = ObjectsFem.makeConstraintPressure(doc, "Pressure")
pres.References = [(obj, fn) for fn in pres_refs]
pres.Pressure = "%f MPa" % PRESSURE_MPA
pres.Reversed = False
analysis.addObject(pres)

mesh = ObjectsFem.makeMeshGmsh(doc, "Mesh")
mesh.Shape = obj
mesh.CharacteristicLengthMax = 4.0
mesh.CharacteristicLengthMin = 1.0
mesh.ElementOrder = "1st"          # 1st-order tets: robust (no nonpositive-jacobian on curves)
analysis.addObject(mesh)
doc.recompute()
gm = GmshTools(mesh)
gm.create_mesh()
print("mesh: %d nodes, %d volumes" % (mesh.FemMesh.NodeCount, mesh.FemMesh.VolumeCount))

wd = os.path.join(D, "fem_work2")
os.makedirs(wd, exist_ok=True)
fea = ccxtools.FemToolsCcx(analysis, solver)
fea.setup_working_dir(wd)
fea.update_objects()
fea.setup_ccx()
msg = fea.check_prerequisites()
print("prereq:", repr(msg))
if not msg:
    fea.purge_results()
    fea.write_inp_file()
    fea.ccx_run()
    from feminout import importCcxFrdResults
    try:
        importCcxFrdResults.importFrd(os.path.join(wd, "Mesh.frd"), analysis)
    except Exception as e:
        print("frd import note:", e)
else:
    print("PREREQ FAIL:", msg)

res = None
for o in doc.Objects:
    if o.isDerivedFrom("Fem::FemResultObject") and getattr(o, "vonMises", None):
        res = o
if res and res.vonMises:
    vm = max(res.vonMises); disp = max(res.DisplacementLengths)
    print("RESULT max von Mises = %.1f MPa" % vm)
    print("RESULT max displacement = %.4f mm" % disp)
    print("RESULT factor of safety (vs %.0f MPa yield) = %.2f" % (YIELD_MPA, YIELD_MPA / vm))
    doc.save()
else:
    print("NO RESULTS - check solver run")
