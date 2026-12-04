# Hexapod underactuated leg — Final_leg_hexa V2.4f

A 3D-printed, **single-actuator (1 DOF) hexapod leg**. One MG996R servo drives a rack-and-pinion slider, and a closed-chain linkage of 10 bodies (Yoon–Choi type) turns that 15 mm of linear travel into the whole lift-and-reach motion of the femur, tibia and foot.

Everything is printed in PLA except the screws, nuts and anti-friction parts (PTFE washers, grease). The **right leg (DROITE)** is the reference; the **left leg (GAUCHE)** is its mirror image.

<p align="center">
  <img src="assets/solidworks_side_on_ground.png" width="48%" alt="SolidWorks – side view, foot on the ground">
  <img src="assets/solidworks_side_lifted.png" width="48%" alt="SolidWorks – side view, leg lifted">
</p>

---

## Demo video

<video src="assets/leg_demo.mp4" controls width="100%"></video>

If the player doesn't appear, ▶ **[watch / download `assets/leg_demo.mp4`](assets/leg_demo.mp4)**.

---

## How it moves

| | |
|---|---|
| Actuator | 1 × MG996R servo, pinion m1.5 Z14 (pitch Ø21 mm) on the servo's cross horn |
| Input | Rack slider (part 15), **15 mm** stroke, guided by 4 printed PLA rollers |
| Servo rotation for the full stroke | **≈ 82°** |
| Foot lift / reach over the stroke | **≈ 103 mm up**, **≈ 63 mm outward** (curved path) |
| Linkage | 11 pin joints (A, C1, C2, D, G, P2, P3, Q2, Q3, Q4, Q5) + hip axis B, 5 link planes |
| Compliance | Spring-loaded tarsus rod (cb, 60 N preload) and spring-loaded foot tip with a D2F micro-switch for ground contact |
| Checks | 0 collisions over 61 poses; robot ≈ 2.2 kg → ≈ 7.3 N per foot (see `verif_solidite_v24.json`) |

---

## Kinematic simulation (browser)

<p align="center"><img src="assets/simulation_viewer.png" width="85%" alt="Browser simulation of the leg linkage"></p>

`simulation/leg_sim.html` is a self-contained 3D viewer: it solves the closed-chain linkage for any slider position and moves the real printed-part meshes.

- Play/pause the lift cycle, or scrub the slider through the 0–15 mm stroke
- Live readouts: rack travel, servo angle, foot lift and reach, femur and knee angles, plus a 2D plot of the foot path
- Toggles: see-through coxa/joue, linkage skeleton, foot path

**Open it:** download the repo and open `simulation/leg_sim.html` in a browser (it needs internet to load three.js).
From WSL:
```bash
explorer.exe "$(wslpath -w simulation/leg_sim.html)"
```

**Rebuild it** after changing the CAD (re-export the STEP/STL first):
```bash
cd simulation && python3 build_sim.py     # needs numpy
```
The script reads the joint axes from `1_assemblages/*_meca.step` and `*_levee.step`, and embeds the `*_DROITE.stl` parts. The solved lifted pose matches the CAD within 0.01 mm.

> This is a kinematic simulation only: no forces, motor torque or ground contact. Gazebo/URDF can't represent closed kinematic loops, which is why a custom solver is used. For dynamics, MuJoCo or PyBullet (both support loop constraints) would be the next step.

---

## SolidWorks views

| | |
|---|---|
| ![Plan view 1](assets/solidworks_plan_1.png) | ![Plan view 2](assets/solidworks_plan_2.png) |
| ![Plan view 3](assets/solidworks_plan_3.png) | ![End view](assets/solidworks_end_view.png) |

To get the assembly moving in SolidWorks:
1. Open `1_assemblages/Final_leg_hexa_DROITE_meca.step`.
2. Run the macro `3_SolidWorks/mates_v24.bas` (16 pivots + rib tangent to a roller), then `transp_v24.bas`.
3. Add the **rack-and-pinion** mechanical mate by hand: pitch diameter **21 mm**. Then put a linear motor on the slider (coulisseau).

---

## Repository layout

```
1_assemblages/        STEP assemblies of the right leg
                        *_au_sol  = foot on the ground,  *_levee = leg lifted
                        *_meca    = grouped by moving body (for SolidWorks mates)
                        *_bleu / *_demo_2couleurs / *_achats_en_vert = colour variants
2_pieces_a_imprimer/  Printable parts 01–20, STEP + STL, DROITE and GAUCHE
                        *_a_plat.stl = already oriented flat for printing
3_SolidWorks/         VBA macros: mates and transparency
code/                 Parametric CadQuery source and export / check scripts
simulation/           Browser kinematic simulation and its build script
assets/               Video and pictures used in this README
BOM_visserie_*.xlsx   Bill of materials (screws, nuts, washers)
LISEZMOI_*.md         Detailed design notes and changelog (French)
masses_et_conges.json Part masses (solid PLA) and fillets
verif_solidite_v24.json Strength checks
```

---

## Printing

Printed on a Bambu printer in PLA.

| Parts | Settings |
|---|---|
| Lightly loaded parts | 15 % infill |
| Coxa (01), joue (02), femur (03), slider (15), link cA1 (09), pinion (17) | **4 walls, 40 % infill** |
| Hip bushings (18), pinion bushing (19), rollers (20) | **100 % infill** |
| Pinion (17) | Print upright, horn socket facing down |

Use the `*_a_plat.stl` files. They are already laid flat in their print orientation.

## Hardware to buy (besides the screws)

M4 nuts (×4) and M3 nuts (×12), ISO 7379 shoulder screws Ø5/M4 (joints A, C1, D), M8 × 35 ISO 4014 hip screw, PTFE washers and PTFE grease, the cb rod spring (Ø8 OD, 1.4 mm wire, 28 mm free length), the foot spring (0.6 × 7 × 10) and a D2F micro-switch.
The full list is in `BOM_visserie_Final_leg_hexa_V2_4.xlsx`.

---

## Regenerating the CAD

The parts are generated by `code/yoon_v21_cad.py` (CadQuery), with `code/export_v24.py` for the exports and `code/verif_collisions.py` for the collision check. They need `cadquery`, `trimesh`, `shapely` and `manifold3d`, plus the kinematics data `code/source_cinematique/v21_E0.15_s1*.json`. **That data folder is not in this repository yet.**

The detailed design history (V2.4 → V2.4f, in French) is in [`LISEZMOI_Final_leg_hexa_V2_4.md`](LISEZMOI_Final_leg_hexa_V2_4.md).
