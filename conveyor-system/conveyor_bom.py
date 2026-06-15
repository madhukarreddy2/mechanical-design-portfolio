# Conveyor System - Phase 3: Bill of Materials + component selection -> Word doc.
import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

MECH = [
 ("Side frame profile","Aluminium extrusion 40x120, 3 m length",2,110),
 ("Cross members","40x40 steel tube, 600 mm",4,12),
 ("Support legs","Steel post 60x60 + hardware",4,38),
 ("Leveling feet","M16 adjustable feet",4,11),
 ("Slider bed","Steel sheet 6 mm, 2640 x 510 mm",1,95),
 ("Drive (head) pulley","Dia 100 mm rubber-lagged, 500 face, keyed shaft",1,185),
 ("Tail pulley","Dia 100 mm, 500 face, keyed shaft",1,120),
 ("Screw take-up units","Tail-end belt tensioners",2,42),
 ("Pillow-block bearings","UCP205, 25 mm bore",4,24),
 ("Conveyor belt","PVC 2-ply, 500 mm wide, endless ~6.5 m",1,160),
 ("Guide rails","UHMW guide rail, 2.6 m",2,40),
 ("Belt scraper","Drive-pulley cleaner blade",1,35),
 ("Guards / covers","Pinch-point + pulley guards",1,130),
 ("Fasteners / misc","Bolts, T-nuts, brackets",1,90),
]
CTRL = [
 ("Gearmotor","0.25 kW helical, 25:1, ~57 rpm, foot-mount",1,360),
 ("VFD (drive)","0.37 kW, 240 V, IP20",1,175),
 ("Motor coupling / mount","Shaft-mount adapter + torque arm",1,55),
 ("PLC","Allen-Bradley Micro820 (or equivalent)",1,290),
 ("HMI","4-7 in color touchscreen",1,340),
 ("Control enclosure","IP54 steel, 400x300x200 mm",1,95),
 ("Photo-eye sensors","Diffuse, M18, PNP (product detect)",2,75),
 ("E-stop stations","Red mushroom, NC, IP65",2,32),
 ("24 VDC power supply","DIN-rail, 60 W",1,45),
 ("Contactors / relays / MCB","Motor protection + control relays",1,130),
 ("Pushbuttons / pilot lights","Start / stop + status indicators",1,60),
 ("Wiring / cable / glands","Panel + field wiring",1,160),
]

doc=Document(); doc.styles['Normal'].font.name='Calibri'; doc.styles['Normal'].font.size=Pt(11)
def H0(t,s):
    doc.add_heading(t,0); p=doc.add_paragraph(s); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.font.color.rgb=RGBColor(0x55,0x55,0x55); r.font.size=Pt(12)
def H1(t): doc.add_heading(t,1)

def bom_table(rows):
    t=doc.add_table(rows=1,cols=5); t.style='Light Grid Accent 1'
    hdr=["Item","Specification","Qty","Unit $","Line $"]
    for i,h in enumerate(hdr):
        c=t.rows[0].cells[i]; c.text=h
        for p in c.paragraphs:
            for r in p.runs: r.font.bold=True
    sub=0
    for (item,spec,qty,uc) in rows:
        line=qty*uc; sub+=line
        cs=t.add_row().cells
        cs[0].text=item; cs[1].text=spec; cs[2].text=str(qty); cs[3].text="%d"%uc; cs[4].text="%d"%line
    doc.add_paragraph()
    return sub

H0("Belt Conveyor System - Design Package","Phase 3: Bill of Materials & Component Selection")
doc.add_paragraph("Budgetary BOM for one (1) conveyor unit (3 m x 500 mm, ~0.25 kW drive). "
                  "Costs are order-of-magnitude estimates in USD for planning; finalize with vendor quotes.")

H1("A. Mechanical / Structural")
mech_sub=bom_table(MECH)
H1("B. Drive, Controls & Electrical")
ctrl_sub=bom_table(CTRL)

H1("C. Cost Summary")
t=doc.add_table(rows=1,cols=2); t.style='Light Grid Accent 1'
t.rows[0].cells[0].text="Category"; t.rows[0].cells[1].text="Subtotal (USD)"
for c in t.rows[0].cells:
    for p in c.paragraphs:
        for r in p.runs: r.font.bold=True
contingency=int(0.10*(mech_sub+ctrl_sub))
total=mech_sub+ctrl_sub+contingency
for name,val in [("A. Mechanical / Structural","%d"%mech_sub),
                 ("B. Drive, Controls & Electrical","%d"%ctrl_sub),
                 ("Contingency (10%)","%d"%contingency),
                 ("ESTIMATED TOTAL (1 unit)","%d"%total)]:
    cs=t.add_row().cells; cs[0].text=name; cs[1].text=val
doc.add_paragraph()

H1("D. Key Selection Notes")
for s in ["Gearmotor 0.25 kW chosen over the 0.18 kW steady-state calc for starting/jam-torque margin.",
          "VFD allows variable belt speed and soft start/stop - reduces product tipping and mechanical shock.",
          "PVC 2-ply belt suits dry packaged goods; FDA-grade belt if food-contact is required.",
          "UCP205 bearings match the 25 mm pulley shafts; screw take-up sets belt tension.",
          "Photo-eyes enable product tracking / accumulation logic (built in Phase 4 controls).",
          "Add stainless / washdown spec if the environment is wet or food-grade."]:
    doc.add_paragraph(s, style='List Bullet')

out=r"C:\Users\madhu\Documents\Conveyor_Phase3_BOM.docx"; doc.save(out)
print("SAVED:",out)
print("MECH=%d CTRL=%d TOTAL=%d"%(mech_sub,ctrl_sub,total))
