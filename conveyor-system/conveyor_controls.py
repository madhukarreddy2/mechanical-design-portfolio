# Conveyor System - Phase 4: Controls & Automation package -> Word doc.
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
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
def mono(text):
    p=doc.add_paragraph()
    r=p.add_run(text); r.font.name='Consolas'; r.font.size=Pt(8.5)
    return p
def tbl(headers,rows):
    t=doc.add_table(rows=1,cols=len(headers)); t.style='Light Grid Accent 1'
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=h
        for pp in c.paragraphs:
            for r in pp.runs: r.font.bold=True
    for row in rows:
        cs=t.add_row().cells
        for i,v in enumerate(row): cs[i].text=str(v);
        for cell in cs:
            for pp in cell.paragraphs:
                for r in pp.runs: r.font.size=Pt(9)
    doc.add_paragraph()

H0("Belt Conveyor System - Design Package","Phase 4: Controls & Automation (PLC / VFD / HMI)")

H1("1. Control Narrative (Sequence of Operations)")
num([
 "Power-up: PLC checks safety string (E-Stop, guard interlock, VFD ready). If healthy, system is IDLE and amber lamp off.",
 "Start: operator presses START on HMI or panel. A 3-second start-warning horn and amber beacon sound before any motion.",
 "Run: after the warning, the PLC issues VFD RUN; the VFD soft-starts (2 s ramp) to the HMI speed setpoint. Green lamp on.",
 "Normal run: belt runs at setpoint speed; the infeed photo-eye counts product; throughput and count update on the HMI.",
 "Accumulation: if the discharge photo-eye stays blocked > 2 s (line full downstream), the belt stops to prevent jams, and auto-resumes when clear.",
 "Stop: operator presses STOP; the VFD ramps down (2 s) and the belt stops. Green lamp off.",
 "Emergency: E-Stop or open guard drops the VFD Safe-Torque-Off (hardwired) for an immediate stop; red lamp on; RESET required.",
 "Fault: a VFD fault stops the belt, latches a fault, sounds the alarm, and requires RESET after the cause is cleared.",
])

H1("2. I/O List")
P("Digital Inputs")
tbl(["Tag","Address","Type","Description"],[
 ["E_STOP","I0.0","NC","Emergency stop healthy"],
 ["START","I0.1","NO","Start pushbutton"],
 ["STOP","I0.2","NC","Stop pushbutton"],
 ["GUARD","I0.3","NC","Guard-door interlock closed"],
 ["PE_INFEED","I0.4","NO","Infeed photo-eye (product present / count)"],
 ["PE_FULL","I0.5","NO","Discharge photo-eye (line full)"],
 ["VFD_READY","I0.6","NO","VFD ready / healthy"],
 ["VFD_FAULT","I0.7","NO","VFD fault active"],
 ["RESET","I1.0","NO","Fault reset pushbutton"],
])
P("Digital Outputs")
tbl(["Tag","Address","Description"],[
 ["VFD_RUN","Q0.0","Run command to VFD"],
 ["LAMP_GREEN","Q0.1","Running indicator"],
 ["LAMP_RED","Q0.2","Fault / stopped indicator"],
 ["LAMP_AMBER","Q0.3","Starting / caution beacon"],
 ["HORN","Q0.4","Start-warning horn"],
])
P("Analog / Comms")
tbl(["Tag","Address","Description"],[
 ["VFD_SPEED_REF","AQ0 / EtherNet-IP","Speed reference to VFD (from HMI setpoint)"],
 ["VFD_SPEED_FB","AI0 / EtherNet-IP","Actual speed feedback (optional)"],
])

H1("3. PLC Ladder Logic")
P("Representative ladder (Allen-Bradley / IEC style). Safety string is also hardwired through a "
  "safety relay to the VFD STO - the PLC monitors but does not solely enforce safety.")
mono(
"Rung 1  - SAFETY STRING (all healthy -> SAFE_OK)\n"
"   E_STOP    GUARD     VFD_READY   VFD_FAULT             SAFE_OK\n"
"  --] [-------] [--------] [---------]/[-----------------( )----\n"
"\n"
"Rung 2  - RUN LATCH (start / stop seal-in)\n"
"   START    STOP   SAFE_OK   ACCUM_STOP              RUN\n"
"  --] [--+---]/[----] [--------]/[------------------( )----\n"
"   RUN    |\n"
"  --] [---+\n"
"\n"
"Rung 3  - START-WARNING TIMER (3 s before motion)\n"
"   RUN                                  TON  T_WARN, 3000 ms\n"
"  --] [--------------------------------[ TON ]----------------\n"
"\n"
"Rung 4  - START-WARNING HORN + AMBER (during delay)\n"
"   RUN     T_WARN.DN                      HORN / LAMP_AMBER\n"
"  --] [------]/[---------------------------( )---------------\n"
"\n"
"Rung 5  - VFD RUN COMMAND (after warning done)\n"
"   RUN     T_WARN.DN                      VFD_RUN\n"
"  --] [------] [----------------------------( )--------------\n"
"\n"
"Rung 6  - ACCUMULATION STOP (discharge full > 2 s)\n"
"   PE_FULL                               TON  T_ACC, 2000 ms\n"
"  --] [--------------------------------[ TON ]----------------\n"
"   T_ACC.DN                              ACCUM_STOP\n"
"  --] [-----------------------------------( )---------------\n"
"\n"
"Rung 7  - INDICATORS\n"
"   VFD_RUN                                LAMP_GREEN\n"
"  --] [-----------------------------------( )---------------\n"
"   SAFE_OK                                LAMP_RED\n"
"  --]/[-----------------------------------( )---------------\n"
"\n"
"Rung 8  - FAULT LATCH / RESET\n"
"   VFD_FAULT                              FAULT\n"
"  --] [--+--------------------------------( )---------------\n"
"   FAULT  |   RESET\n"
"  --] [---+---]/[\n"
)

H1("4. Structured Text (core logic equivalent)")
mono(
"SAFE_OK   := E_STOP AND GUARD AND VFD_READY AND NOT VFD_FAULT;\n"
"RUN       := (START OR RUN) AND NOT STOP AND SAFE_OK AND NOT ACCUM_STOP;\n"
"T_WARN(IN := RUN, PT := T#3s);\n"
"HORN      := RUN AND NOT T_WARN.Q;\n"
"LAMP_AMBER:= RUN AND NOT T_WARN.Q;\n"
"VFD_RUN   := RUN AND T_WARN.Q;\n"
"T_ACC(IN := PE_FULL, PT := T#2s);\n"
"ACCUM_STOP:= T_ACC.Q;\n"
"LAMP_GREEN:= VFD_RUN;\n"
"LAMP_RED  := NOT SAFE_OK;\n"
"VFD_SPEED_REF := HMI_SPEED_SETPOINT;   // scaled 0..max\n"
)

H1("5. HMI - Operator Main Screen")
img=r"C:\Users\madhu\Documents\conveyor_HMI.png"
if os.path.exists(img):
    doc.add_picture(img, width=Inches(6.0)); doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
P("Operator functions: Start / Stop, belt-speed setpoint (with +/- ), live throughput / actual speed / "
  "total count, and a status banner (alarms, E-stop, guards, VFD). Maintenance and alarm-history screens "
  "would be added behind a password.")

H1("6. Safety Circuit")
bull([
 "E-Stop and guard interlock wired through a dual-channel safety relay (Cat 3 / PLd) to the VFD Safe-Torque-Off (STO) - hardware-enforced stop, independent of the PLC.",
 "PLC monitors safety status for indication and reset logic only.",
 "Reset is a deliberate, separate action after the hazard is cleared (no auto-restart on E-stop release).",
 "Start-warning horn + beacon give personnel notice before motion.",
 "Guards cover pinch points at both pulleys; belt scraper keeps the drive pulley clean.",
])

H1("7. VFD Configuration")
tbl(["Parameter","Setting"],[
 ["Motor power","0.25 kW"],
 ["Accel ramp","2.0 s"],
 ["Decel ramp","2.0 s"],
 ["Speed reference","HMI setpoint via EtherNet/IP (or 0-10 V)"],
 ["Min / Max speed","0.10 / 0.40 m/s belt"],
 ["Control mode","V/Hz (constant-torque conveyor)"],
 ["Stop mode","Ramp to stop; STO on E-stop"],
])

out=r"C:\Users\madhu\Documents\Conveyor_Phase4_Controls.docx"; doc.save(out)
print("SAVED:",out)
