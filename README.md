# MAD Arts Dania in 3D

A 3D model and a walkable web viewer of MAD Arts Dania. Floor 1 was traced from the dimensioned exhibit plan (sheet MK2a, 1/8" = 1'-0"). Floor 2 was traced from the right-hand drawing of the room name key.

Open `index.html` in any browser. It's a single file that works offline. The menu at the bottom has Overview, which returns to the overview from anywhere, and switches between Floor 1, Floor 2 and Both, an exploded view with both floors stacked. Start in the overview and click a room to step inside. In the overview, drag to orbit, scroll to zoom and right-drag to pan. Inside a room, drag to look around and click the floor to walk there. On phones and tablets a joystick appears for walking, and pinching raises or lowers your eye height. Scroll, Q / E or the side buttons raise and lower your eye height, and Esc returns to the overview.

The Downloads button (PDF on phones) makes a measured PDF drawing of any room, or one PDF with a plan of each floor followed by every room. Each drawing shows wall lengths in m and ft, overall size, area, ceiling height, a scale bar and north arrow. The PDFs are generated in the page, so this works offline too.

## Contents

| Path | What it is |
| --- | --- |
| `index.html` | The self-contained walkthrough, with three.js r128 and the Archivo font inlined |
| `drawings/MAD-Arts-Dania_all-rooms.pdf` | A pre-made copy of the all-rooms PDF |
| `model/dania_f1.obj` and `.mtl` | The model: walls, overhead doors, floor, yard and the curved cyc cove |
| `model/dania_f1_rooms.json` | Room names (new and old), centres, outlines and plan dimensions |
| `viewer/template.html`, `data.json`, `data_f2.json` | The viewer source. `__DATA__` in the template is replaced by `{"floors": [data.json, data_f2.json]}` |
| `scripts/` | The Python pipeline: wall tracing from the scan, OBJ build, room outlines, cyc cove, previews |

## Model conventions

- Units are meters, with Y up, X east and Z south. The origin is the northwest corner of the building.
- Walls are 3.5 m high, which is the ceiling height Jaime confirmed. Eye height in the viewer is 1.6 m.
- The scale is 25 px = 1 ft on the 200 ppi scan of the plan.

## Floor 2 assumptions

- The floor 2 drawing has no reliable scale. It was scaled so the floor 1 drawing on the same sheet matches the floor 1 model (55.6 px/m at 6x render), and checked against the elevator position, which lines up within about 0.5 m.
- The floor 2 slab sits at 4.0 m and its walls are 3.0 m high. Both are placeholders until real heights are known.
- Only Akiko (2.74 m) and Limbic (2.62 to 3.45 m) have ceiling heights noted on the drawing. Other rooms show no ceiling note.
- Floor 2 is in the viewer only, not in the OBJ yet.

## Known limits

- The walls were traced automatically from the hatched wall bands on the plan. A few fixtures got extruded as wall.
- The MAD Offices block in the southwest of floor 1 (including the unnamed room the old sheet called Green Room) is left out on purpose. A plain wall closes the cut.
- The sheet cuts off the south and west edges of the building, so the model stops there too.
- Room outlines and the dimensions of rooms without a size on the plan are approximate.
- The radii of the cyc cove (1 m floor cove, 1.6 m corners) are assumed.

## Rebuild the viewer

```sh
python3 -c "import json; d={'floors':[json.load(open('viewer/data.json')),json.load(open('viewer/data_f2.json'))]}; s=open('viewer/template.html').read(); open('viewer/index.html','w').write(s.replace('__DATA__', json.dumps(d)))"
```

That page loads three.js from cdnjs. The root `index.html` has it inlined: `scripts/standalone.py` builds it.
