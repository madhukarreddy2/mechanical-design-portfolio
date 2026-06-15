# Conveyor System - Phase 5: Safety & Commissioning -> Word doc.
import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc=Document(); doc.styles['Normal'].font.name='Calibri'; doc.styles['Normal'].font.size=Pt(11)
def H0(t,s):
    doc.add_heading(t,0); p=doc.add_paragraph(s); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.font.color.rgb=RGBColor(0x55,0x55,0x55); r.font.size=Pt(12)
def H1(t): doc.add_heading(t,1)
def P(t): doc.add_paragraph(t)
def num(items):
    for it in items: doc.add_paragraph(it, style='List Number')
def bull(items):
    for it in items: doc.add_paragraph(it, style='List Bullet')
def tbl(headers,rows,sizes=None):
    t=doc.add_table(rows=1,cols=len(headers)); t.style='Light Grid Accent 1'
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=h
        for pp in c.paragraphs:
            for r in pp.runs: r.font.bold=True; r.font.size=Pt(9)
    for row in rows:
        cs=t.add_row().cells
        for i,v in enumerate(row):
            cs[i].text=str(v)
            for pp in cs[i].paragraphs:
                for r in pp.runs: r.font.size=Pt(9)
    doc.add_paragraph()

H0("Belt Conveyor System - Design Package","Phase 5: Safety & Commissioning")
P("This phase verifies the conveyor is safe and ready, then takes it through commissioning to a "
  "production-running state. Reference standards: machinery safety (ISO 12100 risk assessment), "
  "guarding (ISO 13857 / 14120), control-system safety (ISO 13849, PLd / Cat 3).")

H1("1. Risk Assessment (ISO 12100)")
tbl(["Hazard","Risk","Mitigation","Residual"],[
 ["Nip / pinch point at pulleys","Entanglement, crush of fingers/hand","Fixed guards at both pulleys; E-stop both ends; warning labels","Low"],
 ["Moving belt / clothing draw-in","Entanglement","Guards, guide rails, no loose clothing policy, signage","Low"],
 ["Unexpected start-up","Struck / caught during maintenance","Lockout-Tagout (LOTO); guard interlock; start-warning horn+beacon","Low"],
 ["Electrical shock","Injury / fatality","IP54 enclosure, earth-bonding, RCD/MCB, LOTO on supply","Low"],
 ["Stored energy (belt tension)","Release injury during service","Documented tension-release procedure before belt work","Low"],
 ["Falling / ejected product","Struck by, slip/trip","Guide rails, end stop, housekeeping","Low"],
 ["Noise","Hearing exposure","Within limits at design speed; monitor","Low"],
 ["Manual handling at maintenance","Strain","Procedures, lifting aids for pulley/belt changes","Low"],
])

H1("2. Safety Features Summary")
bull([
 "Dual-channel E-stop + guard interlock via safety relay (Cat 3 / PLd) to VFD Safe-Torque-Off.",
 "Fixed guards over both pulley nip points; belt scraper on drive pulley.",
 "Start-warning horn and amber beacon (3 s) before any motion.",
 "No auto-restart - deliberate RESET required after E-stop / fault.",
 "Lockout-Tagout points identified on the supply isolator and VFD.",
 "Emergency stops accessible at both the infeed and discharge ends.",
])

H1("3. Pre-Start / Installation Checklist")
tbl(["#","Mechanical check","OK"],[
 ["1","Frame level and feet anchored / adjusted",""],
 ["2","Pulleys aligned, square to frame",""],
 ["3","Belt tracked centrally; tension set via take-up",""],
 ["4","Bearings secure and lubricated",""],
 ["5","All fasteners torqued to spec",""],
 ["6","Guards and belt scraper fitted",""],
 ["7","No rubbing / interference along full travel",""],
])
tbl(["#","Electrical / controls check","OK"],[
 ["8","Wiring per schematic; terminations tight",""],
 ["9","Earth / ground continuity verified",""],
 ["10","Supply voltage correct; phase rotation (if 3ph)",""],
 ["11","VFD parameters loaded (ramps, min/max, motor data)",""],
 ["12","E-stop and guard interlock drop the drive (STO)",""],
 ["13","Photo-eyes aligned and sensing",""],
 ["14","HMI communicates; tags mapped",""],
])

H1("4. Commissioning Procedure")
P("Stage A - No-load (empty belt)")
num([
 "Verify LOTO removed and area clear; sound start warning; press START.",
 "Confirm belt direction is correct (toward discharge). If reversed, swap VFD direction / motor leads.",
 "Run 5-10 min; check belt tracking, adjust take-up so the belt stays centered.",
 "Test each E-stop and the guard interlock - belt must stop immediately and require RESET.",
 "Test photo-eyes: block infeed (count increments); block discharge > 2 s (belt accumulates / stops).",
 "Verify speed setpoint from HMI changes belt speed; check min and max limits.",
])
P("Stage B - Loaded (with product)")
num([
 "Place representative cartons; run at setpoint speed.",
 "Verify throughput meets target (>= 30 cartons/min) and no belt slip at the drive pulley.",
 "Confirm accumulation logic stops/resumes correctly when downstream is full.",
 "Check product stays within guide rails; no tipping at start/stop ramps.",
 "Run a sustained production trial; record any faults and resolve.",
])

H1("5. Test & Run Sign-Off (FAT / SAT)")
tbl(["Test","Result (Pass/Fail)","Initials","Date"],[
 ["Belt direction & tracking","","",""],
 ["All E-stops function (STO)","","",""],
 ["Guard interlock function","","",""],
 ["Photo-eye count & accumulation","","",""],
 ["Speed control (min/max)","","",""],
 ["Throughput >= target","","",""],
 ["Sustained production trial","","",""],
 ["Final acceptance - released to production","","",""],
])

H1("6. Maintenance Schedule")
tbl(["Interval","Task"],[
 ["Daily","Visual check belt tracking, clean debris, confirm E-stops/guards in place"],
 ["Weekly","Check belt tension, listen for bearing noise, inspect scraper"],
 ["Monthly","Lubricate bearings, re-torque key fasteners, inspect belt for wear/splice"],
 ["6-monthly","Inspect pulleys/lagging, VFD cooling/cleanliness, verify safety functions"],
])

out=r"C:\Users\madhu\Documents\Conveyor_Phase5_Commissioning.docx"; doc.save(out)
print("SAVED:",out)
