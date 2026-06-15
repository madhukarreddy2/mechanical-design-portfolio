# vending_machine_section.py - CROSS-SECTION of the machine.
# Robust approach: physically cut the assembly in half (remove the x>0 side) and draw a
# normal view of the exposed face -> shows the 6 stacked shelves + coil sections.
# Avoids TechDraw DrawViewSection (whose section-CS build is unreliable here).
#   exec(open(r"C:\Users\madhu\Documents\vending_machine_section.py").read())
import FreeCAD as App
from FreeCAD import Vector
import Part, os, math
OUT = r"C:\Users\madhu\Documents"
TEMPLATE = r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\data\Mod\TechDraw\Templates\Default_Template_A4_Landscape.svg"
SHOW = ["Cabinet", "Shelves", "MotorPlates", "CurvedChute", "DeliveryBin", "DoorFrame", "Coils"]

doc = None
for d in App.listDocuments().values():
    if d.getObject("Cabinet") and d.getObject("Coils"): doc = d; break
if doc is None: doc = App.openDocument(os.path.join(OUT, "vending_machine.FCStd"))
App.setActiveDocument(doc.Name)

bb = doc.getObject("Cabinet").Shape.BoundBox
W, Dp, Hh = bb.XLength, bb.YLength, bb.ZLength

shapes = [doc.getObject(n).Shape for n in SHOW if doc.getObject(n)]
comp = Part.makeCompound(shapes)
cutbox = Part.makeBox(W + 200, Dp + 400, Hh + 400, Vector(0, bb.YMin - 200, bb.ZMin - 200))  # remove x>0
section = comp.cut(cutbox)
if doc.getObject("SectionCut"): doc.removeObject("SectionCut")
secobj = doc.addObject("Part::Feature", "SectionCut"); secobj.Shape = section
doc.recompute()

for o in list(doc.Objects):
    if o.TypeId.startswith("TechDraw::"): doc.removeObject(o.Name)
doc.recompute()

page = doc.addObject("TechDraw::DrawPage", "Page")
tmpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template"); tmpl.Template = TEMPLATE; page.Template = tmpl
try:
    t = dict(tmpl.EditableTexts)
    for k in list(t.keys()):
        kl = k.lower()
        if "title" in kl and "sub" not in kl: t[k] = "VENDING MACHINE - SECTION"
        elif "date" in kl: t[k] = "2026-06-12"
        elif "scale" in kl: t[k] = "AUTO"
    tmpl.EditableTexts = t
except Exception: pass

# normal projection of the cut solid, looking along -X at the exposed section face
view = doc.addObject("TechDraw::DrawViewPart", "Section")
page.addView(view)
view.Source = [secobj]
view.Direction = Vector(1, 0, 0)       # Right view -> Y across, Z up: shows the 6 shelves
view.ScaleType = "Automatic"
view.X = 145; view.Y = 110
doc.recompute()

# overall dims (depth + height) from the section view
def add_dim(dt, refs, lx, ly, n=[0]):
    n[0] += 1; dd = doc.addObject("TechDraw::DrawViewDimension", "Dim%d" % n[0])
    page.addView(dd); dd.Type = dt; dd.References2D = (view, refs); dd.X, dd.Y = lx, ly
pts = [(i, p.x, p.y) for i, p in enumerate(view.getVisibleVertexes())]
if pts:
    bx = sorted(pts, key=lambda t: t[1]); by = sorted(pts, key=lambda t: t[2])
    add_dim("DistanceX", ["Vertex%d" % bx[0][0], "Vertex%d" % bx[-1][0]], 0, by[0][2] - 20)    # depth
    add_dim("DistanceY", ["Vertex%d" % by[0][0], "Vertex%d" % by[-1][0]], bx[0][1] - 22, 0)    # height
doc.recompute()

pdf = os.path.join(OUT, "vending_machine_section.pdf")
try:
    import TechDrawGui; TechDrawGui.exportPageAsPdf(page, pdf); print("PDF ->", pdf)
except Exception as e:
    print("PDF needs GUI:", e)
doc.recompute()
doc.saveAs(os.path.join(OUT, "vending_machine_section.FCStd"))
print("Section built. cut valid:", section.isValid())
