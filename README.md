# Mechanical Design & Engineering Portfolio

Parametric CAD, FEA, and full machine-design projects by **Madhukar Reddy Janga** — Mechanical & Manufacturing Engineer (M.S. Mechanical Engineering, SIUC).

Every part here is **modeled parametrically in code (FreeCAD / Python)**, validated where relevant with **FEA (CalculiX)** and cross-checked against hand calculations, and documented from design basis to drawings. The focus: **hydraulics, brakes, off-highway components, and design-for-manufacturing**.

> All models export to **STEP** (open in any CAD — CATIA, NX, SolidWorks, Creo) and **STL** (3D print).

---

## 🔧 Hydraulics & Brake Systems

### Hydraulic Directional Control Valve Body (4/3 spool valve)
Precision spool bore, cross-drilled porting into relief grooves, design-for-casting. FEM-validated.

![Valve cross-section](images/valve_INSIDE_section.png)
![Valve FEM](images/valve_FEA_stress_vonMises.png)

- Peak von Mises **63.5 MPa @ 250 bar**, FOS **4.35**; matched thick-wall (Lamé) hand calc (Kt ≈ 2.1 at the port intersection).
- `hydraulics-and-brakes/hydraulic_valve_body.py`, `valve_fem.py`, `thermal_valve.py`

### SAHR Brake Actuator (Spring-Applied, Hydraulically-Released)
Fail-safe park/emergency brake — springs apply, hydraulic pressure releases; lose pressure → brake engages.

![SAHR cross-section](images/sahr_cross_section.png)

- Sized the spring-vs-pressure force balance; FEM FOS **7.4**.
- `hydraulics-and-brakes/sahr_actuator.py`, `sahr_fem.py`, `sahr_schematic.py`

### Hydraulic Cylinder — FEA-driven design improvement
Double-acting tie-rod cylinder (Ø63 bore, Ø36 rod). FEA found a stress concentration at the ports; I redesigned and re-verified.

![Cylinder section](images/cylinder_SECTION.png)

| | Before | After |
|---|---|---|
| Peak von Mises | 280 MPa | **175 MPa** |
| Factor of safety | 1.3 | **2.0** |

![Before](images/cylinder_FEA_vonMises.png) ![After](images/cylinder_FEA_vonMises_IMPROVED.png)

- `hydraulics-and-brakes/hydraulic_cylinder.py`, `cylinder_fem.py`, `cylinder_fix.py`

---

## 🏭 Belt Conveyor System — concept to production
Full machine-design project: design calculations → CAD → BOM → **PLC/VFD controls + HMI** → safety & commissioning → master report.

![Conveyor](images/conveyor_iso.png)

- 3 m × 500 mm belt, 0.30 m/s, ~36 cartons/min, 0.25 kW VFD drive.
- PLC ladder logic (9 DI / 5 DO), Cat 3/PLd safety (E-stop → VFD STO), HMI screen.
- `conveyor-system/` (6 phase scripts + report generator)

---

## 🛠️ Body-Panel Welding Fixture
Automotive weld jig using the **3-2-1 locating principle** — rest pads + round/diamond pins + toggle clamps, with a GD&T datum scheme (A|B|C).

![Fixture](images/fixture_iso.png)

- `weld-fixture/weld_fixture.py` (+ a CATIA build-guide generator)

---

## 🥣 Cereal-Bag Vending Machine (full machine design)
6 shelves × 4 racks (24 spiral dispensers), curved anti-burst drop chute, cash/card/tap payment module, GA + section drawings + BOM.

- `vending-machine/` (model, drawing, section, subassemblies)

---

## 📐 Fundamentals
Parametric Part-Design exercises and a dimensioned drawing pipeline.
- `fundamentals/first_part.py`, `l_bracket.py`, `l_bracket_drawing.py`

---

## 🧰 Tools & Methods
**CAD:** FreeCAD (Python API), STEP/STL export · concepts transfer to CATIA / NX / SolidWorks / Creo
**Analysis:** FEA (CalculiX) — structural & thermal · hand-calc validation (Lamé, force balance)
**Controls:** PLC ladder logic, VFD, HMI, machinery safety (ISO 12100 / 13849)
**Design:** GD&T, tolerance stack-up, DFM/DFMA, design-for-casting, 3-2-1 fixturing

## 📫 Contact
**Madhukar Reddy Janga** — Mechanical & Manufacturing Engineer
🔗 linkedin.com/in/madhukar-janga
