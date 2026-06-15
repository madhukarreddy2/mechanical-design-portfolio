# l_bracket_drawing.py - generate a TechDraw engineering blueprint (PDF) of the L-bracket.
# MUST be run inside the FreeCAD GUI (View -> Panels -> Python console):
#   exec(open(r"C:\Users\madhu\Documents\l_bracket_drawing.py").read())
import FreeCAD as App
import os

OUT = r"C:\Users\madhu\Documents"
TEMPLATE = r"C:\Users\madhu\AppData\Local\Programs\FreeCAD 1.1\data\Mod\TechDraw\Templates\Default_Template_A4_Landscape.svg"

# --- 1) Get the bracket: use the open doc if it has one, else open the saved file ---
def find_bracket():
    for d in App.listDocuments().values():
        for o in d.Objects:
            if o.Name == "LBracket" or o.Label == "LBracket":
                return d, o
    return None, None

doc, part = find_bracket()
if part is None:
    doc = App.openDocument(os.path.join(OUT, "l_bracket.FCStd"))
    _, part = find_bracket()
App.setActiveDocument(doc.Name)

# --- 2) Create the drawing page from the A4 template ---
page = doc.addObject("TechDraw::DrawPage", "Page")
template = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
template.Template = TEMPLATE
page.Template = template

# fill in the title block where the field names allow (varies by template; stay tolerant)
try:
    texts = dict(template.EditableTexts)
    for k in list(texts.keys()):
        kl = k.lower()
        if "title" in kl and "sub" not in kl:
            texts[k] = "L-BRACKET"
        elif "author" in kl or "drawn" in kl or "name" in kl:
            texts[k] = "FreeCAD"
        elif "scale" in kl:
            texts[k] = "AUTO"
        elif "date" in kl:
            texts[k] = "2026-06-12"
    template.EditableTexts = texts
except Exception as e:
    print("(title block fields left default:", e, ")")

# --- 3) Standard multi-view projection group: front + top + right + isometric ---
pg = doc.addObject("TechDraw::DrawProjGroup", "Views")
page.addView(pg)
pg.Source = [part]
pg.ScaleType = "Automatic"          # fit the part to the sheet
pg.ProjectionType = "Third angle"   # ISO/ASME third-angle layout

pg.addProjection("Front")           # the anchor view
pg.addProjection("Top")
pg.addProjection("Right")
pg.addProjection("FrontTopRight")   # isometric-style corner view

# center the group on the sheet
pg.X = 145
pg.Y = 110
doc.recompute()

# --- 4) Auto-dimensions: overall sizes + hole diameter, placed by geometry ---
import Part

def get_view(t):
    vs = [v for v in pg.Views if v.Type == t]
    return vs[0] if vs else None

def extreme_vertex_idx(view):
    """Return (leftIdx, rightIdx, bottomIdx, topIdx, minX, maxX, minY, maxY)."""
    pts = [(i, p.x, p.y) for i, p in enumerate(view.getVisibleVertexes())]
    bx = sorted(pts, key=lambda t: t[1])
    by = sorted(pts, key=lambda t: t[2])
    return (bx[0][0], bx[-1][0], by[0][0], by[-1][0],
            bx[0][1], bx[-1][1], by[0][2], by[-1][2])

_dim_n = [0]
def add_dim(view, dtype, refs, lx, ly):
    _dim_n[0] += 1
    d = doc.addObject("TechDraw::DrawViewDimension", "Dim%d" % _dim_n[0])
    page.addView(d)
    d.Type = dtype
    d.References2D = (view, refs)
    d.X, d.Y = lx, ly            # label position, in the view's local coords
    return d

def dimension_overall(view, do_width=True, do_height=True):
    if view is None:
        return
    iL, iR, iB, iT, minX, maxX, minY, maxY = extreme_vertex_idx(view)
    if do_width:
        add_dim(view, "DistanceX", ["Vertex%d" % iL, "Vertex%d" % iR],
                0, minY - 12)            # below the view
    if do_height:
        add_dim(view, "DistanceY", ["Vertex%d" % iB, "Vertex%d" % iT],
                minX - 14, 0)            # left of the view

def dimension_first_hole(view):
    if view is None:
        return
    for i, e in enumerate(view.getVisibleEdges()):
        if isinstance(e.Curve, Part.Circle):
            c = e.Curve.Center
            add_dim(view, "Diameter", ["Edge%d" % i], c.x + 14, c.y + 14)
            return

front = get_view("Front")
top   = get_view("Top")
right = get_view("Right")

dimension_overall(front, do_width=True,  do_height=True)   # 60 wide x 50 tall
dimension_overall(top,   do_width=False, do_height=True)   # 40 deep
dimension_first_hole(top)                                  # one hole diameter (Ø7)
doc.recompute()

# --- 5) Export to PDF ---
pdf_path = os.path.join(OUT, "l_bracket_drawing.pdf")
try:
    import TechDrawGui
    TechDrawGui.exportPageAsPdf(page, pdf_path)
    print("PDF exported ->", pdf_path)
except Exception as e:
    print("PDF export needs the GUI. Error:", e)
    print("You can still File -> Export the page manually as PDF.")

doc.recompute()
doc.save()
print("Drawing page created on document:", doc.Name)
