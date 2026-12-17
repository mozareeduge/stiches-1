"""Generate viewer.html from scene.json + build/room.glb. Nothing in the page is typed by hand.

python -I make_viewer.py      (from this folder or anywhere)

Writes textures/viewer/collage.jpg and textures/viewer/screen-loop.mp4 (small derived copies; the HEIC and the
score render stay untouched), then viewer.html with everything embedded so it opens from file:// with a double-click.
An existing viewer.html is kept as viewer-prev-<date>[-n].html, never overwritten.
Coordinates: scene.json is Z up; three.js is Y up. One conversion, (x, y, z) -> (x, z, -y), done in the page by toThree().
"""
import base64, datetime, json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "scene.json").read_text(encoding="utf-8"))
P = S["parts"]
OUT = HERE / "textures" / "viewer"
OUT.mkdir(parents=True, exist_ok=True)

# 1 collage: JPEG copy of the decoded texture (whole picture, no crop, no colour change)
tex = HERE / P["collage_image"]["texture"]
jpg = OUT / "collage.jpg"
Image.open(tex).convert("RGB").save(jpg, quality=90)

# 2 screen: small silent copy of the score render for the page (the page is muted anyway)
vid_src = (HERE / P["tv_screen"]["video"]).resolve()
vid = OUT / "screen-loop.mp4"
if not vid.exists() or vid.stat().st_mtime < vid_src.stat().st_mtime:
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vid_src), "-an", "-vf", "scale=640:480",
                        "-c:v", "libx264", "-crf", "30", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", str(vid)])
    if r.returncode:
        sys.exit("ffmpeg failed making the screen copy")

roughness = {"wall": 0.9, "floor": 0.9, "tv_case": 0.6, "collage_frame": 0.5, "wire": 0.5, "stool": 0.7}
config = {
    "parts": {k: {"color": P[k]["color"], "roughness": roughness[k]} for k in roughness},
    "collage": P["collage_image"], "screen": P["tv_screen"], "cameras": S["cameras"],
    "light_eye": [0.0, 2.4, 2.6],  # PLAN step 4: spot in the room aimed at the collage centre, 40 deg cone
}


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


page = (HERE / "viewer.template.html").read_text(encoding="utf-8")
page = (page.replace("__CONFIG__", json.dumps(config))
            .replace("__GLB__", b64(HERE / "build" / "room.glb", "model/gltf-binary"))
            .replace("__COLLAGE__", b64(jpg, "image/jpeg"))
            .replace("__SCREEN__", b64(vid, "video/mp4")))

dst = HERE / "viewer.html"
if dst.exists():
    stamp, n = datetime.date.today().strftime("%Y%m%d"), 0
    while True:
        keep = HERE / f"viewer-prev-{stamp}{'' if n == 0 else '-' + str(n)}.html"
        if not keep.exists():
            break
        n += 1
    shutil.move(dst, keep)
    print(f"kept the old viewer as {keep.name}")
dst.write_text(page, encoding="utf-8")
print(f"wrote {dst.name} ({dst.stat().st_size / 1e6:.1f} MB): collage {jpg.stat().st_size / 1e6:.1f} MB, screen {vid.stat().st_size / 1e6:.1f} MB")
