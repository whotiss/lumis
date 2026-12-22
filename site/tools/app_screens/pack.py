"""Step 3 of 3: turns the rendered screens into the small files the website loads (site/assets/app).

    backend/.venv/Scripts/python.exe site/tools/app_screens/pack.py SHOTS
SHOTS also holds report_A_1.png and report_B_1.png: page 1 of the PDFs the app made in step 2, saved as pictures.
"""
import hashlib
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

SHOTS, OUT = Path(sys.argv[1]), Path(__file__).resolve().parents[2] / "assets/app"
LOOKS = [f"{la}_{th}" for la in ("en", "ms", "zh") for th in ("dark", "light")]
THUMBS = ["welcome", "login", "consent", "create_account", "check_email", "home", "start", "nothing_visible", "camera", "camera_front", "review_A_cam",
          "questions", "analyzing_2", "result_A", "result_B", "problem", "clinics", "map", "history_AB", "conditions", "condition_eczema", "settings"]
UNUSED = {"theme_light", "theme_dark"}                    # the settings pictures already show these


def save(im, path, width=None, q=86):
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(path, "WEBP", quality=q, method=4)


def content_end(png):
    """The last row that isn't plain background (the renderer leaves room below the result pages)."""
    im = Image.open(png).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((6, im.height - 4)))
    return ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()[3]


def convert(job):
    im = Image.open(job[0]).convert("RGB")
    save(im.crop((0, 0, im.width, job[2])) if job[2] else im, job[1])


def main():
    if OUT.exists():
        shutil.rmtree(OUT)                                # only ever holds what this script writes
    seen, book, jobs = {}, {}, []
    for look in LOOKS:
        d, m = SHOTS / look, {"screens": {}, "patches": {}}
        for f in sorted(d.glob("screens_*.json")):
            part = json.loads(f.read_text(encoding="utf-8"))
            m["screens"] |= part["screens"]
            m["patches"] |= {k: v for k, v in part["patches"].items() if k not in UNUSED}
        assert len(m["screens"]) > 40 and len(m["patches"]) > 25, f"{look} is incomplete"
        for name, e in [*m["screens"].items(), *m["patches"].items()]:
            png = d / f"{name}.png"
            h, crop = hashlib.md5(png.read_bytes()).hexdigest(), None
            if name.startswith("clinics"):                # very long lists end after a whole card
                ends = [t[1] + t[3] + 48 for t in e["taps"] if t[4].startswith("out:")]
                if e["h"] >= 7000:
                    crop = max(y for y in ends if y <= e["h"] - 10) + 4
                    e["h"] = crop + 70
                    e["taps"] = [t for t in e["taps"] if t[1] + t[3] < crop]
            if name.startswith("result_"):
                e["h"] = crop = max(2559, content_end(png) + 180)
            if name == "clinics_az":                      # the full map picture shows a location, so not from here
                e["taps"] = [t for t in e["taps"] if t[4] != "map"]
            if (h, name) in seen:                         # the camera is dark in both themes
                e["src"] = seen[h, name]
                continue
            seen[h, name] = look
            jobs.append((png, OUT / look / f"{name}.webp", crop))
        book[look] = m

    with ProcessPoolExecutor(6) as pool:
        list(pool.map(convert, jobs, chunksize=8))
    for n in THUMBS:
        im = Image.open(SHOTS / "en_dark" / f"{n}.png")
        save(im.crop((0, 0, 1186, 2559)), OUT / "thumbs" / f"{n.replace('analyzing_2', 'analyzing').replace('history_AB', 'history')}.webp", 392, 82)
    for k in "AB":
        page = Image.open(SHOTS / f"report_{k}_1.png")
        save(page, OUT / f"report_{k}.webp", 1500, 88)
        top = Image.new("RGB", (page.width, round(page.width * 2559 / 1186)), "#D5D5DE")
        top.paste(page.convert("RGB"), (0, (top.height - page.height) // 2))
        if k == "A":
            save(top, OUT / "thumbs/pdf_A.webp", 392, 82)
    for k in ("A", "B", "none"):
        save(Image.open(SHOTS / f"photo_{k}.jpg"), OUT / f"photo_{k}.webp", 500, 85)
    (OUT / "screens.json").write_text(json.dumps(book, separators=(",", ":")), encoding="utf-8")
    files = [f for f in OUT.rglob("*") if f.is_file()]
    print(len(files), "files,", round(sum(f.stat().st_size for f in files) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
