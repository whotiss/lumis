"""Step 1 of 3 for the phone's screens: real answers from the real Lumis server and model, saved as JSON.

Runs the backend in this process with a throwaway database and image folder. Nothing goes online, no key is read and
Claude is not called: the description of photo A is the one the live server returned for it on 19 Dec 2026.

    backend/.venv/Scripts/python.exe site/tools/app_screens/make_fixtures.py OUT PHOTO_A PHOTO_B NOT_SKIN
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "backend"))
for name in list(os.environ):
    if name.upper() in {"ANTHROPIC_API_KEY", "DATABASE_URL", "IMAGE_BUCKET", "SMTP_HOST", "TURNSTILE_SECRET", "TURNSTILE_SITE_KEY"}:
        del os.environ[name]

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

from app.config import Settings  # noqa: E402
from app.consent import CONSENT_VERSION  # noqa: E402
from app.main import create_app  # noqa: E402
from app.ml.claude_check import ClaudeVerdict  # noqa: E402
from app.wording import disclaimer, photo_check_text  # noqa: E402

Settings.model_config["env_file"] = None
SEEN_A = ("In your photo, a forearm shows many small, scattered red spots over a light skin area. The spots are tiny, with "
          "blurry edges, and the patch looks faintly pink and slightly raised in places.")
SUNWAY = {"lat": 3.0672, "lon": 101.6035, "limit": 30}   # Sunway University, a public place


class RecordedClaude:
    """Gives back the recorded answer for photo A; for anything else Claude's part is skipped, as when it is offline."""
    model, skin_gate, change_gate, change_note = "recorded", False, False, False
    now = None

    def check(self, rgb, names):
        if self.now != "A":
            return ClaudeVerdict(ok=False, error="not recorded", model=self.model)
        return ClaudeVerdict(ok=True, skin_visible=True, seen=SEEN_A, fit={"eczema": "partly"}, model=self.model)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    photos = dict(zip(("A", "B", "none"), map(Path, sys.argv[2:5])))
    claude, data = RecordedClaude(), {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        settings = Settings(database_url=f"sqlite:///{Path(tmp, 'x.db').as_posix()}", image_dir=Path(tmp, "img"), jwt_secret="x" * 40,
                            contact_email="lumisapp@proton.me", claude_wait_seconds=60, rate_limits=False)
        with TestClient(create_app(settings, claude_checker=claude)) as c:
            r = c.post("/auth/register", json={
                "email": "aisyah.tan@example.com", "password": "correct horse battery", "accept_consent_version": CONSENT_VERSION,
                "confirm_adult": True, "consent_storage": True, "consent_location": True})
            r.raise_for_status()
            auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
            ids = {}
            for key, path in photos.items():
                im = Image.open(path).convert("RGB")
                if key == "none":                                      # a square of night sky: no skin in it
                    im = im.crop((im.width // 2 - im.height // 2, 0, im.width // 2 + im.height // 2, im.height))
                im.thumbnail((1280, 1280), Image.LANCZOS)
                im.save(out / f"photo_{key}.jpg", quality=90)          # as the app's gallery picker does
                claude.now = key
                r = c.post("/screenings", headers=auth, files={"image": ("p.jpg", (out / f"photo_{key}.jpg").read_bytes(), "image/jpeg")})
                print(key, r.status_code, json.dumps(r.json())[:260])
                if key == "none":
                    assert r.json()["detail"]["code"] == "no_skin"
                else:
                    ids[key] = r.json()["id"]
            # The camera keeps the square guide only (75% of the short side), so check that photo A cut that way agrees.
            im = Image.open(out / "photo_A.jpg")
            half = int(min(im.size) * 0.75 / 2)
            im.crop((im.width // 2 - half, im.height // 2 - half, im.width // 2 + half, im.height // 2 + half)).save(out / "photo_A_cut.jpg", quality=92)
            r = c.post("/screenings", headers=auth, files={"image": ("p.jpg", (out / "photo_A_cut.jpg").read_bytes(), "image/jpeg")})
            print("A, as the camera cuts it", r.status_code, r.json()["condition"], r.json()["band"], r.json()["confidence"])
            for lang in ("en", "ms", "zh"):
                h = {**auth, "Accept-Language": lang}
                get = lambda p: c.get(p, headers=h).json()             # noqa: E731
                data[lang] = {"me": get("/me"), "consent": c.get("/consent", params={"lang": lang}).json(), "conditions": get("/conditions"),
                              "clinics": get("/clinics"), "nearby": c.post("/clinics/nearby", json=SUNWAY, headers=h).json(),
                              "model": get("/model"), "problem": {"code": "no_skin", **photo_check_text("no_skin", lang), "disclaimer": disclaimer(lang)},
                              **{f"screening_{k}": get(f"/screenings/{i}") for k, i in ids.items()}}
    (out / "fixtures.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


main()
