# vending_machine_drawing.py - General-Arrangement (GA) blueprint of the vending machine.
# Shows the EXTERIOR (cabinet, door frame, payments, delivery bin) with overall dims.
# Interior coils are omitted so the GA stays readable and the projection stays fast.
# MUST run inside the FreeCAD GUI:
#   exec(open(r"C:\Users\madhu\Documents\vending_machine_drawing.py").read())
import FreeCAD as App
import Part, os

OUT = r"C:\Users\madhu\Documents"
TEMPLATE = r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\data\Mod\TechDraw\Templates\Default_Template_A4_Landscape.svg"
SHOW = ["Cabinet", "DoorFrame", "Payments", "DeliveryBin"]   # exterior-visible parts

# --- open the machine (use open doc if present) ---
doc = None
for d in App.listDocuments().values():
    if d.getObject("Cabinet") and d.getObject("Coils"):
        doc = d; break
if doc is None:
    doc = App.openDocument(os.path.join(OUT, "vending_machine.FCStd"))
App.setActiveDocument(doc.Name)
src = [doc.getObject(n) for n in SHOW if doc.getObject(n)]

# --- idempotent: clear previous TechDraw objects ---
for o in list(doc.Objects):
    if o.TypeId.startswith("TechDraw::"):
        doc.removeObject(o.Name)
doc.recompute()

# --- page + template + title block ---
page = doc.addObject("TechDraw::DrawPage", "Page")
template = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
template.Template = TEMPLATE
page.Template = template
try:
    texts = dict(template.EditableTexts)
    for k in list(texts.keys()):
        kl = k.lower()
        if "title" in kl and "sub" not in kl: texts[k] = "VENDING MACHINE - GA"
        elif "author" in kl or "drawn" in kl or "name" in kl: texts[k] = "FreeCAD"
        elif "scale" in kl: texts[k] = "AUTO"
        elif "date" in kl: texts[k] = "2026-06-12"
    template.EditableTexts = texts
except Exception as e:
    print("(title block left default:", e, ")")

# --- multi-view projection of the exterior ---
pg = doc.addObject("TechDraw::DrawProjGroup", "Views")
page.addView(pg)
pg.Source = src
pg.ScaleType = "Automatic"
pg.ProjectionType = "Third angle"
for nm in ("Front", "Top", "Right", "FrontTopRight"):
    pg.addProjection(nm)
pg.X = 140; pg.Y = 105
doc.recompute()

# --- auto-dimensions by geometry ---
def get_view(t):
    vs = [v for v in pg.Views if v.Type == t]
    return vs[0] if vs else None

def extreme_idx(view):
    pts = [(i, p.x, p.y) for i, p in enumerate(view.getVisibleVertexes())]
    bx = sorted(pts, key=lambda t: t[1]); by = sorted(pts, key=lambda t: t[2])
    return bx[0][0], bx[-1][0], by[0][0], by[-1][0], bx[0][1], bx[-1][1], by[0][2], by[-1][2]

_n = [0]
def add_dim(view, dtype, refs, lx, ly):
    _n[0] += 1
    d = doc.addObject("TechDraw::DrawViewDimension", "Dim%d" % _n[0])
    page.addView(d); d.Type = dtype; d.References2D = (view, refs); d.X, d.Y = lx, ly

def overall(view, do_w=True, do_h=True):
    if view is None: return
    iL, iR, iB, iT, minX, maxX, minY, maxY = extreme_idx(view)
    if do_w: add_dim(view, "DistanceX", ["Vertex%d" % iL, "Vertex%d" % iR], 0, minY - 18)
    if do_h: add_dim(view, "DistanceY", ["Vertex%d" % iB, "Vertex%d" % iT], minX - 20, 0)

overall(get_view("Front"), do_w=True, do_h=True)    # width 850 + height 1830
overall(get_view("Right"), do_w=True, do_h=False)   # depth 780
doc.recompute()

# --- Bill of materials table (Spreadsheet rendered onto the sheet) ---
bom = doc.addObject("Spreadsheet::Sheet", "BOM")
rows = [("ITEM", "QTY", "DESCRIPTION"),
        ("1", "1", "Cabinet (850x780x1830)"),
        ("2", "6", "Shelf + 4 racks"),
        ("3", "24", "Coil dispenser"),
        ("4", "6", "Rear motor plate (NEMA-17 x4)"),
        ("5", "1", "Curved chute"),
        ("6", "1", "Delivery bin"),
        ("7", "1", "Payment panel (cash/card/tap)"),
        ("8", "1", "Door frame")]
for r, (a, b, c) in enumerate(rows, start=1):
    bom.set("A%d" % r, a); bom.set("B%d" % r, b); bom.set("C%d" % r, c)
doc.recompute()
bview = doc.addObject("TechDraw::DrawViewSpreadsheet", "BOMTable")
page.addView(bview); bview.Source = bom
bview.X = 232; bview.Y = 55
doc.recompute()

# --- export PDF ---
pdf = os.path.join(OUT, "vending_machine_drawing.pdf")
try:
    import TechDrawGui
    TechDrawGui.exportPageAsPdf(page, pdf)
    print("PDF exported ->", pdf)
except Exception as e:
    print("PDF export needs the GUI:", e)

doc.recompute(); doc.save()
print("GA blueprint created on:", doc.Name)
