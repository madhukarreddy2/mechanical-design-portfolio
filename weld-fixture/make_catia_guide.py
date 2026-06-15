# CATIA build guide (Word) for the body-panel weld fixture.
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
D=r"C:\Users\madhu\Documents"
doc=Document(); doc.styles['Normal'].font.name='Calibri'; doc.styles['Normal'].font.size=Pt(11)
def H0(t,s):
    doc.add_heading(t,0); p=doc.add_paragraph(s); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.font.color.rgb=RGBColor(0x55,0x55,0x55); r.font.size=Pt(12)
def H1(t): doc.add_heading(t,1)
def H2(t): doc.add_heading(t,2)
def P(t): doc.add_paragraph(t)
def NUM(items):
    for it in items: doc.add_paragraph(it,style='List Number')
def B(items):
    for it in items: doc.add_paragraph(it,style='List Bullet')
def mono(t):
    p=doc.add_paragraph(); r=p.add_run(t); r.font.name='Consolas'; r.font.size=Pt(8.5)
def img(path,cap):
    if os.path.exists(path):
        doc.add_picture(path,width=Inches(5.6)); doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
        c=doc.add_paragraph(cap); c.alignment=WD_ALIGN_PARAGRAPH.CENTER
        for r in c.runs: r.italic=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor(0x80,0x80,0x80)

CATSCRIPT = r'''Language="VBSCRIPT"
Sub CATMain()
  Dim partDoc : Set partDoc = CATIA.Documents.Add("Part")
  Dim part    : Set part = partDoc.Part
  Dim sketches: Set sketches = part.MainBody.Sketches
  Dim refPlane: Set refPlane = part.OriginElements.PlaneXY
  Dim sk      : Set sk = sketches.Add(refPlane)
  Dim f2D     : Set f2D = sk.OpenEdition()
  ' 600 x 400 rectangle centred on the origin
  f2D.CreateLine -300,-200, 300,-200
  f2D.CreateLine  300,-200, 300, 200
  f2D.CreateLine  300, 200,-300, 200
  f2D.CreateLine -300, 200,-300,-200
  sk.CloseEdition()
  Dim shapes : Set shapes = part.ShapeFactory
  Dim pad    : Set pad = shapes.AddNewPad(sk, 25)    ' base 25 mm thick
  part.Update
  ' one round locating pin (Dia 12) padded up
  Dim sk2 : Set sk2 = sketches.Add(refPlane)
  Dim g2  : Set g2 = sk2.OpenEdition()
  g2.CreateClosedCircle -150, 80, 6
  sk2.CloseEdition()
  Dim pin : Set pin = shapes.AddNewPad(sk2, 142)
  part.Update
  MsgBox "Base plate + pin created. Extend for pads, diamond pin, clamps."
End Sub'''

H0("Body-Panel Welding Fixture - CATIA Build Guide","Sheet-metal weld jig with 3-2-1 locating, round + diamond pins, and toggle clamps")
img(os.path.join(D,"fixture_iso.png"),"Target assembly: base plate, rest pads (blue), locating pins (green), clamps (red), panel (gold).")

H1("1. Project Overview")
P("This project recreates an automotive body-shop welding fixture - the same jig & fixture work you did at "
  "Mahindra (clamping-mechanism redesign, CMM-validated to IATF tolerances). It locates a sheet-metal panel "
  "precisely with the 3-2-1 principle, then clamps it for welding. You build each component in CATIA Part "
  "Design, assemble in Assembly Design, and detail it with a GD&T datum scheme in Drafting. The provided "
  "weld_fixture.step also opens directly in CATIA for reference.")

H1("2. The 3-2-1 Locating Principle")
B(["PRIMARY (3 points): three rest pads define the part plane - removes 3 DOF (1 translation + 2 rotations).",
   "SECONDARY (2 points): a round pin in a hole - removes 2 DOF (two translations).",
   "TERTIARY (1 point): a diamond pin in a second hole - removes the last DOF (rotation); its flats avoid over-constraint from hole-spacing tolerance.",
   "All 6 DOF constrained with no redundancy = repeatable location for welding and CMM checks.",
   "Round + diamond is standard automotive practice (two round pins would over-constrain)."])

H1("3. CATIA Build - Step by Step")
H2("3.1  Base Plate (Part Design)")
NUM(["New > Part. Start a Sketch on the xy plane.",
     "Sketch a 600 x 400 mm rectangle centered on the origin; fully constrain it.",
     "Exit sketch -> Pad 25 mm. This is the fixture base."])
H2("3.2  Rest Pads - PRIMARY datum (3 off)")
NUM(["Sketch 3 circles (Dia 30) on the base top face at the support locations; Pad up 90 mm (risers).",
     "Add a Dia 24 x 5 mm contact pad on each riser top.",
     "Tip: model one, then use a User Pattern from a points sketch to place all three."])
H2("3.3  Locating Pins - SECONDARY + TERTIARY")
NUM(["Round pin: riser + a Dia 12 x 22 mm shaft (Pad a circle) - the 4-way locator.",
     "Diamond pin: same shaft, then Pocket two opposite flats (~8 mm across flats) - locates rotation only.",
     "Chamfer the pin tops as a lead-in for the panel holes."])
H2("3.4  Toggle Clamps (2 off)")
NUM(["Post (Pad 30x30 x 150 mm) + cantilever arm over the panel + a Dia 14 spindle pad.",
     "Model once, then Mirror / Pattern for the second clamp.",
     "In a production build these would be standard catalogue toggle clamps placed in the assembly."])
H2("3.5  Sheet-Metal Panel (Generative Sheetmetal Design)")
NUM(["Define a Wall (500x300, 2 mm), then a Bend + 35 mm flange.",
     "Add two Dia 12 locating holes matching the round + diamond pins.",
     "Sheetmetal workbench gives bend reliefs, K-factor, and an automatic flat pattern."])
H2("3.6  Assembly (Assembly Design)")
NUM(["New > Product; insert base, pads, pins, clamps, panel.",
     "Fix the base; Coincidence pads/pins to the base top; Coincidence panel holes to pin axes; Contact panel underside to rest pads.",
     "Run Analyze > Clash; confirm the panel is fully located (no remaining DOF)."])
H2("3.7  Drawing + GD&T (Drafting / FTA)")
NUM(["New > Drawing; generate Front/Top/Iso views.",
     "Set Datums A (rest-pad plane), B (round pin), C (diamond pin).",
     "Apply position tolerance to the pin holes relative to A|B|C - your GD&T datum scheme.",
     "Add title block, BOM/parts list, and balloon the components."])

H1("4. Starter Macro (CATScript) - base plate + a locating pin")
P("In CATIA: Tools > Macro > Macros > Create (VBScript), paste, Run. Representative code - adjust to your "
  "CATIA release; extend it for the pads, diamond pin and clamps.")
mono(CATSCRIPT)

H1("5. Interview Talking Points")
B(['"I designed a body-panel weld fixture on the 3-2-1 principle - three rest pads (primary), a round pin (secondary), and a diamond pin (tertiary) to lock rotation without over-constraint."',
   '"Round-plus-diamond is standard because two round pins would over-constrain on hole-spacing tolerance."',
   '"I model the panel in Generative Sheetmetal Design for proper bends and a flat pattern, and define an A|B|C datum scheme in the drawing so the pin holes carry position tolerance."',
   '"This is exactly my Mahindra fixture work - I redesigned a clamping mechanism and CMM-validated 50 parts to IATF tolerances, cutting positional error 1.2 mm RMS."'])

out=os.path.join(D,"CATIA_Weld_Fixture_Guide.docx"); doc.save(out); print("SAVED:",out)
