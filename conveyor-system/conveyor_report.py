# Conveyor System - Phase 6: master design report (single PDF, all phases).
import os
from fpdf import FPDF
D=r"C:\Users\madhu\Documents"
RENDER=os.path.join(D,"conveyor_iso.png"); HMI=os.path.join(D,"conveyor_HMI.png")

class PDF(FPDF):
    def footer(self):
        self.set_y(-12); self.set_font("Helvetica","I",7); self.set_text_color(150,150,150)
        self.cell(0,8,"Belt Conveyor System - Master Design Report   |   Page %d"%self.page_no(),align="C")
pdf=PDF(); pdf.set_auto_page_break(True,18); pdf.add_page()
def _x(): pdf.set_x(pdf.l_margin)
def H1(t): pdf.ln(2); _x(); pdf.set_font("Helvetica","B",15); pdf.set_text_color(20,40,90); pdf.multi_cell(0,8,t); pdf.set_text_color(0,0,0); pdf.ln(1)
def H2(t): _x(); pdf.set_font("Helvetica","B",12); pdf.set_text_color(40,40,40); pdf.multi_cell(0,7,t); pdf.set_text_color(0,0,0)
def P(t): _x(); pdf.set_font("Helvetica","",10.5); pdf.multi_cell(0,5.4,t); pdf.ln(1)
def B(items):
    pdf.set_font("Helvetica","",10.5)
    for it in items: _x(); pdf.multi_cell(0,5.4,"  -  "+it)
    pdf.ln(1)
def fig(path,cap,w=150):
    if os.path.exists(path):
        try: pdf.image(path,w=w,x=(210-w)/2)
        except Exception: return
        pdf.ln(1); _x(); pdf.set_font("Helvetica","I",8); pdf.set_text_color(110,110,110); pdf.multi_cell(0,4.5,cap,align="C"); pdf.set_text_color(0,0,0); pdf.ln(2)
def table(headers,rows):
    n=len(headers); w=[180.0/n]*n; pdf.set_font("Helvetica","B",10); pdf.set_fill_color(225,230,240); _x()
    for i,h in enumerate(headers): pdf.cell(w[i],7,h,border=1,fill=True)
    pdf.ln(); pdf.set_font("Helvetica","",9)
    for row in rows:
        _x()
        for i,v in enumerate(row): pdf.cell(w[i],6.4,str(v),border=1)
        pdf.ln()
    pdf.ln(2)

# ---- Title ----
_x(); pdf.set_font("Helvetica","B",22); pdf.set_text_color(20,40,90)
pdf.multi_cell(0,11,"Belt Conveyor System",align="C",new_x="LMARGIN",new_y="NEXT")
_x(); pdf.set_font("Helvetica","",13); pdf.set_text_color(90,90,90)
pdf.multi_cell(0,7,"Complete Design Package - Concept to Production",align="C",new_x="LMARGIN",new_y="NEXT")
_x(); pdf.multi_cell(0,6,"3 m x 500 mm horizontal belt conveyor  |  packaging line",align="C",new_x="LMARGIN",new_y="NEXT")
pdf.set_text_color(0,0,0); pdf.ln(3)
fig(RENDER,"Conveyor general assembly (frame, belt, drive & tail pulleys, gearmotor, guide rails, legs).",165)

# ---- Exec summary ----
H1("Executive Summary")
P("This report documents the full design of a horizontal belt conveyor for a packaging line, taken from "
  "design basis through mechanical design, component selection, controls, and safety/commissioning to a "
  "production-running state. The conveyor moves cartons up to 15 kg at 0.30 m/s, with a capacity of about "
  "36 cartons/min, driven by a 0.25 kW gearmotor through a VFD, and controlled by a PLC with an operator HMI "
  "and a Cat 3 / PLd safety system.")

# ---- Phase 1 ----
H1("1. Design Basis & Engineering Calculations")
table(["Quantity","Value"],[
 ["Conveyor / belt","3.0 m long x 500 mm wide, slider bed"],
 ["Product","cartons up to 15 kg, ~300 mm pitch"],
 ["Belt speed","0.30 m/s"],
 ["Capacity","~36 cartons/min (target 30)"],
 ["Max belt load","6 cartons = 90 kg (+belt)"],
 ["Design drive force","474 N"],
 ["Motor power","0.25 kW (0.18 kW calc + starting margin)"],
 ["Pulley speed / gear ratio","57.3 rpm / 25:1"],
 ["Pulley torque","23.7 N*m"],
])

# ---- Phase 2 ----
H1("2. Mechanical Design")
B(["Aluminium-extrusion side frames on adjustable-foot legs (~854 mm belt-top height).",
   "Dia 100 mm rubber-lagged drive pulley + Dia 100 mm tail pulley with screw take-up.",
   "PVC 2-ply 500 mm belt on a steel slider bed; UHMW guide rails for product containment.",
   "Foot-mounted gearmotor at the drive end; pillow-block bearings (UCP205) on both shafts.",
   "All six modeled solids verified valid in CAD; exported STEP for downstream use."])

# ---- Phase 3 ----
H1("3. Bill of Materials (budgetary)")
table(["Category","Subtotal (USD)"],[
 ["Mechanical / structural","1,539"],
 ["Drive, controls & electrical","1,924"],
 ["Contingency (10%)","381"],
 ["Estimated total (1 unit)","3,809"],
])
P("26 line items with specifications; finalize against vendor quotes. Key choices: 0.25 kW gearmotor for "
  "starting margin, VFD for soft-start and variable speed, PVC belt for dry packaged goods.")

# ---- Phase 4 ----
pdf.add_page()
H1("4. Controls & Automation")
P("Sequence of operations: safety check -> START -> 3 s warning horn/beacon -> VFD soft-start to setpoint "
  "-> run with photo-eye product counting -> accumulation stop if downstream full -> ramp-stop on STOP -> "
  "immediate STO on E-stop/guard, RESET required.")
H2("I/O summary")
table(["Type","Count","Examples"],[
 ["Digital inputs","9","E-stop, start/stop, guard, photo-eyes, VFD status, reset"],
 ["Digital outputs","5","VFD run, green/red/amber lamps, horn"],
 ["Analog / comms","2","VFD speed reference & feedback (EtherNet/IP)"],
])
P("Implemented as PLC ladder logic (8 rungs) with a Structured-Text equivalent: safety string, start/stop "
  "seal-in, start-warning timer, VFD run, accumulation timer, indicators, and fault latch/reset.")
fig(HMI,"HMI operator main screen: start/stop, belt-speed setpoint, live throughput/count, status banner.",160)

# ---- Phase 5 ----
H1("5. Safety & Commissioning")
B(["Risk assessment (ISO 12100): 8 hazards identified - nip points, entanglement, unexpected start, "
   "electrical, stored energy - all reduced to low residual risk.",
   "Safety: dual-channel E-stop + guard interlock via safety relay to VFD Safe-Torque-Off (Cat 3 / PLd); "
   "fixed pulley guards; start warning; no auto-restart; LOTO points.",
   "Commissioning: no-load stage (direction, tracking, E-stop/guard/photo-eye tests, speed) then loaded "
   "stage (throughput, slip, accumulation, sustained trial).",
   "Formal FAT/SAT sign-off sheet ends with 'released to production'.",
   "Maintenance schedule: daily / weekly / monthly / 6-monthly tasks."])

# ---- Status ----
H1("Project Status & Conclusion")
P("All six phases are complete. The conveyor is fully designed, modeled, costed, controlled, and has a "
  "documented safety and commissioning path to a production-running state. The package demonstrates an "
  "end-to-end engineering workflow: requirements and calculations, mechanical CAD, component selection and "
  "cost, PLC/VFD/HMI controls, and machinery-safety compliance.")
H2("Deliverables")
B(["Phase 1 - Design basis & calculations (Word)",
   "Phase 2 - CAD model: conveyor.FCStd / .step + renders",
   "Phase 3 - Bill of materials (Word)",
   "Phase 4 - Controls package + HMI mockup (Word + PNG)",
   "Phase 5 - Safety & commissioning (Word)",
   "Phase 6 - This master report (PDF)"])

out=os.path.join(D,"Conveyor_Master_Report.pdf"); pdf.output(out); print("PDF SAVED:",out)
