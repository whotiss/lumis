"""Figure 15: project timeline by semester week. Redrawn 20 Dec 2026 from the original figure,
with the usability study (20 Dec 2026) and version 1.2 marked as done."""
import sys, datetime as dt
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

D = lambda m, d, y=2026: dt.date(y, m, d)
W1 = D(9, 28)
x = lambda d: (d - W1).days
# (label, start, end_exclusive, done)
rows = [
    ("Planning and supervisor meetings", D(9, 28), D(11, 8), True),
    ("Usability questionnaire drafted", D(10, 27), D(10, 28), True),
    ("Dataset preparation (DermNet)", D(11, 8), D(11, 10), True),
    ("Model v1: train, calibrate, test", D(11, 8), D(11, 12), True),
    ("Backend API (FastAPI)", D(11, 11), D(11, 18), True),
    ("Photo check, Claude skin gate", D(11, 11), D(11, 13), True),
    ("Phone photos (SCIN), model v2", D(11, 11), D(11, 13), True),
    ("Foundation models, model v3", D(11, 12), D(11, 16), True),
    ("Deployment (Cloud Run, Neon)", D(11, 16), D(11, 18), True),
    ("Explanation, consent, clinics", D(11, 17), D(11, 18), True),
    ("Flutter app, redesign, fixes", D(11, 17), D(12, 4), True),
    ("iOS build", D(11, 18), D(12, 4), True),
    ("Healthy-skin checks, languages", D(11, 29), D(12, 1), True),
    ("Skin-tone label checks", D(12, 4), D(12, 6), True),
    ("Poster and approval", D(12, 3), D(12, 10), True),
    ("Usability study", D(12, 20), D(12, 21), True),
    ("Version 1.2", D(12, 19), D(12, 21), True),
    ("Final report and logbook", D(12, 9), D(12, 21), True),
    ("Final report and logbook", D(12, 21), D(12, 25), False),
    ("SCAI SPARK demo", D(1, 7, 2027), D(1, 8, 2027), False),
]
C = "#4F46E5"
labels = list(dict.fromkeys(r[0] for r in rows))
fig, ax = plt.subplots(figsize=(9.7, 7.37), dpi=200)
for lab, s, e, done in rows:
    y = labels.index(lab)
    if done:
        ax.barh(y, x(e) - x(s), left=x(s), height=0.55, color=C)
    else:
        ax.barh(y, x(e) - x(s), left=x(s), height=0.55, color="white", edgecolor=C, hatch="////", linewidth=1.2)
ax.set_yticks(range(len(labels)), labels, fontsize=9.5, color="#333")
ax.invert_yaxis()
ticks = list(range(0, 99, 14))
ax.set_xticks(ticks, [f"W{t // 7 + 1}\n{(W1 + dt.timedelta(t)).strftime('%b %-d') if sys.platform != 'win32' else (W1 + dt.timedelta(t)).strftime('%b %#d')}" for t in ticks], fontsize=9)
ax.set_xlim(-0.5, x(D(1, 10, 2027)))
ax.grid(axis="x", color="#e8e4cf", linewidth=0.8); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.spines["left"].set_color("#999"); ax.spines["bottom"].set_color("#999")
r = x(D(12, 9)); ax.axvline(r, color="#C0392B", linestyle="--", linewidth=1.3)
ax.text(r - 1, -0.9, "Dec 9: report started", color="#C0392B", ha="right", fontsize=9)
u = x(D(12, 20)); ax.axvline(u + 0.5, color="#1E8449", linestyle=":", linewidth=1.3)
ax.text(u + 1.5, -0.9, "Dec 20: usability study", color="#1E8449", ha="left", fontsize=9)
ax.set_xlabel("Semester week (Week 1 starts 28 September 2026)", fontsize=10)
ax.legend(handles=[Patch(color=C, label="done"), Patch(facecolor="white", edgecolor=C, hatch="////", label="planned")],
          loc="lower left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "fig_timeline.png")
