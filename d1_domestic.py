"""ECO346 Lab Exam, D1 - FA24-BED-088: domestic vs foreign remittances by district.
Run: python code/d1_domestic.py"""
import io, os, requests, numpy as np, pandas as pd, geopandas as gpd, mapclassify as mc
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(FIG, exist_ok=True)
ALBERS = "+proj=aea +lat_1=25 +lat_2=35 +lat_0=30 +lon_0=69.5 +datum=WGS84 +units=m +no_defs"
RAMP = ["#f1eef6", "#bdc9e1", "#74a9cf", "#2b8cbe", "#045a8d"]
GRAY = "#bdbdbd"

def get(path):
    r = requests.get(B + path, timeout=120); r.raise_for_status()
    return io.BytesIO(r.content)

hh = pd.read_csv(get("pslm_hh_subset.csv"))
codes = pd.read_csv(get("geo/pslm2019_district_codes.csv"))
geo = gpd.read_file(get("geo/pak_districts_pslm2019.gpkg"))
FOCUS = int(codes.iloc[(88 - 1) % 126].dist_code)

def shares(col):  # weighted share (%), missing values left out
    v = hh.dropna(subset=[col])
    return v.groupby("dist_code").apply(lambda g: 100 * np.average(g[col] > 0, weights=g.hhweight))

n_hh = hh.groupby("dist_code").size()
fig, axes = plt.subplots(1, 2, figsize=(13, 7.2))
panels = [("hh_inc_remit_for", "A. Foreign remittances (Assignment 4)"),
          ("hh_inc_remit_dom", "B. Domestic remittances")]
for ax, (col, title) in zip(axes, panels):
    s = shares(col)
    fj = mc.FisherJenks(s.values, k=5)
    cls = pd.Series(np.searchsorted(fj.bins, s.values, side="left"), index=s.index)
    g = geo.to_crs(ALBERS)
    g["cls"] = g.dist_code.map(cls)
    g[g.cls.isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.3)
    for c in range(5):
        sub = g[g.cls == c]
        if len(sub): sub.plot(ax=ax, color=RAMP[c], edgecolor="white", linewidth=.3)
    small = g[g.dist_code.map(n_hh) < 50]
    small.plot(ax=ax, facecolor="none", edgecolor="#d7301f", hatch="////", linewidth=.6)
    for _, r in g[g.cls.isna()].iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), ha="center", fontsize=5.5, style="italic")
    p = g[g.dist_code == FOCUS].geometry.iloc[0].representative_point()
    ax.plot(p.x, p.y, marker="*", ms=9, mfc="yellow", mec="k")
    edges = np.r_[s.min(), fj.bins]
    handles = [Patch(facecolor=RAMP[i], edgecolor="#888",
                     label=f"{edges[i]:.2f} to {edges[i+1]:.2f} (n={(cls == i).sum()})") for i in range(5)]
    handles += [Patch(facecolor=GRAY, label="Not surveyed"),
                Patch(facecolor="white", edgecolor="#d7301f", hatch="////", label="< 50 households")]
    ax.legend(handles=handles, title="% of households", loc="upper left", fontsize=7.5, frameon=False)
    ax.set_title(title, loc="left", fontsize=10, fontweight="bold"); ax.set_axis_off()
    print(f"\n{col}: breaks {np.round(edges, 2)}; counts {fj.counts}; zero districts {(s == 0).sum()}; "
          f"Sanghar share {s[FOCUS]:.2f}%, class {cls[FOCUS] + 1}")
fig.suptitle("Share of households receiving remittances by district, 2019-20", fontweight="bold")
fig.text(.02, .02, "Source: PBS, PSLM 2019-20, weighted by hhweight. Albers equal-area. Each map has its own "
         "Fisher-Jenks breaks, so colours are not comparable as values. Star = Sanghar.", fontsize=7.5)
fig.tight_layout(rect=(0, .04, 1, .95))
fig.savefig(os.path.join(FIG, "d1_foreign_vs_domestic.svg")); plt.close(fig)
