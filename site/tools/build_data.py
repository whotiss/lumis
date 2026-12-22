"""Prepares everything the website reads: backgrounds, the code explorer and the report passages.

Run from the repository root with Pillow installed:

    python site/tools/build_data.py                      everything except the backgrounds
    python site/tools/build_data.py NIGHT DAY DUNES      also converts three background images

Only files tracked by Git go into the code explorer, so nothing private can end up on the site. The app's screens come from app_screens/ instead.
"""
import html
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"


def backgrounds(night, day, dunes):
    out = SITE / "assets/img"
    out.mkdir(parents=True, exist_ok=True)
    for name, src in (("night", night), ("day", day), ("dunes", dunes)):
        im = Image.open(src).convert("RGB")
        im.resize((2400, 1350), Image.LANCZOS).save(out / f"{name}.webp", quality=84, method=6)
        im.resize((1200, 675), Image.LANCZOS).save(out / f"{name}-small.webp", quality=80, method=6)


# ---------------------------------------------------------------- code explorer
SKIP = re.compile(r"\.(png|jpg|ico|ttf|npz|lock|jar|svg|docx|gs)$|\.gitkeep$|__init__\.py$|/colab_runs/.*ipynb$|"
                  r"timing_laptop\.json$|cleanup-policy\.json$|analysis_options")


def note_of(path, text):
    """The file's own first comment, as its description."""
    if path.endswith(".py"):
        m = re.search(r'"""(.+?)(?:"""|\n\s*\n)', text, re.S)
    elif path.endswith(".dart"):
        m = re.search(r"((?:^//.*\n)+)", text, re.M)
    elif path.endswith(".md"):
        m = re.search(r"^# (.+)", text, re.M)
    else:
        m = re.search(r"((?:^#.*\n)+)", text, re.M)
    if not m:
        return ""
    s = re.sub(r"\s+", " ", re.sub(r"^\s*(///?|#)\s?", "", m.group(1), flags=re.M)).strip()
    return s if len(s) < 330 else s[:330].rsplit(" ", 1)[0] + "..."


def notebook(text):
    parts, title = [], ""
    for c in json.loads(text)["cells"]:
        src = "".join(c["source"]).rstrip()
        if not src:
            continue
        if c["cell_type"] == "markdown":
            title = title or re.sub(r"[#*`]", "", src.split("\n")[0]).strip()
            src = "\n".join("# " + ln for ln in src.split("\n"))
        parts.append("# %% " + c["cell_type"] + "\n" + src)
    return "\n\n".join(parts) + "\n", title


def code():
    tracked = subprocess.run(["git", "ls-files", "app/lib", "app/test", "app/pubspec.yaml", "app/README.md", "codemagic.yaml",
                              "backend", "ml", "docs/release"], cwd=ROOT, capture_output=True, text=True,
                             encoding="utf-8", check=True).stdout.split("\n")
    groups = {"backend": {}, "app": {}, "ml": {}}
    for p in filter(None, tracked):
        if SKIP.search(p) or not (ROOT / p).exists():
            continue
        text = (ROOT / p).read_text(encoding="utf-8").replace("\r\n", "\n")
        if p.endswith(".ipynb"):
            text, note = notebook(text)
        else:
            note = note_of(p, text)
        g = "backend" if p.startswith("backend") else "ml" if p.startswith("ml") else "app"
        groups[g][p] = {"note": note, "text": text}
    for g, files in groups.items():
        (SITE / f"data/code-{g}.json").write_text(json.dumps(files, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(g, len(files), "files", sum(len(f["text"]) for f in files.values()) // 1024, "KB")


# ---------------------------------------------------------------- report passages, for the assistant
def passages():
    x = zipfile.ZipFile(ROOT / "docs/report/Lumis_CP2_Final_Report.docx").read("word/document.xml").decode("utf-8")
    x = re.sub(r"<w:del [^>]*>.*?</w:del>", "", x, flags=re.S)
    out, head, started, depth, row = [], None, False, 0, []

    def put(t):
        if head and started and len(t.split()) >= 8:
            words = t.split()
            sents, cur = re.split(r"(?<=[.!?]) (?=[A-Z])", t), ""
            if len(words) <= 130:
                out.append({"s": head[0], "h": head[1], "t": t})
                return
            for s in sents:
                if cur and len((cur + " " + s).split()) > 120:
                    out.append({"s": head[0], "h": head[1], "t": cur})
                    cur = ""
                cur = (cur + " " + s).strip()
            if cur:
                out.append({"s": head[0], "h": head[1], "t": cur})

    for m in re.finditer(r"<w:tbl>|</w:tbl>|<w:tr[ >]|</w:tr>|<w:p[ >].*?</w:p>", x, re.S):
        t = m.group(0)
        if t == "<w:tbl>":
            depth += 1
        elif t == "</w:tbl>":
            depth -= 1
        elif t == "</w:tr>":
            put(" | ".join(row))
            row = []
        elif not t.startswith("<w:tr"):
            style = re.search(r'<w:pStyle w:val="([^"]+)"', t)
            style = style.group(1) if style else ""
            text = html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", t))).strip()
            if not text or style.startswith("TOC") or "Caption" in style:
                continue
            if style.startswith("Heading"):
                h = re.match(r"([\d.]+)\s+(.+)", text)
                started = bool(h)                   # stops at References and the appendices
                head = (h.group(1), h.group(2)) if h else None
            elif depth:
                row.append(text)
            else:
                put(text)
    (SITE / "data/report.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("report passages", len(out))


if __name__ == "__main__":
    (SITE / "data").mkdir(exist_ok=True)
    if len(sys.argv) == 4:
        backgrounds(*sys.argv[1:])
    code()
    passages()
