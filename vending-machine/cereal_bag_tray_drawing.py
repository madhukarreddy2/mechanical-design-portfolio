# cereal_bag_tray_drawing.py - dimensioned TechDraw blueprint of the cereal-bag tray.
# MUST run inside the FreeCAD GUI (TechDraw rendering + PDF export need the GUI):
#   exec(open(r"C:\Users\madhu\Documents\cereal_bag_tray_drawing.py").read())
import FreeCAD as App
import Part, os

OUT = r"C:\Users\madhu\Documents"
TEMPLATE = r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\data\Mod\TechDraw\Templates\Default_Template_A4_Landscape.svg"

# --- open the assembly (use the open doc if present) ---
doc = None
for d in App.listDocuments().values():
    if d.getObject("Tray") and d.getObject("Coil"):
        doc = d; break
if doc is None:
    doc = App.openDocument(os.path.join(OUT, "cereal_bag_tray.FCStd"))
App.setActiveDocument(doc.Name)
tray = doc.getObject("Tray"); coil = doc.getObject("Coil")

# --- idempotent: clear any previous TechDraw objects so re-runs stay clean ---
for o in list(doc.Objects):
    if o.TypeId.startswith("TechDraw::"):
        doc.removeObject(o.Name)
doc.recompute()

# --- page + A4 template ---
page = doc.addObject("TechDraw::DrawPage", "Page")
template = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
template.Template = TEMPLATE
page.Template = template
try:
    texts = dict(template.EditableTexts)
    for k in list(texts.keys()):
        kl = k.lower()
        if "title" in kl and "sub" not in kl: texts[k] = "CEREAL BAG TRAY"
        elif "author" in kl or "drawn" in kl or "name" in kl: texts[k] = "FreeCAD"
        elif "scale" in kl: texts[k] = "AUTO"
        elif "date" in kl: texts[k] = "2026-06-12"
    template.EditableTexts = texts
except Exception as e:
    print("(title block left default:", e, ")")

# --- multi-view projection of the WHOLE assembly (tray + coil) ---
pg = doc.addObject("TechDraw::DrawProjGroup", "Views")
page.addView(pg)
pg.Source = [tray, coil]
pg.ScaleType = "Automatic"
pg.ProjectionType = "Third angle"
for nm in ("Front", "Top", "Right", "FrontTopRight"):
    pg.addProjection(nm)
pg.X = 145; pg.Y = 105
doc.recompute()

# --- auto-dimensions by geometry ---
def get_view(t):
    vs = [v for v in pg.Views if v.Type == t]
    return vs[0] if vs else None

def extreme_idx(view):
    pts = [(i, p.x, p.y) for i, p in enumerate(view.getVisibleVertexes())]
    bx = sorted(pts, key=lambda t: t[1]); by = sorted(pts, key=lambda t: t[2])
    return (bx[0][0], bx[-1][0], by[0][0], by[-1][0],
            bx[0][1], bx[-1][1], by[0][2], by[-1][2])

_n = [0]
def add_dim(view, dtype, refs, lx, ly):
    _n[0] += 1
    d = doc.addObject("TechDraw::DrawViewDimension", "Dim%d" % _n[0])
    page.addView(d); d.Type = dtype; d.References2D = (view, refs); d.X, d.Y = lx, ly
    return d

def overall(view, do_w=True, do_h=True):
    if view is None: return
    iL, iR, iB, iT, minX, maxX, minY, maxY = extreme_idx(view)
    if do_w: add_dim(view, "DistanceX", ["Vertex%d" % iL, "Vertex%d" % iR], 0, minY - 14)
    if do_h: add_dim(view, "DistanceY", ["Vertex%d" % iB, "Vertex%d" % iT], minX - 16, 0)

def first_hole(view):
    if view is None: return
    import math
    circ = []
    for i, e in enumerate(view.getVisibleEdges()):
        if isinstance(e.Curve, Part.Circle):
            r = e.Curve.Radius
            if e.isClosed() or abs(e.Length - 2 * math.pi * r) < 1e-3:   # full circle, not a fillet arc
                circ.append((i, r, e.Curve.Center))
    if not circ: return
    i, r, c = max(circ, key=lambda t: t[1])      # largest real hole
    add_dim(view, "Diameter", ["Edge%d" % i], c.x + 12, c.y + 12)

top = get_view("Top"); front = get_view("Front")
overall(top, do_w=True, do_h=True)     # tray width (154) + length (405)
overall(front, do_w=False, do_h=True)  # overall height
first_hole(top)                        # a hole diameter callout
doc.recompute()

# --- export PDF ---
pdf = os.path.join(OUT, "cereal_bag_tray_drawing.pdf")
try:
    import TechDrawGui
    TechDrawGui.exportPageAsPdf(page, pdf)
    print("PDF exported ->", pdf)
except Exception as e:
    print("PDF export needs the GUI:", e)

doc.recompute(); doc.save()
print("Blueprint page created on:", doc.Name)
