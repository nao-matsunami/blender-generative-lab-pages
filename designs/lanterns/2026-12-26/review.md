# Projection Dial — 2026-12-26

## Generating rule

Two floor targets are mapped backwards along rays from a **virtual** point source at `(0,+30,125) mm` to a planar mask at `y=-75 mm`. The first is a continuous 17 mm wide numeral 5; the second is a right-pointing arrow. The arrow mask is mirrored to the opposite face. The broad asymmetric eight-sided shell rotates around the source; the 0°/180° positions bring one target at a time to the near-side reading zone. A 5–16 mm high integral flared belt marks the intended turning grip. There is no built detent or rotating base.

Parameters: source `(0,30,125) mm`; target near-floor `y≈-105..-185 mm`; body `232.19 × 150 × 146 mm`; front/back walls nominal `6 mm`; roof `9 mm`; intended minimum structure `6 mm` pending local checks. The underside is open, with a continuous bottom edge. The listed Etevia size is `70 × 70 × 91 mm`; its actual insertion, controls and retention remain untested. E26 size remains unknown. The 125 mm point source is a virtual optical assumption, not either LED's measured light center.

## Changes from the previous three works

- Dec 22: the graded-cell skin has many repeated openings; this has two opposed image masks and a manual switching concept.
- Dec 23: the open, tall three-arc wall shade targets a wall; this has a broad capped shell targeting the floor.
- Dec 25: the single-face seven-sided monolith has one still numeral; this adds a second aperture, wider silhouette, integral flared grip belt, lighter mineral treatment and a lower oblique presentation.

The unlit form still has broad plain faces, so the handling idea and floor interaction carry more interest than the exterior surfaces alone. Its thumbnail is identifiable beside the last three mainly by width and its grip belt. This is a finished Blender asset and virtual light study, not a finished electric product or an approved print candidate.

## Iterations

1. Initial GUI preview: dark, box-like, no grip. Rendered and visually checked.
2. First revision: added the flared belt, brighter material and camera change. The roof was reduced to 132 mm; its 9 mm thickness enclosed the virtual point at 125 mm, and the browser showed no floor projection. Rendered and visually checked.
3. Corrected revision: roof 146 mm, inner roof face 137 mm, source below it. Rerendered and visually checked. Viewer shows both direct GLB-cast floor images.

## Evidence ledger

| Concern | Design assumption | Check performed | Observation | Physical test still needed |
| --- | --- | --- | --- | --- |
| 0°/180° imagery | Opposed inverse masks target one near-floor zone | Desktop and 390 px browser with own GLB and ideal point light | 5 at 0°, arrow at 180°; 90° breaks both | Cardboard masks with chosen rechargeable LED, fixed reading position and photographs |
| Stray light | Solid sides and roof should constrain most rays | Browser at both indexed positions and intermediate angle | Opposite aperture casts small extra patches behind shell | Baffle geometry and real LED beam/ambient-light test |
| Mesh closure | One joined shell with grip | Blender mesh audit and independent binary STL edge/component audit | 0 nonmanifold edges, positive volume; 220 STL triangles, 330 edges each twice, one component | PrusaSlicer with actual printer/material profile; local opening and belt layers |
| Stability and handling | Broad continuous base and grip belt | Geometry and preview inspection only | 232.19 × 150 mm footprint; 6 mm nominal wall; no physical detent | Print small grip/rotation segment, measure friction and tipping |
| Removable LED | Open bottom offers insertion route | Dimensional drawing only | Etevia listing 70 × 70 × 91 mm; E26 envelope unknown | Measure actual core, port, controls, retention and repeated insertion |
| Optical and thermal outcome | Virtual point creates crisp images | Ideal real-time shadow map only | Finite emitter, transmission, beam, illuminance and heat not represented | Real LED and material tests, continuous-operation temperature |

No independent external AI review was sent; AI critique cannot substitute for slicer or physical measurements.
