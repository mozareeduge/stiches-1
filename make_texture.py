"""Step 1 · Collage texture: decode IMG_3362.heic -> textures/IMG_3362-wall.png.
Reads only scene.json's source path; writes a decoded copy next to the PNG.
The HEIC original is never modified.
"""
import hashlib, io, json
from pathlib import Path
from PIL import Image, ImageCms, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()

HERE = Path(__file__).resolve().parent                   # live/kashan-room-3d/
SCENE = json.loads((HERE / "scene.json").read_text(encoding="utf-8"))
SRC_REL = SCENE["parts"]["collage_image"]["source"]
SRC = (HERE / SRC_REL).resolve()                          # stiches/references/...
OUT_DIR = HERE / "textures"
OUT = OUT_DIR / "IMG_3362-wall.png"
META = OUT_DIR / "IMG_3362-wall.json"
LONG_SIDE = 4096


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not SRC.exists():
        raise SystemExit(f"missing source: {SRC}")
    with Image.open(SRC) as raw:
        exif = raw.getexif()
        orientation = int(exif.get(274, 1))
        icc = raw.info.get("icc_profile")
        im = ImageOps.exif_transpose(raw)
        im = im.convert("RGB")
        source_size = im.size
        srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
        if icc:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), srgb, outputMode="RGB")
        w, h = im.size
        long_side = max(w, h)
        if long_side != LONG_SIDE:
            scale = LONG_SIDE / long_side
            im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
        im.save(OUT, "PNG", icc_profile=srgb.tobytes())
    sha = hashlib.sha256(SRC.read_bytes()).hexdigest()
    meta = {
        "source": SRC_REL,
        "source_abs": str(SRC),
        "source_sha256": sha,
        "source_size": list(source_size),
        "size": list(im.size),
        "exif_orientation": orientation,
        "orientation_applied": orientation != 1,
        "orientation_note": f"EXIF orientation {orientation}" + (" (normal; transpose applied as a no-op)" if orientation == 1 else ""),
        "color_space": "sRGB",
        "notes": "EXIF orientation applied; whole photo treated as the sheet; no crop or sharpening; Display P3 -> sRGB; long side 4096 px, LANCZOS",
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} size={im.size} source_sha256={sha[:16]}... orientation={orientation}")


if __name__ == "__main__":
    main()
