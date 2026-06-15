# Conveyor System - Phase 1: Design basis + engineering calculations -> Word doc.
import math, os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

# ---------------- DESIGN INPUTS ----------------
L          = 3.0      # conveyor length (m)
WIDTH      = 0.5      # belt width (m)
BOX_MASS   = 15.0     # max carton mass (kg)
BOX_PITCH  = 0.5      # spacing carton-to-carton along belt (m)
THROUGHPUT = 30.0     # target cartons per minute
MU         = 0.35     # slider-bed friction coefficient
BELT_KGM2  = 2.0      # belt mass per area (kg/m^2)
PULLEY_D   = 0.10     # drive pulley diameter (m)
MOTOR_RPM  = 1450.0   # 4-pole motor base speed (rpm)
ETA        = 0.85     # drive-train efficiency
SF         = 1.25     # design safety factor
ACCESSORY  = 0.15     # idler/accessory friction allowance
g          = 9.81

# ---------------- CALCULATIONS ----------------
v_req   = THROUGHPUT * BOX_PITCH / 60.0          # belt speed to meet throughput (m/s)
v       = 0.30                                    # selected design speed (margin)
cap     = v * 60.0 / BOX_PITCH                     # actual capacity at design speed (boxes/min)
n_boxes = math.floor(L / BOX_PITCH)                # max boxes on belt at once
W_prod  = n_boxes * BOX_MASS                        # product load (kg)
belt_m  = 2 * L * WIDTH * BELT_KGM2                 # belt mass (carry+return) (kg)
m_tot   = W_prod + belt_m
Fe      = MU * m_tot * g                            # effective belt pull (N)
Fe_d    = Fe * (1 + ACCESSORY) * SF                 # design drive force (N)
P_belt  = Fe_d * v                                  # power at belt (W)
P_motor = P_belt / ETA                              # required motor power (W)
n_pulley= v / (math.pi * PULLEY_D) * 60.0           # pulley speed (rpm)
ratio   = MOTOR_RPM / n_pulley                       # gearbox ratio
T_out   = Fe_d * PULLEY_D / 2.0                      # pulley output torque (N*m)
T1      = Fe_d * 1.8                                  # tight-side tension (approx)
T2      = Fe_d * 0.8                                  # slack-side tension (approx)
# select standard motor size
for s in [0.18, 0.25, 0.37, 0.55, 0.75]:
    if s*1000 >= P_motor: MOTOR_KW = s; break

# ---------------- DOCUMENT ----------------
doc = Document(); doc.styles['Normal'].font.name='Calibri'; doc.styles['Normal'].font.size=Pt(11)
def H0(t,s):
    doc.add_heading(t,0); p=doc.add_paragraph(s); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.font.color.rgb=RGBColor(0x55,0x55,0x55); r.font.size=Pt(12)
def H1(t): doc.add_heading(t,1)
def P(t): doc.add_paragraph(t)
def tbl(headers,rows):
    t=doc.add_table(rows=1,cols=len(headers)); t.style='Light Grid Accent 1'
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=h
        for p in c.paragraphs:
            for r in p.runs: r.font.bold=True
    for row in rows:
        cs=t.add_row().cells
        for i,v_ in enumerate(row): cs[i].text=str(v_)
    doc.add_paragraph()

H0("Belt Conveyor System - Design Package","Phase 1: Design Basis & Engineering Calculations")
H1("1. Project Overview & Scope")
P("Design, build and commission a horizontal flat-belt conveyor for a packaging line that transports "
  "cartons between process stations. The project runs from design basis through mechanical design, "
  "drive and component selection, PLC/VFD controls, safety, and commissioning to a production-running "
  "system. This document is Phase 1 - the design basis and engineering calculations that size every "
  "downstream component.")

H1("2. Design Basis (Inputs)")
tbl(["Parameter","Value"],[
 ["Conveyor type","Horizontal flat belt, slider bed"],
 ["Application","Packaged cartons, packaging line"],
 ["Conveyor length","%.1f m"%L],
 ["Belt width","%.0f mm"%(WIDTH*1000)],
 ["Max carton mass","%.0f kg"%BOX_MASS],
 ["Carton pitch","%.0f mm"%(BOX_PITCH*1000)],
 ["Target throughput","%.0f cartons/min"%THROUGHPUT],
 ["Slider-bed friction (mu)","%.2f"%MU],
 ["Drive-train efficiency","%.0f%%"%(ETA*100)],
 ["Design safety factor","%.2f"%SF],
])

H1("3. Engineering Calculations")
P("3.1  Belt speed")
P("   Required speed = throughput x pitch / 60 = %.0f x %.2f / 60 = %.2f m/s." % (THROUGHPUT,BOX_PITCH,v_req))
P("   Selected design speed v = %.2f m/s (gives capacity = %.0f cartons/min - margin over target)." % (v,cap))
P("3.2  Belt loading")
P("   Max cartons on belt = length / pitch = %.1f / %.1f = %d cartons." % (L,BOX_PITCH,n_boxes))
P("   Product load = %d x %.0f = %.0f kg.  Belt mass = 2 x %.1f x %.1f x %.1f = %.1f kg." % (n_boxes,BOX_MASS,W_prod,L,WIDTH,BELT_KGM2,belt_m))
P("   Total moving mass = %.1f kg." % m_tot)
P("3.3  Drive force (effective belt pull)")
P("   Fe = mu x m x g = %.2f x %.1f x %.2f = %.0f N." % (MU,m_tot,g,Fe))
P("   Design force (with %.0f%% accessory allowance x SF %.2f) = %.0f N." % (ACCESSORY*100,SF,Fe_d))
P("3.4  Power")
P("   Power at belt = Fe_design x v = %.0f x %.2f = %.0f W." % (Fe_d,v,P_belt))
P("   Required motor power = %.0f / %.2f = %.0f W  ->  select %.2f kW (%.2f HP) gearmotor." % (P_belt,ETA,P_motor,MOTOR_KW,MOTOR_KW/0.746))
P("3.5  Pulley speed & gear ratio")
P("   Pulley speed n = v / (pi x D) x 60 = %.2f / (pi x %.2f) x 60 = %.1f rpm." % (v,PULLEY_D,n_pulley))
P("   Gear ratio = motor rpm / pulley rpm = %.0f / %.1f = %.1f  ->  standard 25:1." % (MOTOR_RPM,n_pulley,ratio))
P("3.6  Torque & belt tensions")
P("   Pulley output torque = Fe_design x D/2 = %.0f x %.3f = %.1f N*m." % (Fe_d,PULLEY_D/2,T_out))
P("   Tight-side tension T1 ~ %.0f N,  slack-side T2 ~ %.0f N (180-deg lagged drive pulley)." % (T1,T2))

H1("4. Component Selection Summary")
tbl(["Item","Selection / Size"],[
 ["Belt","PVC 2-ply, 500 mm wide, slider-bed"],
 ["Drive (head) pulley","Dia 100 mm, rubber-lagged, 180-deg wrap"],
 ["Tail pulley + take-up","Dia 100 mm, screw take-up for belt tension"],
 ["Gearmotor","%.2f kW, ratio ~25:1, output ~%.0f rpm, ~%.0f N*m" % (MOTOR_KW,n_pulley,T_out)],
 ["Bearings","Pillow-block, both pulley shafts"],
 ["Frame","Aluminium extrusion or formed steel, slider bed top"],
 ["Supports","Adjustable-foot legs, ~%.0f mm working height" % 850],
 ["Controls","PLC + VFD, photo-eyes, E-stop, HMI (Phase 4)"],
])

H1("5. Project Roadmap (next phases)")
for s in ["Phase 2 - Mechanical CAD model (FreeCAD): frame, pulleys, belt, drive, legs, guards + renders",
          "Phase 3 - Drive & component selection, full Bill of Materials",
          "Phase 4 - Controls: PLC ladder logic, sensors, VFD, E-stop, HMI, I/O list",
          "Phase 5 - Safety risk assessment + commissioning / start-up checklist",
          "Phase 6 - Final documentation package (drawings + report)"]:
    doc.add_paragraph(s, style='List Bullet')

out=r"C:\Users\madhu\Documents\Conveyor_Phase1_Design.docx"; doc.save(out)
print("SAVED:",out)
print("KEY: v=%.2f m/s | cap=%.0f/min | Fe_d=%.0f N | motor=%.2f kW | pulley=%.1f rpm | ratio=%.1f | T=%.1f Nm"
      % (v,cap,Fe_d,MOTOR_KW,n_pulley,ratio,T_out))
