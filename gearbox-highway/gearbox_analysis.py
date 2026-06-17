# ============================================================================
#  Highway-machinery gearbox - engineering analysis
#  AGMA gear-tooth bending & contact stress + rolling-bearing L10 life.
#  Pure-python (no CAD) - prints a Markdown report.
# ============================================================================
import math

# ---- design point --------------------------------------------------------
P   = 37.0e3        # rated input power [W]  (~50 hp travel drive)
n1  = 1500.0        # input speed [rpm]
PA  = math.radians(20.0)

# ---- stage / gear geometry ----------------------------------------------
stages = [
    # name, module[m], z_pinion, z_gear, face b[m], n_in[rpm]
    ("Stage 1", 0.004, 17, 53, 0.040, n1),
    ("Stage 2", 0.005, 19, 61, 0.050, n1 * 17 / 53.0),
]

# ---- AGMA factors (justified below) -------------------------------------
Ko = 1.50     # overload  - moderate shock (road machinery)
Ks = 1.00     # size
Km = 1.30     # load distribution
KB = 1.00     # rim thickness (solid/ webbed)
J  = 0.34     # bending geometry factor (20 deg, ~17-19 tooth pinion)
I  = 0.10     # pitting geometry factor (external, ratio ~3)
Cp = 191.0    # elastic coefficient steel-steel [sqrt(MPa)]
# carburized & ground, AGMA grade 2 allowables [MPa]
SAT = 450.0   # allowable bending
SAC = 1550.0  # allowable contact

def Kv(V, Qv=7):                       # AGMA dynamic factor
    B = 0.25 * (12 - Qv) ** (2.0 / 3.0)
    A = 50 + 56 * (1 - B)
    return ((A + math.sqrt(200 * V)) / A) ** B

print("# Engineering Analysis — Highway-Machinery Gearbox\n")
print(f"**Design point:** {P/1000:.0f} kW input @ {n1:.0f} rpm, ~10:1 reduction, "
      f"carburized & ground AGMA grade-2 alloy steel.\n")
print("## Gear-tooth stress (AGMA 2001)\n")
print("| Stage | Wt [kN] | V [m/s] | Kv | σ_bend [MPa] | SF_bend | σ_contact [MPa] | SF_contact |")
print("|---|---|---|---|---|---|---|---|")

results = []
for name, m, zp, zg, b, nin in stages:
    dp = m * zp                         # pinion pitch dia [m]
    T  = P / (2 * math.pi * nin / 60.0) # torque at this pinion [N·m]
    Wt = T / (dp / 2.0)                 # tangential load [N]
    V  = math.pi * dp * nin / 60.0      # pitch-line velocity [m/s]
    kv = Kv(V)
    # bending (metric AGMA), stress in Pa -> MPa
    sb = (Wt * Ko * kv * Ks / (b * m) * (Km * KB / J)) / 1e6
    # contact, mm/N convention -> MPa
    dp_mm, b_mm = dp * 1000, b * 1000
    term = Wt * Ko * kv * Ks * Km / (dp_mm * b_mm * I)
    sc = Cp * math.sqrt(term)
    SFb = SAT / sb
    SFc = (SAC / sc) ** 2               # contact SF on load basis
    results.append((name, Wt, V, kv, sb, SFb, sc, SFc, dp, Wt))
    print(f"| {name} | {Wt/1000:.1f} | {V:.2f} | {kv:.2f} | {sb:.0f} | "
          f"{SFb:.2f} | {sc:.0f} | {SFc:.2f} |")

print("\n*SF_bend on stress, SF_contact on load (stress² basis). "
      "Contact is the limiting mode — hence carburized & ground teeth.*\n")

# ---- bearing L10 life ----------------------------------------------------
print("## Rolling-bearing life (ISO 281, L10)\n")
print("| Location | Brg | C [kN] | P_eq [kN] | speed [rpm] | L10 [×10⁶ rev] | L10h [h] |")
print("|---|---|---|---|---|---|---|")
bearings = [
    # loc, designation, C[N], radial share factor, stage index, speed
    ("Input shaft",        "6208", 29000, 0, 0, n1),
    ("Intermediate shaft", "6211", 43000, 0, 0, n1 * 17 / 53.0),
    ("Output shaft",       "6213", 55300, 1, 1, n1 * 17 / 53.0 * 19 / 61.0),
]
for loc, des, C, _, si, spd in bearings:
    Wt = results[si][9]
    Wres = Wt / math.cos(PA)            # gear resultant
    Peq = (Wres / 2.0)                  # shared by 2 bearings, radial only
    L10 = (C / Peq) ** 3                # ×10^6 rev
    L10h = L10 * 1e6 / (spd * 60.0)
    print(f"| {loc} | {des} | {C/1000:.1f} | {Peq/1000:.2f} | {spd:.0f} | "
          f"{L10:.0f} | {L10h:,.0f} |")

print("\n*Input bearing runs fastest and governs life; output bearings run slow "
      "and last far longer.*\n")

# ---- ANALYSIS-DRIVEN RATING (honest governing-limit study) --------------
SFc_min = min(r[7] for r in results)            # worst contact SF (load basis)
P_contact = P * SFc_min / 1000.0                # power for SF_contact = 1.0
L10h_input = 487e6 / (n1 * 60.0)                # input 6208 life at design P
P_bearing = P * (L10h_input / 20000.0) ** (1.0 / 3.0) / 1000.0  # for 20,000 h
P_rated = min(P_contact, P_bearing)
print("## Analysis-driven rating (governing limits)\n")
print(f"- **Tooth-contact limit:** SF_contact = 1.0 at **{P_contact:.0f} kW** "
      "(carburized & ground teeth) — pitting governs the gears.\n"
      f"- **Input-bearing limit:** 6208 reaches the 20,000 h heavy-duty target "
      f"only up to **{P_bearing:.0f} kW**.\n"
      f"- **=> Verified continuous rating (as modeled): ~{P_rated:.0f} kW** "
      "(33 hp), governed by the input bearing.\n")
print("**Recommendations (design-improvement loop):**\n"
      "1. *Upsize the input bearing* 6208 -> 6408 (C 29 -> 63.7 kN): input L10h "
      "rises from ~5,400 h to ~57,000 h, removing the bearing limit — the unit "
      f"then becomes contact-limited at ~{P_contact:.0f} kW.\n"
      "2. *Specify carburized & ground gears* (grade 2) to hold the contact "
      "allowable, or widen stage-2 face / step up to m = 6 mm to lift SF_contact "
      "above 1.25 for full shock margin.\n"
      "3. Net: a few targeted changes lift the rating from ~24 kW to ~31 kW "
      "(+30%) with no change to centre distances or envelope.\n")
print("## Factor justification\n"
      "- **Ko = 1.5** — moderate shock typical of road-machinery travel drives.\n"
      "- **Kv** — AGMA dynamic factor from pitch-line velocity (Qv 7, commercial-ground).\n"
      "- **Km = 1.3** — straddle-mounted gears, moderate face width.\n"
      "- **J / I** — standard AGMA geometry factors for 20° full-depth externals.\n"
      "- **Allowables** — AGMA grade-2 carburized & ground alloy steel "
      "(Sat 450 MPa, Sac 1550 MPa).")
