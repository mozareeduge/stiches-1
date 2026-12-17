# S9 — The Kashan room in 3D (wall work, wire, TV)

Status: steps 0–2 done and checked; step 3 is the stop-and-ask; steps 4–7 are not started. Step 4 needs your go to open TouchDesigner; steps 5–6 need its renders; step 7 is optional.

Last checked 2026-12-17:

- `contract`: **ALL PASS** — 30 PASS, 0 FAIL, 10 WARN (assumed measurements).
- `geometry`: **ALL PASS** — 45 PASS, 0 FAIL, 10 WARN; 12/12 Sculta reports `WT=ok NM=0`; all six OBJ parts are Z-up and their bboxes match `scene.json`.
- `render`: **NOT RUN** — stills, walkthrough and contact sheet do not exist yet because TouchDesigner has not been opened.

## The model

- `build/room.glb` — glTF 2.0, Y-up (`sculta_yup: true`), six nodes, watertight, no materials or textures (TouchDesigner adds those). Overall bounds match `scene.json` converted to Y-up: x −2..2, y −0.02..3, z −4.5..0.15.
- `build/parts/<name>.obj` — six Z-up parts (`wall`, `floor`, `collage_frame`, `stool`, `tv_case`, `wire`); bboxes match `scene.json`. These are what the TouchDesigner builder converts and places.
- `build/room.sculta` — generated from `scene.json`; `build/parts/<name>.sculta` — one per part.
- `build/preview.png` — 512×512 Sculta preview (the step-2 render).
- `build/preview-hi.png` — 1920×1920 inspection render of all six parts (extra; the plan's step-2 render is `preview.png`).
- `build/blueprint.svg` — dimensioned FRONT/RIGHT/TOP/ISO drawing.
- `build/eval.log` — every command and full output of the last regeneration, including the 12 strict `WT=ok NM=0` reports.
- `build-prev-20261217/` — the build before the 17 Dec regeneration, kept rather than overwritten.
- `textures/IMG_3362-wall.png` — 4096×3339 sRGB, LANCZOS, whole photo, EXIF orientation 1; sidecar JSON beside it.
- `textures/archive/IMG_3362-wall-p3-3212-prev-20261217.{png,json}` — the previous generated texture (Display P3, 3212×2618), kept for history.

The HEIC original is untouched. The live score folder is read-only. Nothing is published.

## Fixes made 2026-12-17

1. **Texture.** The old PNG was Display P3 at 3212×2618. `make_texture.py` now reads the source path from `scene.json`, converts Display P3 → sRGB with ImageCms, resizes the long side to 4096 with LANCZOS, and writes an sRGB ICC profile. The old P3 texture is kept in `textures/archive/`.
2. **`make_room.py`.** Removed a dead `TOL = P` line; it now exits nonzero if any Sculta eval fails instead of printing “build complete”; the log header is ASCII. The build was regenerated and both checks pass.
3. No changes to `scene.json`, `PLAN.md`, or the frozen check.

## Check commands (from `stiches/`)

```
python -I tools/check_room3d.py --stage contract
python -I tools/check_room3d.py --stage geometry
python -I tools/check_room3d.py --stage render    # not run yet: needs TD renders
```

Regenerate the texture and geometry:

```
python -I live/kashan-room-3d/make_texture.py
python -I live/kashan-room-3d/make_room.py
```

## Still assumed — the 10 WARNs (one line each in `scene.json`)

1. `collage_image.w` — measure the sheet (currently 1.00 m).
2. `collage_image.h` — w × photo aspect (currently 0.815 m).
3. `collage_frame` — border/depth/colour (currently 25 mm / 35 mm / black).
4. `collage_frame.centre.z` — hanging height (currently 1.50 m).
5. `stool` — size/seat height/position (currently 45 cm, 38 cm, 0.80/0.55).
6. `stool.seat_centre_xy` — where it stands (currently 0.80 m right, 0.55 m out).
7. `tv_case` — model/case colour/screen glass/input (currently Panasonic 17″ black, front AV).
8. `tv_screen` — visible glass size (currently 340 × 255 mm, 4:3).
9. `wire` — type/jack and where it leaves the frame (currently 8 mm black, front AV jack).
10. `tv_screen.video` — which render plays (currently C6, not his pick).

## Waiting on you

- Real measurements for any of the 10 WARNs you want locked in. Each is one `scene.json` line; I’ll update it, re-run steps 2–3, and re-check.
- “Go” to open TouchDesigner for step 4: build `Stiches-Kashan-room.toe` (new file; never touch `Stiches-at-Kashan*.toe`), four stills, the 768-frame walkthrough with the loop in sync and its sound, a contact sheet, then `--stage render` ALL PASS.
- Your pick of the TV render (B / C5 / C6) when you have one.

## Safety

- Silent by default: nothing plays, records, or opens a window by itself.
- Nothing published without your and Minoo’s consent.
- The HEIC and the live score folder are read-only.
- No TouchDesigner has been opened in this session.