"""Builds the README hero banner and the screen thumbnails from the app screenshots in docs/design/shots.

The result screen comes from the Figma redraw (docs/report/figures/fig_screens_2.png), which uses a placeholder
instead of a skin photo. No screenshot that contains a real skin photo is used.

Run from the repository root with Pillow installed:  python docs/readme/make_screens.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs/design/shots"
OUT = Path(__file__).parent / "screens"
FONTS = ROOT / "app/assets/fonts"

SCREENS = {  # output name: source
    "welcome": SHOTS / "report/01_welcome.png",
    "consent": SHOTS / "report/02_consent.png",
    "create_account": SHOTS / "v1.2/17_create_account.png",
    "check_email": SHOTS / "v1.2/19_check_your_email.png",
    "home": SHOTS / "report/04_home.png",
    "what_checking": SHOTS / "report/05_what_are_you_checking.png",
    "camera": SHOTS / "v1.2/21_camera_back_with_switch.png",
    "camera_front": SHOTS / "v1.2/22_camera_front.png",
    "questions": SHOTS / "report/07_questions.png",
    "analyzing": SHOTS / "report/08_analyzing.png",
    "result": "figma",
    "explanation": SHOTS / "report/10_result_explanation.png",
    "clinics": SHOTS / "report/11_clinics.png",
    "history": SHOTS / "report/12_history.png",
    "conditions": SHOTS / "report/13_conditions.png",
    "photo_check": SHOTS / "report/14_photo_check.png",
    "settings": SHOTS / "report/15_settings.png",
    "consent_notice": SHOTS / "report/16_consent_notice.png",
}
NIGHT = (15, 16, 34)
ORBIT = (52, 55, 106)


def load(src):
    if src == "figma":
        im = Image.open(ROOT / "docs/report/figures/fig_screens_2.png").convert("RGB")
        im = im.crop((56, 56, 562, 1088))  # first phone of Figure 10 (Result), inside its rounded frame
        return im.resize((1186, int(1186 * im.height / im.width)), Image.LANCZOS)
    im = Image.open(src).convert("RGB")
    if im.height < 2390:  # Settings is shorter: extend with the background color
        canvas = Image.new("RGB", (im.width, 2390), im.getpixel((10, im.height - 10)))
        canvas.paste(im, (0, 0))
        im = canvas
    return im


def phone(im, width, radius_ratio=0.085, ring=3):
    """Screenshot with rounded corners and a thin ring, on a transparent background."""
    h = int(width * im.height / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    r = int(width * radius_ratio)
    scale = 4
    mask = Image.new("L", (width * scale, h * scale), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width * scale - 1, h * scale - 1), r * scale, fill=255)
    mask = mask.resize((width, h), Image.LANCZOS)
    out = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    ring_layer = Image.new("RGBA", (width * scale, h * scale), (0, 0, 0, 0))
    ImageDraw.Draw(ring_layer).rounded_rectangle((0, 0, width * scale - 1, h * scale - 1), r * scale,
                                                 outline=ORBIT + (255,), width=ring * scale)
    out.alpha_composite(ring_layer.resize((width, h), Image.LANCZOS))
    return out


def thumbnails():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, src in SCREENS.items():
        im = load(src)
        if src == "figma":
            im = im.crop((0, 0, im.width, min(im.height, 2390)))
        phone(im, 360, ring=2).save(OUT / f"{name}.png", optimize=True)


def hero():
    W, H = 1760, 820
    bg = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(bg)
    for y in range(H):  # vertical night gradient
        t = y / H
        c = tuple(int(a + (b - a) * t) for a, b in zip((27, 29, 59), NIGHT))
        d.line([(0, y), (W, y)], fill=c)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((1000, 60, 1700, 760), fill=(127, 123, 255, 70))
    gd.ellipse((-200, 300, 500, 1000), fill=(127, 123, 255, 35))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    bg = bg.convert("RGBA")
    bg.alpha_composite(glow)

    # three phones on the right, middle one forward
    shots = [("home", 300, 1046, 150), ("result", 340, 1240, 95), ("clinics", 300, 1470, 150)]
    order = [0, 2, 1]
    for i in order:
        name, w, cx, top = shots[i]
        ph = phone(load(SCREENS[name]), w, ring=3)
        ph = ph.crop((0, 0, ph.width, min(ph.height, H - top + 40)))
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle((cx - w // 2 + 10, top + 30, cx + w // 2 + 10, top + ph.height + 30), 40,
                             fill=(0, 0, 0, 150))
        bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(28)))
        bg.alpha_composite(ph, (cx - w // 2, top))

    # icon and wordmark on the left
    icon = Image.open(ROOT / "docs/design/icon/icon_full.png").convert("RGBA").resize((132, 132), Image.LANCZOS)
    m = Image.new("L", icon.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 131, 131), 30, fill=255)
    icon.putalpha(m)
    bg.alpha_composite(icon, (110, 170))
    d = ImageDraw.Draw(bg)
    jost = ImageFont.truetype(str(FONTS / "Jost-300.ttf"), 132)
    inter = ImageFont.truetype(str(FONTS / "Inter-400.ttf"), 36)
    inter_s = ImageFont.truetype(str(FONTS / "Inter-500.ttf"), 25)
    d.text((270, 152), "Lumis", font=jost, fill=(243, 239, 230))
    d.text((112, 360), "A skin-screening aid for Malaysia.", font=inter, fill=(227, 225, 242))
    d.text((112, 410), "Take a photo, see which of five common", font=inter, fill=(166, 168, 198))
    d.text((112, 456), "conditions it looks most like, and find", font=inter, fill=(166, 168, 198))
    d.text((112, 502), "a dermatologist near you.", font=inter, fill=(166, 168, 198))
    chips = ["Flutter", "FastAPI", "MedSigLIP", "Claude Haiku 5.5", "Cloud Run"]
    x, y = 112, 590
    for c in chips:
        tw = d.textlength(c, font=inter_s)
        d.rounded_rectangle((x, y, x + tw + 36, y + 48), 24, fill=(36, 38, 78), outline=(51, 54, 106), width=2)
        d.text((x + 18, y + 9), c, font=inter_s, fill=(220, 218, 245))
        x += tw + 50
        if x > 820:
            x, y = 112, y + 62
    d.text((112, H - 64), "Screening aid, not a diagnosis. Only a doctor can diagnose a skin condition.",
           font=ImageFont.truetype(str(FONTS / "Inter-400.ttf"), 22), fill=(140, 142, 176))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), 36, fill=255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(bg, (0, 0), mask)
    out.save(OUT.parent / "hero.png", optimize=True)


if __name__ == "__main__":
    thumbnails()
    hero()
    print("written to", OUT.parent)
