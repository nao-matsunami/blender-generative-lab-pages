# Pleated Wing Beacon — design evidence, 2026-12-27

## Rule and comparison

Sixteen asymmetric perimeter points alternate side ridges. The upper perimeter contracts in x by 0.70–0.76 and y by 0.78, leaving the front at y=-75 mm for an inverse-projected continuous 5. The chosen archetype is a folded shell. Against the last three public works (Dec 23 wall arcs, Dec 25 seven-sided monolith, Dec 26 rotating opposed dial), the wing silhouette, folded side construction/surface rhythm, celadon material, and higher oblique composition change. The broad front panel still resembles the preceding floor-five studies and is a visual weakness. Unlit, the scalloped side edge and tapered cap carry the form.

## Review observations

- First Blender GUI preview: side facets too dark, 182 mm roof too dominant. Revision: roof 170 mm, brighter material and exposure, lower/nearer camera; final PNG inspected. Rear folds remain subdued.
- Bottom: continuous lip and open underside; an actual Etevia/E26 holder, reach, clearance and charge route are unresolved. Nominal coordinate-offset wall is 6 mm, roof 9 mm; local width at acute creases is not yet verified.
- Ideal GLB floor view: at 125 mm, 0°, a near-side 5 is readable. At 95 mm it grows and shifts toward the viewport edge. Top is sealed. Underbody and side light spill require physical measurement. The glyph is cast by the GLB, never drawn as a projection texture.

## Evidence levels

| Concern | Design assumption | Check performed | Observation | Still needed |
| --- | --- | --- | --- | --- |
| Floor 5 | point source (0,+30,125) mm, 18 mm target stroke | Browser GLB at 125 and 95 mm | readable at 125; larger and shifted at 95 | actual finite-emitter beam and floor photograph |
| Mesh integrity | folded shell and roof form one part | Blender bmesh and independent binary STL topology | nonmanifold 0, positive volume; 200 triangles, 300 two-face edges, one component | slicer repair/overhang/thin-wall check |
| LED access | bottom opening accepts removable light core | design geometry only | no physical holder or fit claim | Etevia 70×70×91 mm and E26 body/controls/charge measurements |
| Heat and leakage | sealed top, open bottom | visual GLB point-light view | no direct top aperture; bottom/side spill not measured | ventilation, temperature and light measurements |
| Print and stability | continuous bottom lip on plane | mesh bounds and viewport | 214×146×170 mm, planar base | actual printer/material/slicer and physical stand test |

No office print candidate selected. Independent external AI critique was not run because the service and design information to send have not been approved. AI review would not substitute for physical tests.
