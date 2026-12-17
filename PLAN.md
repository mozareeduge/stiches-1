# Plan · S9 · The Kashan room in 3D (wall work, wire, TV)

**Goal.** A presentable 3D model of the piece as it will stand in Kashan. Minoo's collage IMG_3362 hangs on the wall. A wire falls from under its frame to an old CRT on a stool, and the TV plays the 32 s loop. Deliver four stills, one 32 s walkthrough with the loop playing in sync on the screen, and a contact sheet. The model is built so that real measurements replace the assumed ones by editing one file.

**Folder.** `live/kashan-room-3d/` (new; `live/kashan-live-2026-12-10/` is only read, never written).
**Check.** `python -I tools/check_room3d.py --stage contract|geometry|render`. It is frozen. Do not edit it while doing S9. If it is wrong, say so under `state:` in BACKLOG and stop.

## The four rules that make this hard to get wrong

1. **One source of numbers.** Every size, position, colour, camera and file path is in `scene.json`. Scripts read it; nobody types a dimension anywhere else. To change the room, change `scene.json` and re-run from step 2.
2. **One job per tool.** Sculta makes **solid geometry only** (wall, floor, frame, stool, TV case, wire). TouchDesigner adds **the two pictures, the lights, the cameras and the render**. The collage image and the TV screen are flat rectangles that TouchDesigner places from `scene.json`. Sculta never builds them, so their UVs are always 0–1 and the right way up.
3. **A check after each stage.** Do not start a stage until the check for the stage before it passes.
4. **His studio rules hold.** Minoo's originals are never changed: the HEIC is only decoded into a copy. Nothing is overwritten: new names next to the old. Run Python with `-I`. Nothing opens, plays or records by itself, and TouchDesigner opens only at step 4, after he says go. Nothing is published without his and Minoo's consent. Look at the frames yourself before any claim about the picture.

## Space (from scene.json, repeated here only so it can be read)

Metres, **Z up**. X runs along the wall, to the right for a visitor facing it. Y comes out of the wall into the room. The origin is on the floor at the wall face, under the collage centre. TouchDesigner is **Y up**: the builder converts once, `(x, y, z) → (x, z, −y)`, on one parent COMP.

| Thing | Where (assumed until measured; the check prints each as WARN) |
|---|---|
| Collage | 1.00 × 0.815 m, centre 1.50 m high, in a 25 mm black frame, 35 mm deep |
| Stool | 45 cm high, 38 cm square, 80 cm right of the collage centre and 55 cm out from the wall |
| TV | 43 × 40 × 40 cm black case (the Panasonic 17″ he sent), 34 × 25.5 cm 4:3 screen |
| Wire | 8 mm black. It falls from the frame's bottom edge, crosses the floor in front of the stool and rises to the front AV jack below the screen, so the Exit B collapse lands where the wire really enters |
| Screen video | `Kashan-TouchDesigner-43-C6-review.mp4` (latest review, **not his pick**: swap that one line in scene.json when he picks) |

## Steps

### 0 · Read and confirm (no writing)
Read this file, `scene.json`, `tk use sculta` and `tk use touchdesigner` → `references/enter-media.md`.
Run `python -I tools/check_room3d.py --stage contract` from `stiches/`. **It must say ALL PASS** (it did on 17 Dec 2026).

### 1 · Collage texture: `make_texture.py` → `textures/IMG_3362-wall.png`
- Decode `references/2026-12-11-tv-version/IMG_3362.heic` with `pillow_heif` (installed). Apply the EXIF orientation (`ImageOps.exif_transpose`) and convert to sRGB 8-bit RGB. Make the long side 4096 px (LANCZOS).
- **Nothing else**: no crop, no colour change, no sharpening. Treat the whole photo as the sheet. If the photo shows wall or floor around the sheet, stop and ask him. Do not guess a crop.
- Write a `.json` beside the PNG with the source path, the source SHA-256, the size and the orientation applied.

### 2 · Geometry: `make_room.py` → `build/`
`make_room.py` reads `scene.json` and **generates** the Sculta scripts. Nobody writes a `.sculta` file by hand.
- `build/room.sculta`: all six parts as named parts. Then run:
  `tk run sculta sculta.py eval --strict --critique --scene --out <ABS>/build/room.glb --render <ABS>/build/preview.png --draw <ABS>/build/blueprint.svg <ABS>/build/room.sculta`
- `build/parts/<name>.sculta`: one per part (`wall floor collage_frame stool tv_case wire`), each evaluated with `eval --strict --out <ABS>/build/parts/<name>.obj`.
- **Use absolute paths.** `tk run` resolves relative paths from the skill folder, not from here.
- Every command line and its whole output goes into `build/eval.log`, appended in order.
- Use these primitives and nothing more inventive:

| Part | Sculta |
|---|---|
| wall, floor, tv_case | `box(sx,sy,sz)`, then `align(x,min,..) \| align(y,min,..) \| align(z,min,..)` to the `box_min` from scene.json. This is placed by its edges, so it does not depend on what `at=` means. tv_case may add `bevel(vertical, 0.015)` |
| collage_frame | `box(outer_w, depth, outer_h)` aligned the same way, then `cut` a `box(w, depth*3, h)` at the image centre: a rim, open at the back |
| stool | seat `box` aligned to its top at `seat_top_z`, plus four `cyl(leg_r, seat_top_z − seat_t)` at the leg centres (inset `leg_inset + leg_r` from each seat edge), all as one part |
| wire | `tube(points, r=r)` with **exactly** the scene.json points. It is a straight polyline: no `bezier`, no `nurbs`, because the check tests straight segments |

Colours go through `mat(name, color=…)` from scene.json. Roughness is 0.9 for the wall and floor, 0.6 for the TV and 0.5 for the frame and wire.

**Check:** `--stage geometry` ALL PASS. It reads every OBJ's box against scene.json and prints whether the OBJs came out Z-up or Y-up. Write that line into `build/eval.log` by hand, because step 4 needs it. Look at `build/preview.png` yourself.

### 3 · Stop and ask
Show him `build/preview.png`, `build/blueprint.svg` and the WARN list. Ask for any real measurements now. Each one is a single line in scene.json, followed by steps 2–3 again. Ask whether to open TouchDesigner. **Do not open TouchDesigner until he says go.**

### 4 · TouchDesigner: `build_room_td.py` → `Stiches-Kashan-room.toe`
- Start from a new empty project in TouchDesigner 2025.33230 and save it first as `live/kashan-room-3d/Stiches-Kashan-room.toe`. If that name exists, add `-2`. Never touch `Stiches-at-Kashan*.toe`.
- Run the builder in the Textport the way enter-media.md step 3 shows: `exec(compile(...), {"__file__": ..., "__name__": "__main__"})`. The builder reads `scene.json` from beside itself.
- What the builder makes, under `/project1/room`:
  - `world`, one Geometry COMP holding everything, with Ry = Rz = 0 and **Rx = −90 only if step 2 said Z-up** (0 if Y-up). **Self-test:** the builder loads `wall.obj` and compares its world bounds with the converted scene.json box. If they don't match within 2 mm, it raises and builds nothing more.
  - One Geometry COMP per OBJ, each with a File In SOP (absolute path) and a PBR MAT using the colour and roughness from scene.json.
  - `collage_image`: a Rectangle SOP of size `w × h` at its converted centre, facing the room. Phong MAT with its colour map from a Movie File In TOP of the PNG.
  - `tv_screen`: a Rectangle SOP of size `w × h`. Constant MAT, so the CRT glows and lighting doesn't dim it. Its texture is a Movie File In TOP of the screen video with **Play Mode = Specify Index, Index Unit = Frames, index = `op('score_frame')[0]`**, where `score_frame` is a Constant CHOP the render loop sets. The video never plays by its own clock.
  - Lights: one spot at about (0, 2.4, 2.6) aimed at the collage centre, 40° cone, shadows on. Ambient at 0.25. No light from the TV.
  - One Camera COMP per scene.json camera. **viewanglemethod = horizontal FOV, then fov = fov_deg.** Each looks at a Null COMP placed at `target`, all positions converted. Render TOP at 1920 × 1080 with 8× antialias.
- **Stills:** set `score_frame = still_score_frame` (380, inside the tear), cook, and save `renders/still-<camera>.png`.
- **Walkthrough:** for n = 0…767, set `score_frame = n`, blend the camera eye and target from `front` to `tv_close` with smoothstep(n/767), cook, and save `renders/frames/f%04d.png`. The render is stepped, not real-time, so no frame is dropped. Then outside TouchDesigner:
  `ffmpeg -framerate 24 -i renders/frames/f%04d.png -i <screen video> -map 0:v -map 1:a -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -shortest renders/walkthrough.mp4`
  The sound is the score's own track, copied in sync. Nothing plays while it renders.

### 5 · Contact sheet: `make_contact.py` → `renders/contact.jpg`
Two rows. The four stills, labelled. Then walkthrough frames 0, 192, 380, 575 and 767, each labelled with its frame number. **Look at it**: the collage is the right way up and not mirrored (compare with `IMG_3362-preview.jpg`), the screen shows the loop, the wire reads from frame to TV, and nothing floats or sinks into the floor.

### 6 · Check and close
Run `--stage render` and get ALL PASS. Among other things it tests that the collage and the screen are mapped **as is**, not mirrored, upside down or rotated, by correlating the rendered pixels with the source. Then update BACKLOG S9 `state:` with the paths and the WARN list still open, and wait for his pick. Close only with `tk tool proj done S9`.

### 7 · Optional, only on his yes: a 3D viewer he can turn
A local `viewer.html` (three.js) that loads `build/room.glb`, puts the same two textures on the same two rectangles from scene.json, plays the loop muted, and offers the four cameras as buttons. Keep it as a local file. **Do not publish it as an artifact or anywhere else without his and Minoo's consent.**

## Traps an agent falls into here, and what stops each

| Trap | What stops it |
|---|---|
| Typing a size into a script | Scripts are generated from scene.json, and the geometry check compares every OBJ's box with it |
| Z-up vs Y-up turns the room on its back | Step 2 prints which one the OBJs are; the step 4 self-test raises on a mismatch |
| Collage or screen mirrored or upside down | They are TouchDesigner rectangles with plain 0–1 UVs; the render check correlates them with the source in four orientations |
| The TV video drifts from the score | Specify Index locked to `score_frame`, a stepped render, and audio muxed from the same file |
| A wrong FOV (vertical vs horizontal) crops the picture | `viewanglemethod` is set first; the contract check already proves each camera sees its `must_see` parts at horizontal FOV |
| The wire cuts through the stool or TV | The contract check samples the wire every 1 mm against the frame, TV, seat and legs |
| `tk run` writing into the skill folder | Absolute paths only (step 2) |
| Overwriting the live score or a render | Its own folder, new names, and the live folder is read-only |
| Claiming it looks right from the numbers | The contact sheet must be looked at (step 5) and his pick is required |
| A permissive Sculta eval slipping through | eval.log must record `--strict`, and every report must be WT=ok NM=0 |

## Waiting on him (each one is a line in scene.json)
Real collage size and frame · hanging height · the real TV (model, case colour, screen glass size, which input: front AV or rear) · the stool and where it stands · the wire and where it leaves the frame · which render plays on the TV (B, C5 or C6).
