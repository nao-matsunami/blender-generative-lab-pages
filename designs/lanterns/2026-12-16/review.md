# Torque Fold Lantern — 2026-12-16 review

| Concern | Design assumption | Check performed | Observation | Needed physical test |
| --- | --- | --- | --- | --- |
| Form and shadow | Five turning folds and diamond voids read unlit and cast a distinct pattern | Initial and revised Blender renders; live GLB floor at 35 and 95 mm source heights | Revised form reads; shadow expands at 95 mm but has weak edges | Measure actual LED distribution and surface response |
| Mesh | 5.2 mm nominal wall and continuous upper/lower bands provide a printable shell | Blender bmesh audit; independent binary STL edge/component audit | 171.07 × 170.15 × 162 mm; positive volume; 74,570 triangles; all edges two-face; one component | Slicer thin-wall, bridge, support and print tests |
| LED access | Bottom path clears a nominal 70 mm Etevia body; top remains open | Analytic radius, bottom opening estimate ≥112 mm | Nominal clearance only; no mounting plate or retention | Measure actual Etevia/E26, control/charge reach, insertion, retention |
| Thermal and stability | Open ends may aid ventilation; level bottom rim may stand | Geometry and render inspection only | No operational or contact test | Temperature, airflow, tip/stability and contact testing |

No external AI review was sent. No print candidate was selected.
