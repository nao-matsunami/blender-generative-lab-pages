# Arc Projection Shade — 2026-12-23

## Construction

A seven-sided, unequal folded shell has one planar projection face. Three analytic parabola-ribbon prisms subtract 10 mm wide apertures from that face. The opening centers are z=49/91/132 mm, half widths 55/49/42 mm, and curvature amplitudes +10/−6/+8 mm. Their tilts are +6/−7/+4 mm. Outer bounds are 165 × 143 × 170 mm; nominal wall is 5–6 mm. A sampled front bridge minimum is approximately 13.3 mm. The bottom contact rim and upper rim are continuous; top and underside remain open. The source is an ideal point 100 mm behind the face, with the wall initially 300 mm beyond it.

## Recent comparison and revision

| Previous work | Main structure | Today's change |
| --- | --- | --- |
| 2026-12-20 Eclipse Basin | Low, broad shell with three kite apertures | Upright seven-plane screen and curved, deliberately projected bands |
| 2026-12-21 Parallax Screen | Two nested perforated sleeves | One closed faceted shell with a specified projection face |
| 2026-12-22 Graded Cell Lantern | Dense graded cell field | Three sparse analytic arcs and planar wall composition |

Initial Blender render showed no holes because cutter end caps were wrong; STL had 594 nonmanifold edges. Cutter topology, opening width, material exposure and camera were changed, then the second render was visually inspected. The final preview shows all three apertures, an uninterrupted bottom edge and visible side folds.

## Evidence and next checks

| Concern | Design assumption | Check performed and observation | Still needed |
| --- | --- | --- | --- |
| Closed, connected shell | Boolean prisms cut a manifold front wall | Blender: zero nonmanifold edges, positive signed volume. Binary STL: 1,252 triangles, 1,878 two-face edges, one component | Slicer layers and printed fit |
| Projection motif | The ideal point lies 100 mm behind the openings | Direct GLB shadow rendering at source 70 mm/wall 300 mm showed three arcs and a broad unwanted crown band; at 95 mm/450 mm the arcs grew and shifted | Actual cordless LED, cardboard mask, wall photos, illuminance and blur |
| Structural bridge | About 13.3 mm minimum between arc bands by sampled equations | Analytic interval sampled at 0.1 mm in front x | Slicer paths, support/bridging and printed strength |
| Bottom and LED access | Open underside and top could allow removable core and airflow | Mesh and preview inspected; no core mount specified | Measure Etevia 70 × 70 × 91 mm and rechargeable E26 geometry, charging/controls/retention, ventilation and heat |
| Stability | Continuous bottom rim is a contact surface | Only CAD appearance and manifold geometry checked | Physical standing, rocking and tipping test |

This is a form and virtual light study. No slicer, physical print, electrical, thermal or real LED optical test has been performed. No print candidate has been selected. No external AI review was sent for this piece.

## 2026-12-23 viewer correction after user review

The left curve-derived plane hid the result the user wanted to inspect, so it was removed. The public viewer now defaults to a full wall view rendered from the GLB shadow map and offers a button for the object/floor view. Browser inspection on desktop and 390 px mobile showed three aperture bands and a separate broad band leaking from the open crown. The latter is a design weakness to resolve through a top rim/baffle study and physical LED test. The wall framing expands with distance. These are virtual point-light observations, not real LED measurements.
