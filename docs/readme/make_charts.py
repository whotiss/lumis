"""Draws the charts used in the top-level README, in a light and a dark version.

Every number below is copied from the CP2 report (Chapters 3 and 6) or from the saved outputs of the
notebooks in ml/colab_runs (08_final_test, 19_final_v3). Nothing is simulated.

Run from the repository root:  python docs/readme/make_charts.py
Output: docs/readme/charts/<name>-light.svg and <name>-dark.svg
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).parent / "charts"
FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES = {
    "light": dict(
        bg="#FFFFFF", border="#E6E1D6", ink="#1C1B3A", muted="#5E5C7A", grid="#EEEAE1", axis="#D9D3C6",
        v1="#00A88A", claude="#E0772F", v3="#4C46D1",
        m1="#4C46D1", m2="#A9A6F2",
        band=["#3F39C7", "#8A86E6", "#CFCCF6"], band_text=["#FFFFFF", "#FFFFFF", "#1C1B3A"],
        tone=["#EBCDAE", "#B98A60", "#6B4429", "#D9D7E0"], tone_text=["#1C1B3A", "#1C1B3A", "#FFFFFF", "#1C1B3A"],
        cond=["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"],
        cond_text=["#FFFFFF", "#1C1B3A", "#1C1B3A", "#1C1B3A", "#1C1B3A"],
        ok="#0aac23",
    ),
    "dark": dict(
        bg="#16182F", border="#262948", ink="#F3EFE6", muted="#A6A8C6", grid="#23264A", axis="#34376A",
        v1="#00A888", claude="#E76624", v3="#8F8AF5",
        m1="#B9B5FF", m2="#5C58B8",
        band=["#B9B5FF", "#6F6AD9", "#3A3780"], band_text=["#0F1022", "#FFFFFF", "#FFFFFF"],
        tone=["#E3C3A2", "#A87A52", "#6B4429", "#4A4C6A"], tone_text=["#0F1022", "#0F1022", "#FFFFFF", "#FFFFFF"],
        cond=["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b"],
        cond_text=["#FFFFFF", "#0F1022", "#0F1022", "#0F1022", "#FFFFFF"],
        ok="#0aac23",
    ),
}

W = 880  # width of every chart


def tw(text, size):
    """Rough rendered width of a text string (sans serif)."""
    return len(str(text)) * size * 0.56


class Svg:
    def __init__(self, t, height, title, subtitle=None):
        self.t, self.h, self.parts = t, height, []
        self.rect(0.5, 0.5, W - 1, height - 1, t["bg"], rx=14, stroke=t["border"])
        self.text(28, 40, title, 19, t["ink"], weight=600)
        if subtitle:
            self.text(28, 64, subtitle, 13.5, t["muted"])

    def text(self, x, y, s, size=13, fill=None, anchor="start", weight=400, italic=False):
        fill = fill or self.t["ink"]
        st = ' font-style="italic"' if italic else ""
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{st}>{escape(str(s))}</text>')

    def rect(self, x, y, w, h, fill, rx=0, stroke=None, opacity=None):
        s = f' stroke="{stroke}"' if stroke else ""
        o = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w,0):.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{s}{o}/>')

    def bar_h(self, x, y, w, h, fill):
        """Horizontal bar: square at the baseline (left), 4px rounded data end (right)."""
        r = min(4, w / 2, h / 2)
        if w <= 0:
            return
        self.parts.append(
            f'<path d="M{x:.1f},{y:.1f} h{w-r:.1f} a{r},{r} 0 0 1 {r},{r} v{h-2*r:.1f} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w-r:.1f} z" fill="{fill}"/>')

    def bar_v(self, x, base, w, h, fill):
        """Vertical column: square at the baseline, 4px rounded top."""
        r = min(4, w / 2, h / 2)
        if h <= 0:
            return
        self.parts.append(
            f'<path d="M{x:.1f},{base:.1f} v-{h-r:.1f} a{r},{r} 0 0 1 {r},-{r} h{w-2*r:.1f} '
            f'a{r},{r} 0 0 1 {r},{r} v{h-r:.1f} z" fill="{fill}"/>')

    def line(self, x1, y1, x2, y2, stroke, width=1, dash=None, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
                          f'stroke-width="{width}" stroke-linecap="{cap}"{d}/>')

    def dot(self, x, y, r, fill, ring=True, hollow=False):
        ring_s = f' stroke="{self.t["bg"]}" stroke-width="2"' if ring and not hollow else ""
        if hollow:
            self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{self.t["bg"]}" stroke="{fill}" stroke-width="2.5"/>')
        else:
            self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{ring_s}/>')

    def legend(self, x, y, items, size=12.5):
        """items: list of (label, color, kind) kind in square|dot|hollow."""
        for label, color, kind in items:
            if kind == "dot":
                self.dot(x + 6, y - 4, 5.5, color, ring=False)
            elif kind == "hollow":
                self.dot(x + 6, y - 4, 5, color, hollow=True)
            else:
                self.rect(x, y - 10, 12, 12, color, rx=3)
            self.text(x + 18, y, label, size, self.t["muted"])
            x += 18 + tw(label, size) + 22
        return x

    def save(self, name, mode):
        body = "\n".join(self.parts)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
               f'font-family="{FONT}">\n{body}\n</svg>\n')
        (OUT / f"{name}-{mode}.svg").write_text(svg, encoding="utf-8")


def pct(v, d=1):
    return f"{v:.{d}f}%"


# ---------------------------------------------------------------- 1. data pipeline (DermNet and SCIN)
def chart_data(t, mode):
    rows_d = [
        ("DermNet, all 23 categories", 19500, "about 19,500"),
        ("In the five Lumis categories", 7229, "7,229"),
        ("After unreadable, tiny and duplicate images", 6657, "6,657"),
        ("After 165 non-skin images (split v2)", 6492, "6,492"),
        ("Test split, checked by hand", 972, "972"),
    ]
    rows_s = [
        ("SCIN, all contributed images", 10408, "10,408"),
        ("Photos in the 603 labeled cases", 1268, "1,268"),
        ("Held-out test photos (121 cases)", None, "121 cases"),
    ]
    h = 470
    s = Svg(t, h, "From raw images to the datasets Lumis was trained and tested on",
            "Each bar is a number of images. DermNet = clinical atlas photos; SCIN = phone photos taken by the people themselves.")
    lx, bx, bw = 28, 330, 440
    y = 104
    s.text(lx, y, "DERMNET (clinical)", 11.5, t["muted"], weight=600)
    y += 14
    for label, v, shown in rows_d:
        w = bw * v / 19500
        s.text(lx, y + 15, label, 13, t["ink"])
        s.bar_h(bx, y, w, 20, t["m1"])
        s.text(bx + w + 8, y + 15, shown, 13, t["ink"], weight=600)
        y += 32
    y += 22
    s.text(lx, y, "SCIN (phone photos)", 11.5, t["muted"], weight=600)
    y += 14
    for label, v, shown in rows_s:
        s.text(lx, y + 15, label, 13, t["ink"])
        if v:
            w = bw * v / 19500
            s.bar_h(bx, y, w, 20, t["m1"])
            s.text(bx + w + 8, y + 15, shown, 13, t["ink"], weight=600)
        else:
            s.text(bx, y + 15, "121 cases, about 1 in 5 of the labeled cases, never seen until the final test", 13, t["ink"], weight=600)
        y += 32
    s.line(bx, 112, bx, y - 6, t["axis"], 1)
    s.text(lx, h - 22, "Bars share one scale (images). DermNet cleaning: notebooks 02 and 06. SCIN case split: notebook 11; "
           "221 extra lower-agreement cases were used for training only.", 11.5, t["muted"])
    s.save("data_pipeline", mode)


# ---------------------------------------------------------------- 2. classes in each dataset
def chart_classes(t, mode):
    names = ["Eczema", "Psoriasis", "Tinea (fungal)", "Acne", "Scabies"]
    derm = [1998, 1677, 1472, 855, 490]
    scin_cases = [385, 66, 93, 51, 8]
    h = 330
    s = Svg(t, h, "The five conditions in each dataset",
            "Images per condition in DermNet split v2, and labeled cases per condition in SCIN. Each panel has its own scale.")
    panels = [("DermNet images (6,492)", derm, 2000, 28), ("SCIN cases (603)", scin_cases, 400, 470)]
    for title, vals, mx, x0 in panels:
        s.text(x0, 104, title.upper(), 11.5, t["muted"], weight=600)
        bx, bw = x0 + 118, 200
        for i, (n, v) in enumerate(zip(names, vals)):
            y = 120 + i * 36
            s.text(x0, y + 15, n, 13, t["ink"])
            w = bw * v / mx
            s.bar_h(bx, y, w, 20, t["m1"])
            share = v / sum(vals) * 100
            s.text(bx + w + 8, y + 15, f"{v:,}  ({share:.0f}%)", 12.5, t["ink"], weight=600)
        s.line(bx, 114, bx, 120 + 5 * 36 - 10, t["axis"])
    s.text(28, h - 22, "Eczema dominates SCIN (64% of cases), so every SCIN result is reported with average sensitivity "
           "across the five conditions, not accuracy alone.", 11.5, t["muted"])
    s.save("classes", mode)


# ---------------------------------------------------------------- 3. case mix: training vs Malaysia
def chart_case_mix(t, mode):
    names = ["Eczema", "Psoriasis", "Tinea", "Acne", "Scabies"]
    derm = [1998, 1677, 1472, 855, 490]
    derm_share = [v / sum(derm) * 100 for v in derm]
    my = [55, 14, 12, 14, 5]
    h = 300
    s = Svg(t, h, "What the model saw vs what a Malaysian clinic sees",
            "Share of each condition. Malaysian mix: Hospital Kuala Lumpur dermatology clinic, 2008 to 2014 (Heah et al., 2017).")
    bx, bw = 250, 600
    for row, (label, sub, shares) in enumerate([("DermNet images", "split v2, 6,492 images", derm_share),
                                                ("Malaysian case mix", "about 58,000 patients", my)]):
        y = 112 + row * 70
        s.text(28, y + 13, label, 14, t["ink"], weight=600)
        s.text(28, y + 31, sub, 12, t["muted"])
        x = bx
        for i, v in enumerate(shares):
            w = bw * v / 100
            s.rect(x, y, w - 2, 28, t["cond"][i], rx=4)
            lab = f"{v:.0f}%"
            if tw(lab, 12.5) + 12 < w:
                s.text(x + 8, y + 19, lab, 12.5, t["cond_text"][i], weight=600)
            x += w
    s.legend(bx, 270 - 32, [(n, t["cond"][i], "square") for i, n in enumerate(names)])
    s.text(28, h - 22, "Scabies is not reported in the HKL study; 5% was assumed and checked at 2% and 8%. "
           "The mix was used as an independent check on the prior adjustment.", 11.5, t["muted"])
    s.save("case_mix", mode)


# ---------------------------------------------------------------- 4. skin tone composition
def chart_skin_tone(t, mode):
    groups = ["Types I to II", "III to IV", "V to VI", "Not judged"]
    rows = [("DermNet test images", "972 images, labeled by hand", [857, 84, 17, 14]),
            ("SCIN test cases", "121 cases, dermatologists' estimates", [43, 54, 16, 8])]
    h = 300
    s = Svg(t, h, "Skin types in the two test sets",
            "Fitzpatrick groups. DermNet is mostly light skin; the SCIN test set has more medium and darker skin.")
    bx, bw = 290, 560
    for r, (label, sub, vals) in enumerate(rows):
        y = 112 + r * 70
        s.text(28, y + 13, label, 14, t["ink"], weight=600)
        s.text(28, y + 31, sub, 12, t["muted"])
        x = bx
        tot = sum(vals)
        for i, v in enumerate(vals):
            w = bw * v / tot
            s.rect(x, y, w - 2, 28, t["tone"][i], rx=4)
            lab = f"{v / tot * 100:.0f}%"
            if tw(lab, 12.5) + 12 < w:
                s.text(x + 8, y + 19, lab, 12.5, t["tone_text"][i], weight=600)
            x += w
    s.legend(bx, 270 - 32, [(g, t["tone"][i], "square") for i, g in enumerate(groups)])
    s.text(28, h - 22, "Manual DermNet labels lean lighter than dermatologists' (44 of 46 disagreements), "
           "so the 88% light share is likely too high.", 11.5, t["muted"])
    s.save("skin_tone", mode)


# ---------------------------------------------------------------- 5. the domain gap (model v1)
def chart_domain_gap(t, mode):
    rows = [("Accuracy", 65.5, 37.7), ("Average sensitivity", 66.1, 37.2), ("Results rated High", 32.3, 7.0)]
    h = 290
    s = Svg(t, h, "The first model lost almost half its accuracy on phone photos",
            "Model v1 (EfficientNet-B0, DermNet only): 972 DermNet test images vs 517 SCIN phone-photo cases.")
    s.legend(28, 100, [("DermNet clinical photos", t["v1"], "hollow"), ("SCIN phone photos", t["v1"], "dot")])
    bx, bw = 230, 600
    for i in range(0, 101, 20):
        x = bx + bw * i / 100
        s.line(x, 118, x, 230, t["grid"])
        s.text(x, 248, f"{i}%", 11.5, t["muted"], anchor="middle")
    for r, (label, a, b) in enumerate(rows):
        y = 140 + r * 36
        s.text(28, y + 5, label, 13.5, t["ink"])
        xa, xb = bx + bw * a / 100, bx + bw * b / 100
        s.line(xb, y, xa, y, t["axis"], 3)
        s.dot(xa, y, 6, t["v1"], hollow=True)
        s.dot(xb, y, 6.5, t["v1"])
        s.text(xa + 12, y + 5, pct(a), 12.5, t["muted"])
        s.text(xb - 12, y + 5, pct(b), 12.5, t["ink"], anchor="end", weight=600)
    s.text(28, h - 18, "Cropping phone photos to the center square did not help (36.9%). This finding set the direction "
           "for the rest of the build.", 11.5, t["muted"])
    s.save("domain_gap", mode)


# ---------------------------------------------------------------- 6. model v2 learned a shortcut
def chart_v2(t, mode):
    rows = [("Always answer eczema", "baseline", 63.6, 20.0, "0 of 19"),
            ("Model v1", "kept", 37.2, 46.7, "6 of 19"),
            ("Model v2", "rejected", 64.5, 35.6, "3 of 19"),
            ("Model v2b", "rejected", 52.9, 35.0, "2 of 19")]
    h = 360
    s = Svg(t, h, "Why model v2 was rejected despite higher accuracy",
            "121 SCIN validation cases. v2 learned that 'looks like a phone photo' means eczema.")
    s.legend(28, 100, [("Accuracy", t["m1"], "square"), ("Average sensitivity", t["m2"], "square")])
    bx, bw = 250, 470
    s.text(W - 28, 100, "TINEA CAUGHT", 11.5, t["muted"], anchor="end", weight=600)
    for r, (name, dec, acc, sens, tinea) in enumerate(rows):
        y = 124 + r * 52
        s.text(28, y + 14, name, 13.5, t["ink"], weight=600)
        s.text(28, y + 32, dec, 12, t["muted"])
        for k, (v, c) in enumerate([(acc, t["m1"]), (sens, t["m2"])]):
            yy = y + k * 20
            w = bw * v / 100
            s.bar_h(bx, yy, w, 16, c)
            s.text(bx + w + 8, yy + 12.5, pct(v), 12, t["ink"])
        s.text(W - 28, y + 22, tinea, 13, t["ink"], anchor="end", weight=600)
    s.line(bx, 118, bx, 124 + 4 * 52 - 8, t["axis"])
    s.text(28, h - 22, "Tinea mistaken for eczema is the harmful direction: steroid creams for eczema can make a fungal "
           "infection worse. Rule: sensitivity first.", 11.5, t["muted"])
    s.save("v2_shortcut", mode)


# ---------------------------------------------------------------- 7. grouped columns helper
def grouped_columns(s, t, groups, series, top, base, x0, x1, label_series=None, ymax=100):
    """groups: list of (label, sublabel); series: list of (name, color, values or None per group)."""
    for i in range(0, ymax + 1, 20):
        y = base - (base - top) * i / ymax
        s.line(x0, y, x1, y, t["grid"])
        s.text(x0 - 8, y + 4, f"{i}%", 11.5, t["muted"], anchor="end")
    gw = (x1 - x0) / len(groups)
    n = len(series)
    bwid = min(24, (gw - 26) / n)
    for g, (gl, gs) in enumerate(groups):
        cx = x0 + gw * g + gw / 2
        start = cx - (n * bwid + (n - 1) * 2) / 2
        for k, (name, color, vals) in enumerate(series):
            v = vals[g]
            if v is None:
                continue
            hgt = (base - top) * v / ymax
            bx = start + k * (bwid + 2)
            s.bar_v(bx, base, bwid, hgt, color)
            if label_series is not None and k == label_series:
                s.text(bx + bwid / 2, base - hgt - 7, f"{v:.0f}", 11.5, t["ink"], anchor="middle", weight=600)
        s.text(cx, base + 20, gl, 12.5, t["ink"], anchor="middle", weight=600)
        if gs:
            s.text(cx, base + 37, gs, 11.5, t["muted"], anchor="middle")
    s.line(x0, base, x1, base, t["axis"])


# ---------------------------------------------------------------- 8. foundation model comparison (CV)
def chart_foundation(t, mode):
    groups = [("Accuracy", ""), ("Avg sensitivity", ""), ("Acne", ""), ("Eczema", ""), ("Psoriasis", ""),
              ("Tinea", ""), ("Scabies", "of 6 cases")]
    v1 = [37.1, 34.5, 39, 40, 28, 32, 2 / 6 * 100]
    cl = [60.2, 55.0, 78, 67, 45, 35, 3 / 6 * 100]
    ms = [76.1, 67.0, 88, 79, 70, 65, 2 / 6 * 100]
    h = 400
    s = Svg(t, h, "Choosing the final model: five-fold cross-validation on 482 phone-photo cases",
            "Sensitivity per condition. Numbers on the columns are MedSigLIP + classifier, the model that became v3.")
    s.legend(28, 100, [("Model v1 (EfficientNet-B0)", t["v1"], "square"), ("Claude Haiku 5.5 asked directly", t["claude"], "square"),
                       ("MedSigLIP + classifier", t["v3"], "square")])
    grouped_columns(s, t, groups, [("v1", t["v1"], v1), ("Claude", t["claude"], cl), ("MedSigLIP", t["v3"], ms)],
                    top=128, base=330, x0=70, x1=W - 28, label_series=2)
    s.text(28, h - 18, "Rule fixed in advance: replace v1 only if average sensitivity and macro F1 are higher, tinea and "
           "accuracy not lower, DermNet accuracy down at most 3 points. Passed.", 11.5, t["muted"])
    s.save("foundation_cv", mode)


# ---------------------------------------------------------------- 9. add-on round (forest plot)
def chart_addons(t, mode):
    rows = [("A. Wider regularization range", 3.9, (-1.0, 12.3)),
            ("B. Average all photos of a case", -2.4, None),
            ("C. Small neural-network head", -1.1, None),
            ("D. Intake answers as inputs", -0.7, (-2.7, 1.0)),
            ("E. Claude's pick, combined by Bayes' rule", -3.3, (-6.5, -0.1))]
    h = 340
    s = Svg(t, h, "Add-ons tested on top of MedSigLIP: none adopted",
            "Change in average sensitivity, points, with paired-bootstrap 95% interval where reported.")
    bx, bw, lo, hi = 360, 480, -8, 14
    X = lambda v: bx + bw * (v - lo) / (hi - lo)
    for v in range(-8, 15, 2):
        s.line(X(v), 104, X(v), 270, t["grid"])
        s.text(X(v), 288, f"{v:+d}" if v else "0", 11.5, t["muted"], anchor="middle")
    s.line(X(0), 98, X(0), 272, t["muted"], 1.5, dash="6 4")
    s.text(X(0) + 6, 100, "no change", 11.5, t["muted"])
    for r, (name, v, ci) in enumerate(rows):
        y = 124 + r * 34
        s.text(28, y + 5, name, 13, t["ink"])
        if ci:
            s.line(X(ci[0]), y, X(ci[1]), y, t["m1"], 2)
            for e in ci:
                s.line(X(e), y - 5, X(e), y + 5, t["m1"], 2)
        s.dot(X(v), y, 5.5, t["m1"])
        if ci:
            s.text(X(v), y - 10, f"{v:+.1f}", 12, t["ink"], anchor="middle", weight=600)
        else:
            s.text(X(v) - 12, y + 5, f"{v:+.1f}", 12, t["ink"], anchor="end", weight=600)
    s.text(28, h - 18, "Adopt only if the whole interval is above zero, tinea is not lower and no scabies case is lost. "
           "Adding Claude's own pick made the model worse.", 11.5, t["muted"])
    s.save("addons", mode)


# ---------------------------------------------------------------- 10. the one-time final test
def chart_final(t, mode):
    groups = [("Accuracy", "121 cases"), ("Avg sensitivity", ""), ("Acne", "10 cases"), ("Eczema", "77"),
              ("Psoriasis", "13"), ("Tinea", "19"), ("Scabies", "2")]
    v1 = [45.5, 48.5, 60.0, 44.2, 46.2, 42.1, 50.0]
    cl = [55.4, 64.5, 90.0, 57.1, 38.5, 36.8, 100.0]
    v3 = [69.4, 65.7, 90.0, 71.4, 53.8, 63.2, 50.0]
    h = 410
    s = Svg(t, h, "The one-time test: 121 phone-photo cases no model had seen",
            "SCIN test split, opened once after model v3 was frozen. Numbers on the columns are model v3.")
    s.legend(28, 100, [("Model v1", t["v1"], "square"), ("Claude Haiku 5.5 asked directly", t["claude"], "square"),
                       ("Model v3 (live)", t["v3"], "square")])
    grouped_columns(s, t, groups, [("v1", t["v1"], v1), ("Claude", t["claude"], cl), ("v3", t["v3"], v3)],
                    top=128, base=330, x0=70, x1=W - 28, label_series=2)
    s.text(28, h - 18, "v3 minus v1, 95% interval: accuracy +13.2 to +34.7 points, average sensitivity +4.4 to +30.8. "
           "Scabies has 2 test cases: one case is 50 points.", 11.5, t["muted"])
    s.save("final_test", mode)


# ---------------------------------------------------------------- 11. confidence bands
def chart_bands(t, mode):
    rows = [("Model v1 on DermNet", "972 test images",
             [("High", 32.3, 89.2), ("Moderate", 36.5, 64.5), ("Inconclusive", 31.2, 42.2)]),
            ("Model v3 on phone photos", "121 SCIN test cases",
             [("High", 67.8, 87.8), ("Low", 32.2, 30.8)])]
    h = 330
    s = Svg(t, h, "Confidence bands: how often each band is right",
            "Bar width = share of photos in the band. Below each block: how often the named condition was right.")
    bx, bw = 270, 580
    for r, (label, sub, bands) in enumerate(rows):
        y = 110 + r * 96
        s.text(28, y + 13, label, 14, t["ink"], weight=600)
        s.text(28, y + 31, sub, 12, t["muted"])
        x = bx
        for i, (bn, share, acc) in enumerate(bands):
            w = bw * share / 100
            ci = 0 if bn == "High" else (1 if bn in ("Moderate", "Low") else 2)
            s.rect(x, y, w - 2, 28, t["band"][ci], rx=4)
            s.text(x + 8, y + 19, f"{bn} · {share:.0f}%", 12.5, t["band_text"][ci], weight=600)
            note = f"{acc:.0f}% right" + (" if answered" if bn == "Inconclusive" else "")
            s.text(x + 8, y + 48, note, 12.5, t["ink"], weight=600)
            x += w
    s.text(28, h - 40, "v1: temperature scaling cut calibration error (ECE) from 0.065 to 0.031. v3: the middle band is right only "
           "31% of the time, so it is", 11.5, t["muted"])
    s.text(28, h - 22, "labeled \"Low confidence: possibly X, but Lumis isn't sure\" and sends the user to a doctor. "
           "Scabies is never shown as High.", 11.5, t["muted"])
    s.save("bands", mode)


# ---------------------------------------------------------------- 12. skin type v1 -> v3
def chart_skin_type(t, mode):
    rows = [("Types I to II", "43 cases", 58.1, 67.4), ("Types III to IV", "54 cases", 42.6, 79.6),
            ("Types V to VI", "16 cases", 31.2, 56.2)]
    h = 300
    s = Svg(t, h, "Accuracy by skin type: the biggest gains are where Malaysia needs them",
            "SCIN test cases, dermatologists' skin-type estimates. Model v1 to model v3.")
    s.legend(28, 100, [("Model v1", t["v1"], "dot"), ("Model v3", t["v3"], "dot")])
    bx, bw = 230, 600
    for i in range(0, 101, 20):
        x = bx + bw * i / 100
        s.line(x, 118, x, 232, t["grid"])
        s.text(x, 250, f"{i}%", 11.5, t["muted"], anchor="middle")
    for r, (label, n, a, b) in enumerate(rows):
        y = 140 + r * 38
        s.text(28, y + 1, label, 13.5, t["ink"], weight=600)
        s.text(28, y + 17, n, 11.5, t["muted"])
        xa, xb = bx + bw * a / 100, bx + bw * b / 100
        s.line(xa, y + 4, xb, y + 4, t["axis"], 3)
        s.dot(xa, y + 4, 6.5, t["v1"])
        s.dot(xb, y + 4, 6.5, t["v3"])
        s.text(xa - 12, y + 9, pct(a), 12.5, t["muted"], anchor="end")
        s.text(xb + 12, y + 9, pct(b), 12.5, t["ink"], weight=600)
    s.text(28, h - 20, "16 cases in the darkest group: the direction is clear, the size is not.", 11.5, t["muted"])
    s.save("skin_type", mode)


# ---------------------------------------------------------------- 13. response time
def chart_latency(t, mode):
    h = 330
    s = Svg(t, h, "One screening on the server: the model and Claude run side by side",
            "Seconds from upload. Cloud Run, 8 vCPU, Singapore. Reported medians and ranges, not one run.")
    bx, bw, mx = 250, 590, 6
    X = lambda v: bx + bw * v / mx
    for v in range(0, 7):
        s.line(X(v), 100, X(v), 250, t["grid"])
        s.text(X(v), 268, f"{v} s", 11.5, t["muted"], anchor="middle")
    lanes = [("Photo check", "skin pixels, energy score"), ("Lumis model v3", "typically 2.5 to 4.2 s"),
             ("Claude Haiku 5.5", "skin gate + description")]
    for r, (a, b) in enumerate(lanes):
        y = 116 + r * 44
        s.text(28, y + 8, a, 13.5, t["ink"], weight=600)
        s.text(28, y + 25, b, 11.5, t["muted"])
    s.bar_h(X(0), 116, 4, 22, t["m1"])
    s.text(X(0) + 12, 131, "milliseconds", 12, t["ink"])
    # model: typical 2.5-4.2 s
    s.bar_h(X(0), 160, X(2.5) - X(0), 22, t["m1"])
    s.rect(X(2.5), 160, X(4.2) - X(2.5), 22, t["m1"], rx=4, opacity=0.35)
    # claude: median 1.93, p90 2.13
    s.bar_h(X(0), 204, X(1.93) - X(0), 22, t["m2"])
    s.line(X(1.93), 215, X(2.13), 215, t["muted"], 1.5)
    s.line(X(2.13), 209, X(2.13), 221, t["muted"], 1.5)
    s.text(X(2.13) + 8, 219, "median 1.93 s (90th pct 2.13 s)", 12, t["ink"], weight=600)
    s.line(X(4.5), 100, X(4.5), 250, t["muted"], 1.5, dash="6 4")
    s.text(X(4.5) - 6, 96, "Claude cut-off 4.5 s", 11.5, t["muted"], anchor="end")
    s.line(X(5), 100, X(5), 250, t["muted"], 1.5, dash="6 4")
    s.text(X(5) + 6, 96, "Target 5 s", 11.5, t["muted"])
    s.text(28, h - 40, "Whole screening: median 4.10 s on the server (5 runs, 4.02 to 5.13 s); median 3.88 s on an iPhone over "
           "mobile data, timed by hand.", 11.5, t["muted"])
    s.text(28, h - 22, "Claude finished before the model in every measured run, so the explanation adds no waiting time. "
           "First request after idle: up to about a minute.", 11.5, t["muted"])
    s.save("latency", mode)


# ---------------------------------------------------------------- 14. usability study
def chart_usability(t, mode):
    h = 470
    s = Svg(t, h, "Usability study: 21 participants, 20 December 2026",
            "In person, one iPhone running v1.2, live server, two supplied sample photos. Every response matched to the server log.")
    # SUS bullet
    s.text(28, 106, "SYSTEM USABILITY SCALE", 11.5, t["muted"], weight=600)
    bx, bw = 250, 590
    X = lambda v: bx + bw * v / 100
    s.rect(X(0), 118, bw, 26, t["grid"], rx=4)
    s.rect(X(87.5), 118, X(97.5) - X(87.5), 26, t["m2"], rx=4)
    s.line(X(91.8), 112, X(91.8), 150, t["m1"], 3)
    s.line(X(68), 112, X(68), 150, t["muted"], 1.5, dash="6 4")
    s.text(X(68) - 6, 166, "benchmark 68", 11.5, t["muted"], anchor="end")
    s.text(X(91.8), 166, "mean 91.8", 12.5, t["ink"], anchor="middle", weight=600)
    s.text(28, 130, "Score out of 100", 13, t["ink"])
    s.text(28, 147, "range 87.5 to 97.5", 11.5, t["muted"])
    for v in (0, 25, 50, 75, 100):
        s.text(X(v), 184, str(v), 11, t["muted"], anchor="middle")
    # tasks
    s.text(28, 222, "TASKS (OUT OF 21)", 11.5, t["muted"], weight=600)
    tasks = [("Task 1: screen sample photo A", 21), ("Task 2: screen sample photo B", 21),
             ("Explained Low confidence by the rule", 14), ("Would see a doctor after Low", 20),
             ("Task 3: found a nearby clinic", 21)]
    for i, (name, v) in enumerate(tasks):
        y = 236 + i * 28
        s.text(28, y + 13, name, 12.5, t["ink"])
        w = (bw - 60) * v / 21
        s.bar_h(bx + 0, y, w, 16, t["m1"] if v == 21 else t["m2"])
        s.text(bx + w + 8, y + 13, f"{v} of 21", 12, t["ink"], weight=600)
    # USE
    s.text(28, 398, "USE QUESTIONNAIRE (1 TO 5)", 11.5, t["muted"], weight=600)
    use = [("Usefulness", 4.35), ("Ease of use", 4.38), ("Ease of learning", 4.40), ("Satisfaction", 4.40)]
    cw = (W - 56) / 4
    for i, (n, v) in enumerate(use):
        x = 28 + i * cw
        s.text(x, 428, f"{v:.2f}", 24, t["ink"], weight=600)
        s.text(x + tw(f"{v:.2f}", 24) + 6, 428, n, 12.5, t["muted"])
    s.text(28, h - 16, "Task 2 explanation: 14 of 21 met the rule set before the sessions; 6 of the other 7 would still see a doctor.",
           11.5, t["muted"])
    s.save("usability", mode)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for mode, t in THEMES.items():
        for f in (chart_data, chart_classes, chart_case_mix, chart_skin_tone, chart_domain_gap, chart_v2,
                  chart_foundation, chart_addons, chart_final, chart_bands, chart_skin_type, chart_latency,
                  chart_usability):
            f(t, mode)
    print("charts written to", OUT)
