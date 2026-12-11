# MAD Arts Dania, floor 1 in 3D

A 3D model and a walkable web viewer of the ground floor of MAD Arts Dania. Both were traced from the dimensioned exhibit plan (sheet MK2a, 1/8" = 1'-0").

Open `index.html` in any browser. It's a single file that works offline. Start in the overview and click a room to step inside. In the overview, drag to orbit, scroll to zoom and right-drag to pan. Inside a room, drag to look around and click the floor to walk there. Scroll, Q / E or the side buttons raise and lower your eye height, and Esc returns to the overview.

## Contents

| Path | What it is |
| --- | --- |
| `index.html` | The self-contained walkthrough, with three.js r128 and the Archivo font inlined |
| `model/dania_f1.obj` and `.mtl` | The model: walls, overhead doors, floor, yard and the curved cyc cove |
| `model/dania_f1_rooms.json` | Room names (new and old), centres, outlines and plan dimensions |
| `viewer/template.html` and `data.json` | The viewer source. `__DATA__` in the template is replaced by `data.json` |
| `scripts/` | The Python pipeline: wall tracing from the scan, OBJ build, room outlines, cyc cove, previews |

## Model conventions

- Units are meters, with Y up, X east and Z south. The origin is the northwest corner of the building.
- Walls are 3.5 m high, which is the ceiling height Jaime confirmed. Eye height in the viewer is 1.6 m.
- The scale is 25 px = 1 ft on the 200 ppi scan of the plan.

## Known limits

- The walls were traced automatically from the hatched wall bands on the plan. A few fixtures got extruded as wall, and two small curved office walls are missing.
- The sheet cuts off the south and west edges of the building, so the model stops there too.
- Room outlines and the dimensions of rooms without a size on the plan are approximate.
- The radii of the cyc cove (1 m floor cove, 1.6 m corners) are assumed.

## Rebuild the viewer

```sh
python3 -c "s=open('viewer/template.html').read(); open('viewer/index.html','w').write(s.replace('__DATA__', open('viewer/data.json').read()))"
```

That page loads three.js from cdnjs. The root `index.html` has it inlined.
