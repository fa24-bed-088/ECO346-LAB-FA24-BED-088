"""ECO346 Lab Exam, W2 - FA24-BED-088: 2023 remittances, Robinson beside Equal Earth.
Run: python code/w2_robinson.py"""
import os, numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data"
RAW = B + "/external/wb_remittances_raw/"
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(FIG, exist_ok=True)
EE, ROB, GRAY = "EPSG:8857", "ESRI:54030", "#d9d9d9"

focus = pd.read_csv(B + "/countries.csv").iloc[(88 - 1) % 217]

# 2023 values, aggregates removed (they have no Region), as in Assignment 3
wb = pd.read_csv(RAW + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv", skiprows=4)
md = pd.read_csv(RAW + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv")
wb = wb.merge(md[["Country Code", "Region"]], on="Country Code", how="left")
r23 = wb[wb.Region.notna()].set_index("Country Code")["2023"].dropna().rename("r2023")

world = gpd.read_file(B + "/geo/world_ne110.gpkg")
world["key"] = world.ISO_A3_EH
world.loc[world.ADMIN == "Kosovo", "key"] = "XKX"
world = world.join(r23, on="key")
world = world[world.CONTINENT != "Antarctica"]

bins = [0, 1, 2, 5, 10, 20, 60]
labels = ["< 1", "1 - 2", "2 - 5", "5 - 10", "10 - 20", "> 20"]
cmap = ListedColormap(plt.get_cmap("YlGnBu")(np.linspace(.12, .95, 6)))
norm = BoundaryNorm(bins, cmap.N)

fig, axes = plt.subplots(1, 2, figsize=(16, 5))
for ax, crs, name in [(axes[0], EE, "Equal Earth (EPSG:8857)"), (axes[1], ROB, "Robinson (ESRI:54030)")]:
    g = world.to_crs(crs)
    g[g.r2023.isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.3)
    g[g.r2023.notna()].plot(ax=ax, column="r2023", cmap=cmap, norm=norm, edgecolor="white", linewidth=.3)
    ax.set_title(name, loc="left", fontsize=10); ax.set_axis_off()
handles = [Patch(color=cmap(i), label=l) for i, l in enumerate(labels)] + [Patch(color=GRAY, label="No data")]
axes[0].legend(handles=handles, title="% of GDP", loc="lower left", frameon=False, fontsize=8)
fig.suptitle("Personal remittances received, 2023 (% of GDP): Equal Earth vs Robinson", fontweight="bold")
fig.text(.01, .02, "Source: World Bank WDI, BX.TRF.PWKR.DT.GD.ZS. Antarctica omitted.", fontsize=8)
fig.tight_layout(rect=(0, .04, 1, .95))
fig.savefig(os.path.join(FIG, "w2_equal_earth_vs_robinson.svg")); plt.close(fig)

areas = pd.DataFrame({"continent": world.CONTINENT,
                      "equal_earth": world.to_crs(EE).area,
                      "robinson": world.to_crs(ROB).area})
shares = areas.groupby("continent").sum()
shares = (shares / shares.sum() * 100).round(1)
print(shares)

code = focus.iso3 if (world.key == focus.iso3).any() else "PAK"
m = world.key == code
print(f"{code} area ratio Robinson / Equal Earth: {areas.robinson[m].sum() / areas.equal_earth[m].sum():.2f}")
