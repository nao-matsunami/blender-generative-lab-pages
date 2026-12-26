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
| Stray light | A stationary cowl can cover the rear aperture while the shade rotates | Revised GLB in browser at 0° and 180°, 125 mm and 92 mm | Intended front image remains; the earlier rear ghost is absent in the checked views | Confirm stationary mounting, real LED beam and material transmission |
| Mesh closure | One joined shell with grip | Blender mesh audit and independent binary STL edge/component audit | 0 nonmanifold edges, positive volume; 220 STL triangles, 330 edges each twice, one component | PrusaSlicer with actual printer/material profile; local opening and belt layers |
| Stability and handling | Broad continuous base and grip belt | Geometry and preview inspection only | 232.19 × 150 mm footprint; 6 mm nominal wall; no physical detent | Print small grip/rotation segment, measure friction and tipping |
| Removable LED | Open bottom offers insertion route | Dimensional drawing only | Etevia listing 70 × 70 × 91 mm; E26 envelope unknown | Measure actual core, port, controls, retention and repeated insertion |
| Optical and thermal outcome | Virtual point creates crisp images | Ideal real-time shadow map only | Finite emitter, transmission, beam, illuminance and heat not represented | Real LED and material tests, continuous-operation temperature |

No independent external AI review was sent; AI critique cannot substitute for slicer or physical measurements.

## 2026-12-26 evening correction — balance of the two projections

The user observed that the 5 looked stretched when the opposite arrow was shown. Two mechanisms needed separate checks: light escaping from the aperture on the far side, and a mismatch between the actual viewer source height and the 125 mm inverse-projection design height. The user's open viewer was set to **92 mm**, at which the front 5 itself enlarged substantially.

The revised GLB includes a **separate stationary L-section cowl**, 90 × 18 × 130 mm, at local `y=47..65 mm`. Its upright part spans `y=59..65 mm`, behind the virtual point at `y=30 mm`. The exterior shade alone rotates. In the local point-light viewer, 0°/125 mm still casts the 5 and 180°/125 mm still casts the arrow; the ghost from the rear-facing aperture was no longer visible in either checked view. At 92 mm, no rear glyph appeared in the checked views, but the foreground 5 and arrow still enlarged. The viewer adds a 125 mm reset and an explicit off-design-height note. This preserves the failure mode for inspection rather than hiding it.

The shade and cowl are separate STL parts. The shade remains 220 triangles, one component and all 330 edges two-face. The cowl is 20 triangles, one component and all 30 edges two-face; Blender found positive volume and zero nonmanifold edges. The cowl's foot, attachment to a stationary LED carrier, clearance during shell rotation, possible collision with Etevia/E26 hardware, ventilation, slicing and heat are **unverified**. Do not treat the virtual balance as a validated physical lamp. If the measured emitter center is around 92 mm rather than 125 mm, both apertures should be inverse-projected again for the chosen fixed source height; an image sharp at both heights is not claimed.
