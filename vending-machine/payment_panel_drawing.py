# payment_panel_drawing.py - dimensioned blueprint of the payment panel. Run in the GUI:
#   exec(open(r"C:\Users\madhu\Documents\payment_panel_drawing.py").read())
import FreeCAD as App, Part, os, math
OUT = r"C:\Users\madhu\Documents"
TEMPLATE = r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\data\Mod\TechDraw\Templates\Default_Template_A4_Landscape.svg"
FCSTD, OBJ, TITLE, PDF = "payment_panel.FCStd", "PaymentPanel", "PAYMENT PANEL", "payment_panel_drawing.pdf"

doc = None
for d in App.listDocuments().values():
    if d.getObject(OBJ): doc = d; break
if doc is None: doc = App.openDocument(os.path.join(OUT, FCSTD))
App.setActiveDocument(doc.Name)
part = doc.getObject(OBJ)
for o in list(doc.Objects):
    if o.TypeId.startswith("TechDraw::"): doc.removeObject(o.Name)
doc.recompute()

page = doc.addObject("TechDraw::DrawPage", "Page")
tmpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template"); tmpl.Template = TEMPLATE; page.Template = tmpl
try:
    t = dict(tmpl.EditableTexts)
    for k in list(t.keys()):
        kl = k.lower()
        if "title" in kl and "sub" not in kl: t[k] = TITLE
        elif "date" in kl: t[k] = "2026-06-12"
        elif "scale" in kl: t[k] = "AUTO"
    tmpl.EditableTexts = t
except Exception: pass

pg = doc.addObject("TechDraw::DrawProjGroup", "Views"); page.addView(pg)
pg.Source = [part]; pg.ScaleType = "Automatic"; pg.ProjectionType = "Third angle"
for nm in ("Front", "Top", "Right", "FrontTopRight"): pg.addProjection(nm)
pg.X = 145; pg.Y = 105
doc.recompute()

def view(t):
    v = [x for x in pg.Views if x.Type == t]; return v[0] if v else None
_n = [0]
def add_dim(v, dt, refs, lx, ly):
    _n[0] += 1; d = doc.addObject("TechDraw::DrawViewDimension", "Dim%d" % _n[0])
    page.addView(d); d.Type = dt; d.References2D = (v, refs); d.X, d.Y = lx, ly
def overall(v, w=True, h=True):
    if not v: return
    pts = [(i, p.x, p.y) for i, p in enumerate(v.getVisibleVertexes())]
    bx = sorted(pts, key=lambda t: t[1]); by = sorted(pts, key=lambda t: t[2])
    if w: add_dim(v, "DistanceX", ["Vertex%d" % bx[0][0], "Vertex%d" % bx[-1][0]], 0, by[0][2] - 16)
    if h: add_dim(v, "DistanceY", ["Vertex%d" % by[0][0], "Vertex%d" % by[-1][0]], bx[0][1] - 18, 0)
def hole(v):
    if not v: return
    cs = []
    for i, e in enumerate(v.getVisibleEdges()):
        if isinstance(e.Curve, Part.Circle):
            r = e.Curve.Radius
            if e.isClosed() or abs(e.Length - 2 * math.pi * r) < 1e-3: cs.append((i, r, e.Curve.Center))
    if cs:
        i, r, c = max(cs, key=lambda t: t[1]); add_dim(v, "Diameter", ["Edge%d" % i], c.x + 12, c.y + 12)

overall(view("Front"), True, True)
hole(view("Front"))
doc.recompute()

pdf = os.path.join(OUT, PDF)
try:
    import TechDrawGui; TechDrawGui.exportPageAsPdf(page, pdf); print("PDF ->", pdf)
except Exception as e:
    print("PDF needs GUI:", e)
doc.recompute(); doc.save(); print("Blueprint created:", TITLE)
