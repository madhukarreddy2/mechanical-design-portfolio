# Highway-Machinery Gearbox — Two-Stage Reduction Unit

A fully-modeled heavy-duty **two-stage spur/involute gear reducer** of the type used
in highway and road-building machinery (road rollers, asphalt pavers, motor graders —
travel / final-drive gearboxes). **Every component is modeled** — not just the gears, but
all the small parts that make it a real, buildable assembly.

Built parametrically in **FreeCAD (Part API, Python)**. The gear teeth are generated from
the **true involute profile** (not approximated), so the meshes are geometrically correct.

---

## Renders

| Assembled (split casing) | Internal (top housing removed) |
|---|---|
| ![assembled](images/gearbox_assembled.png) | ![internal](images/gearbox_internal.png) |

| Gear train (housing hidden) | End view — meshing |
|---|---|
| ![geartrain](images/gearbox_geartrain.png) | ![endview](images/gearbox_endview.png) |

---

## Design Specification

| Parameter | Value |
|---|---|
| Configuration | Two-stage, three-shaft inline spur reducer |
| **Total reduction ratio** | **≈ 10.0 : 1** |
| Stage 1 | z₁ = 17 → z₂ = 53, module **m = 4 mm**, ratio 3.12 : 1 |
| Stage 2 | z₃ = 19 → z₄ = 61, module **m = 5 mm**, ratio 3.21 : 1 |
| Pressure angle | 20° full-depth involute |
| Centre distance — stage 1 | a₁ = m(z₁+z₂)/2 = **140 mm** |
| Centre distance — stage 2 | a₂ = m(z₃+z₄)/2 = **200 mm** |
| Pitch diameters | d₁ 68 · d₂ 212 · d₃ 95 · d₄ 305 mm |
| Face widths | 40 mm (stage 1), 50 mm (stage 2) |
| Design study point | 37 kW @ 1500 rpm |
| **Verified continuous rating** | **≈ 24 kW (33 hp)** as modeled — see analysis |
| Output | ≈ 150 rpm, ≈ 1.5 kN·m at verified rating |
| Lubrication | Splash, ISO VG 220 gear oil, breather + level glass + drain |
| Housing | Split cast casing (horizontal flange), bolted, gasketed |
| Bearings | Rolling-element, 2 per shaft (deep-groove / roller) |

**Why these choices (highway machinery context):** heavy module sizes (4–5 mm) and wide
faces give the tooth bending/contact capacity needed for shock-loaded travel drives;
a split horizontal casing allows the gear train to be dropped in and serviced; rolling
bearings on every shaft carry the high radial separating loads; shaft seals + breather
keep road grit out and let the unit breathe under thermal cycling.

---

## Bill of Materials (41 modeled parts)

| # | Component | Qty | Notes |
|---|---|---|---|
| 1 | Input pinion — z17, m4 | 1 | bored + keyway + hub |
| 2 | Intermediate wheel — z53, m4 | 1 | lightened web |
| 3 | Intermediate pinion — z19, m5 | 1 | |
| 4 | Output wheel — z61, m5 | 1 | lightened web |
| 5 | Input shaft | 1 | stepped, keyseated |
| 6 | Intermediate shaft | 1 | stepped, 2 keyseats |
| 7 | Output shaft | 1 | stepped, protruding drive end |
| 8 | Bearings (races) | 6 | 2 per shaft |
| 9 | Bearing ball sets | 6 | rolling elements |
| 10 | Parallel keys | 4 | one per gear |
| 11 | Housing — lower half | 1 | cast, bearing bores + feet |
| 12 | Housing — upper half | 1 | cast, bolted flange |
| 13 | Bearing end caps | 6 | bolt-circle covers |
| 14 | Rotary shaft seals | 2 | input + output exits |
| 15 | Retaining rings (circlips) | 3 | gear / bearing location |
| 16 | Split-line gasket | 1 | flange seal |
| 17 | Bolt set (flange + caps) | 1 | fastener group |
| 18 | Breather plug | 1 | top |
| 19 | Drain plug | 1 | bottom |
| 20 | Oil sight glass | 1 | side |

---

---

## Engineering Analysis (AGMA 2001 + ISO 281)

Gear-tooth bending & contact stress and rolling-bearing L10 life were hand-calculated
(`gearbox_analysis.py`). Rather than assume a rating, the analysis **drives** it.

**Gear-tooth stress** (37 kW study point, carburized & ground grade-2 steel):

| Stage | Wt [kN] | V [m/s] | Kv | σ_bend [MPa] | SF_bend | σ_contact [MPa] | SF_contact |
|---|---|---|---|---|---|---|---|
| Stage 1 | 6.9 | 5.34 | 1.35 | 334 | 1.35 | 1562 | 0.98 |
| Stage 2 | 15.5 | 2.39 | 1.24 | 438 | 1.03 | 1692 | 0.84 |

**Bearing life (L10):**

| Location | Brg | C [kN] | P_eq [kN] | rpm | L10h [h] |
|---|---|---|---|---|---|
| Input shaft | 6208 | 29.0 | 3.69 | 1500 | 5,410 |
| Intermediate | 6211 | 43.0 | 3.69 | 481 | 54,983 |
| Output shaft | 6213 | 55.3 | 8.23 | 150 | 33,786 |

### Analysis-driven rating & improvement loop
- **Tooth-contact limit:** SF = 1.0 at **31 kW** — pitting governs the gears.
- **Input-bearing limit:** 6208 meets the 20,000 h heavy-duty target only to **24 kW**.
- **➡ Verified continuous rating (as modeled): ~24 kW (33 hp)**, governed by the input bearing.

**Recommended design improvements (no envelope change):**
1. **Upsize input bearing** 6208 → 6408 (C 29 → 63.7 kN): input L10h ~5,400 h → ~57,000 h — removes the bearing limit; unit becomes contact-limited at ~31 kW.
2. **Carburized & ground gears** (grade 2), and/or widen stage-2 face / step to m = 6 mm, to push SF_contact past 1.25 for full shock margin.
3. **Net: +30 % rating (24 → 31 kW)** from a few targeted changes — same centre distances, same housing.

*This is the same analysis-driven-redesign discipline I apply on my hydraulic-valve FEA project — let the numbers find the weak link, then fix it.*

---

## Files

| File | What it is |
|---|---|
| `gearbox_highway.py` | Full parametric build script (run with `freecadcmd`) |
| `gearbox_analysis.py` | AGMA tooth-stress + ISO 281 bearing-life calc |
| `Gearbox_Highway.FCStd` | The assembled CAD model (open in FreeCAD) |
| `images/` | Rendered views (assembled, internal, gear-train, end, exploded) |

## Build it yourself
```bash
freecadcmd gearbox_highway.py        # builds Gearbox_Highway.FCStd
```
Change the `module / teeth / face-width` parameters near the bottom of the script to
re-cut the whole gearbox for a different ratio or torque rating — it is fully parametric.

---

*Modeled by Madhukar Reddy Janga — mechanical design portfolio.*
