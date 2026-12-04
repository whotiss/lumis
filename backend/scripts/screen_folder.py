"""Screen every photo in a folder with the same model and result rules as the server, on this computer.

Run from the backend folder:
    python scripts/screen_folder.py PATH/TO/FOLDER

One line per photo, most confident first: the band the app would show (High / Low), the confidence, the
condition, and the file. Uses:
  - pick sample photos for user testing (one that comes back High, one that comes back Low);
  - check the app: if a photo is High here but Low in the app, something between the phone and the server
    changes it. Photos are first shrunk to 1280 px and saved as JPEG (quality 90), as the app does when a
    photo is picked from the gallery, so the result should match the app's.
Photos never leave this computer. The Claude skin check is not run, and nothing is stored.
If the folder has one subfolder per condition (acne, eczema, psoriasis, scabies, tinea), each line also says
whether the condition matched the folder.
"""
import argparse
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import get_settings                    # noqa: E402
from app.ml.predictor import LumisPredictor            # noqa: E402

SHOWN_AS = {"high": "High", "moderate": "Low", "refer": "Inconclusive"}
PHOTO_TYPES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
APP_EDGE = 1280                                        # maxUploadEdge in app/lib/image_tools.dart


def like_the_app(data: bytes) -> bytes:
    """Shrink to at most 1280 px and save as JPEG quality 90, like the app's gallery picker."""
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    img.thumbnail((APP_EDGE, APP_EDGE), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=90)
    return out.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path, help="folder of photos (subfolders are included)")
    ap.add_argument("--original", action="store_true", help="use the files as they are, without the app's resize")
    args = ap.parse_args()
    if not args.folder.is_dir():
        print(f"{args.folder} is not a folder.")
        return 1

    files = sorted(f for f in args.folder.rglob("*") if f.suffix.lower() in PHOTO_TYPES)
    if not files:
        print(f"No photos found in {args.folder}.")
        return 1

    s = get_settings()
    print(f"Loading the model ({s.model_config_file}) ...")
    predictor = LumisPredictor.from_dir(s.model_dir, s.model_config_file, s.photo_check_file, threads=s.onnx_threads)
    classes = set(predictor.config.classes)

    rows = []
    for i, f in enumerate(files, 1):
        print(f"\r  screening {i}/{len(files)}", end="", flush=True)
        try:
            data = f.read_bytes()
            r = predictor.predict(data if args.original else like_the_app(data))
        except Exception as e:                          # unreadable file: say so and carry on
            print(f"\n  skipped {f.name}: {e}")
            continue
        rows.append((f, r))
    print()

    rows.sort(key=lambda t: -t[1].confidence)
    for f, r in rows:
        folder = f.parent.name.lower()
        match = ("  right" if r.condition == folder else f"  (folder: {folder})") if folder in classes else ""
        note = "" if r.status == "ok" else f"  [photo check: {r.status}]"
        print(f"{SHOWN_AS[r.band]:<13}{r.confidence:5.0%}  {r.condition:<10} {f.relative_to(args.folder)}{match}{note}")

    ok = [r for _, r in rows if r.status == "ok"]
    count = {b: sum(r.band == b for r in ok) for b in SHOWN_AS}
    print(f"\n{len(rows)} photos: {count['high']} High, {count['moderate']} Low, {count['refer']} Inconclusive, "
          f"{len(rows) - len(ok)} stopped by the photo check.")
    print(f"High means a confidence of at least {predictor.config.high_from:.0%}"
          + (" (scabies is never shown as High)." if predictor.config.cap_at_moderate else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
