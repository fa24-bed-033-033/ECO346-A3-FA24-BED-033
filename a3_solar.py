"""
ECO346 Assignment 3 (Fall 2026, Section A) -- Solar power across the world
Registration: FA24-BED-033  ->  N = 33, k = ((33 - 1) mod 217) + 1 = 33

All data are read directly from the course repository (no local copies).
Run from the repository root:   python code/a3_solar.py
Outputs: SVG maps in figures/, numeric answers printed and saved to code/results.txt
"""
import io
import os

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, TwoSlopeNorm
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
REG_LAST3 = 33
FIG = "figures"
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none"})

out = io.StringIO()


def say(*a):
    line = " ".join(str(x) for x in a)
    print(line)
    out.write(line + "\n")


# ------------------------------------------------------------------ data
world = gpd.read_file(BASE + "geo/world_ne110.gpkg")           # 177 units, EPSG:4326
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")
wdi = pd.read_csv(BASE + "wdi_multi.csv")

say("Map units:", len(world))


def clean_year(year):
    """Keep one year, rows with a solar share, and drop aggregates."""
    d = solar[(solar["year"] == year) & solar["solar_share_elec"].notna()].copy()
    d = d[d["iso_code"].notna() & (d["iso_code"].str.strip() != "")]
    d = d[~d["iso_code"].str.startswith("OWID_")]
    return d[["country", "iso_code", "solar_share_elec"]]


# ============================================================ QUESTION 1
say("\n=== Q1.1 ===")
s23 = clean_year(2023)
say("Countries with a 2023 solar share (after removing aggregates):", len(s23))

say("\n=== Q1.2 ===")
codes23 = set(s23["iso_code"])
key_counts = {}
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    n = world[key].isin(codes23).sum()
    key_counts[key] = n
    say(f"Join on {key:10s}: {n} of 177 map units receive a value")
best = max(key_counts, key=key_counts.get)
say("Best key:", best)

say("\n=== Q1.3 ===")
m = world.merge(s23, how="left", left_on=best, right_on="iso_code")
no_val = m[m["solar_share_elec"].isna() & (m["CONTINENT"] != "Antarctica")]
say(f"Map units (excl. Antarctica) with no value: {len(no_val)}")
for _, r in no_val.sort_values("ADMIN").iterrows():
    say(f"   {r['ADMIN']} ({r[best]})")
no_unit = s23[~s23["iso_code"].isin(world[best])]
say(f"Data rows with no map unit: {len(no_unit)}")
for _, r in no_unit.sort_values("country").iterrows():
    say(f"   {r['country']} ({r['iso_code']})")
say("ISO_A3 problem units:")
for _, r in world[world["ISO_A3"] == "-99"].iterrows():
    say(f"   {r['ADMIN']}: ISO_A3={r['ISO_A3']}, ISO_A3_EH={r['ISO_A3_EH']}, ADM0_A3={r['ADM0_A3']}")

say("\n=== Q1.4 ===")
k = ((REG_LAST3 - 1) % 217) + 1
focus = countries.iloc[k - 1]
fiso, fname = focus["iso3"], focus["country"]
say(f"N = {REG_LAST3}, k = {k}, focus country = {fname} ({fiso})")
fv = s23.loc[s23["iso_code"] == fiso, "solar_share_elec"]
say("2023 solar share:", f"{fv.iloc[0]:.2f}%" if len(fv) else "no value")
say("Has a map unit after the join:", bool((m[best] == fiso).any() and m.loc[m[best] == fiso, "solar_share_elec"].notna().any()))

# ------------------------------------------------------------------ map helpers
EQE, WM = "EPSG:8857", "EPSG:3857"
m_noant = m[m["CONTINENT"] != "Antarctica"].copy()
NODATA = "#c8c8c8"
SRC = "Source: Our World in Data (Ember / Energy Institute), via DVTE course repository"

# Solar share is skewed (most countries < 10 %), so use classed bins.
BINS = [0, 1, 2.5, 5, 10, 15, 20, 30]
BINS[-1] = max(30, float(np.ceil(s23["solar_share_elec"].max())))   # top bin covers the maximum


def solar_map(ax, gdf, crs, title):
    g = gdf.to_crs(crs)
    cmap = plt.get_cmap("YlOrRd", len(BINS) - 1)
    norm = BoundaryNorm(BINS, cmap.N)
    g[g["solar_share_elec"].isna()].plot(ax=ax, color=NODATA, edgecolor="white", linewidth=0.3)
    g[g["solar_share_elec"].notna()].plot(ax=ax, column="solar_share_elec", cmap=cmap, norm=norm,
                                          edgecolor="white", linewidth=0.3)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11, loc="left")
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    cb = plt.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, ticks=BINS)
    cb.set_label("Solar share of electricity generation (%)")
    ax.legend(handles=[Patch(facecolor=NODATA, label="No data")], loc="lower left", frameon=False, fontsize=9)


fig, ax = plt.subplots(figsize=(12, 6.8))
solar_map(ax, m_noant, EQE, "Solar share of electricity generation, 2023 (%). Source: Our World in Data\n"
          "Projection: Equal Earth (EPSG:8857). Antarctica omitted.")
fig.text(0.01, 0.01, SRC, fontsize=8, color="#444")
fig.savefig(f"{FIG}/q1_solar_share_2023_equal_earth.svg", bbox_inches="tight")
plt.close(fig)

# ============================================================ QUESTION 2
say("\n=== Q2.1 ===")
w = world[world["CONTINENT"] != "Antarctica"]
tab = pd.DataFrame({
    "Web Mercator (EPSG:3857) %": w.to_crs(WM).area.groupby(w["CONTINENT"]).sum(),
    "Equal Earth (EPSG:8857) %": w.to_crs(EQE).area.groupby(w["CONTINENT"]).sum(),
})
tab = (tab / tab.sum() * 100).round(1).sort_values("Equal Earth (EPSG:8857) %", ascending=False)
say(tab.to_string())
tab.to_csv("code/q2_continent_area_shares.csv")

fig, axes = plt.subplots(1, 2, figsize=(18, 7))
solar_map(axes[0], m_noant, WM, "Solar share of electricity, 2023 (%). Source: Our World in Data\nProjection: Web Mercator (EPSG:3857)")
solar_map(axes[1], m_noant, EQE, "Solar share of electricity, 2023 (%). Source: Our World in Data\nProjection: Equal Earth (EPSG:8857)")
fig.text(0.01, 0.01, SRC + ". Antarctica omitted.", fontsize=8, color="#444")
fig.savefig(f"{FIG}/q2_mercator_vs_equal_earth.svg", bbox_inches="tight")
plt.close(fig)

# ============================================================ QUESTION 3
say("\n=== Q3.1 ===")
s13 = clean_year(2013)
ch = s23.merge(s13[["iso_code", "solar_share_elec"]], on="iso_code", suffixes=("_2023", "_2013"))
ch["change_pp"] = ch["solar_share_elec_2023"] - ch["solar_share_elec_2013"]
say("Countries with a value in both 2013 and 2023:", len(ch))
mc = world.merge(ch, how="left", left_on=best, right_on="iso_code")
on_map = mc[mc["change_pp"].notna()]
say("Countries on the map with a change:", len(on_map))
say("  of which fall (change < 0):", int((on_map["change_pp"] < 0).sum()))
say("  of which no change (= 0):", int((on_map["change_pp"] == 0).sum()))
say("  of which rise (> 0):", int((on_map["change_pp"] > 0).sum()))
top = on_map.loc[on_map["change_pp"].idxmax()]
say(f"Largest increase (on map): {top['ADMIN']} = {top['change_pp']:.2f} pp "
    f"({top['solar_share_elec_2013']:.2f}% -> {top['solar_share_elec_2023']:.2f}%)")
topall = ch.loc[ch["change_pp"].idxmax()]
say(f"Largest increase (all data rows): {topall['country']} = {topall['change_pp']:.2f} pp")
falls = on_map[on_map["change_pp"] < 0].sort_values("change_pp")
for _, r in falls.iterrows():
    say(f"   fall: {r['ADMIN']} {r['change_pp']:.3f} pp")
fc = ch.loc[ch["iso_code"] == fiso, "change_pp"]
say(f"Focus country {fname}:", f"{fc.iloc[0]:.2f} pp" if len(fc) else "no change can be computed")
if len(fc):
    r = ch[ch["iso_code"] == fiso].iloc[0]
    say(f"   ({r['solar_share_elec_2013']:.2f}% in 2013 -> {r['solar_share_elec_2023']:.2f}% in 2023)")

# Sequential palette: almost every country rose, so change runs one way from 0 upward.
mc_noant = mc[mc["CONTINENT"] != "Antarctica"].to_crs(EQE)
hi = on_map["change_pp"].max()
CB = [-1, 0.0001, 1, 2.5, 5, 10, 20, float(np.ceil(hi))]     # first class = "0 or below"
cmap = plt.get_cmap("Oranges", len(CB) - 1)
norm = BoundaryNorm(CB, cmap.N)
fig, ax = plt.subplots(figsize=(12, 6.8))
mc_noant[mc_noant["change_pp"].isna()].plot(ax=ax, color=NODATA, edgecolor="white", linewidth=0.3)
mc_noant[mc_noant["change_pp"].notna()].plot(ax=ax, column="change_pp", cmap=cmap, norm=norm,
                                             edgecolor="#999999", linewidth=0.3)
ax.set_axis_off()
ax.set_title("Change in solar share of electricity, 2013 to 2023 (percentage points). Source: Our World in Data\n"
             "Projection: Equal Earth (EPSG:8857). Antarctica omitted.", fontsize=11, loc="left")
cb = plt.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=norm), ax=ax, orientation="horizontal",
                  fraction=0.04, pad=0.02, ticks=CB)
cb.ax.set_xticklabels(["", "0", "1", "2.5", "5", "10", "20", f"{CB[-1]:.0f}"])
cb.set_label("Change in solar share, 2023 minus 2013 (percentage points); lightest class = 0 or a fall")
ax.legend(handles=[Patch(facecolor=NODATA, label="No data (missing 2013 or 2023)")],
          loc="lower left", frameon=False, fontsize=9)
fig.text(0.01, 0.01, SRC, fontsize=8, color="#444")
fig.savefig(f"{FIG}/q3_change_2013_2023_sequential.svg", bbox_inches="tight")
plt.close(fig)

# ============================================================ BONUS: Dorling cartogram
say("\n=== Bonus ===")
pop = wdi.loc[wdi["year"] == 2023, ["iso3", "pop"]].dropna()
d = world[world["CONTINENT"] != "Antarctica"].merge(pop, how="left", left_on=best, right_on="iso3")
d = d.merge(s23[["iso_code", "solar_share_elec"]], how="left", left_on=best, right_on="iso_code")
d = d[d["pop"].notna()].to_crs(EQE).reset_index(drop=True)
say("Countries in cartogram (have 2023 population):", len(d))
pts = d.geometry.representative_point()
xy = np.column_stack([pts.x, pts.y]).astype(float)
total_area = d.geometry.area.sum()
# circle areas sum to ~ the land area shown, so circles stay readable
r = np.sqrt(d["pop"].to_numpy() / d["pop"].sum() * total_area * 0.6 / np.pi)
xy0 = xy.copy()
for it in range(600):                       # simple Dorling: push overlaps apart, pull to home
    dx = xy[:, None, 0] - xy[None, :, 0]
    dy = xy[:, None, 1] - xy[None, :, 1]
    dist = np.hypot(dx, dy) + 1e-9
    overlap = (r[:, None] + r[None, :]) - dist
    np.fill_diagonal(overlap, 0)
    overlap = np.clip(overlap, 0, None)
    if overlap.max() < 1e3:
        break
    w_ = r[None, :] / (r[:, None] + r[None, :])          # small circles move more
    mvx = (overlap * w_ * dx / dist).sum(1) * 0.5
    mvy = (overlap * w_ * dy / dist).sum(1) * 0.5
    xy[:, 0] += mvx + 0.01 * (xy0[:, 0] - xy[:, 0])
    xy[:, 1] += mvy + 0.01 * (xy0[:, 1] - xy[:, 1])
say("Dorling iterations:", it + 1)
circles = gpd.GeoDataFrame(d.drop(columns="geometry"),
                           geometry=gpd.points_from_xy(xy[:, 0], xy[:, 1]).buffer(r), crs=EQE)
fig, ax = plt.subplots(figsize=(12, 7))
world[world["CONTINENT"] != "Antarctica"].to_crs(EQE).plot(ax=ax, color="#f2f2f2", edgecolor="#dddddd", linewidth=0.3)
cmap = plt.get_cmap("YlOrRd", len(BINS) - 1)
norm = BoundaryNorm(BINS, cmap.N)
circles[circles["solar_share_elec"].isna()].plot(ax=ax, color=NODATA, edgecolor="white", linewidth=0.4)
circles[circles["solar_share_elec"].notna()].plot(ax=ax, column="solar_share_elec", cmap=cmap, norm=norm,
                                                  edgecolor="white", linewidth=0.4)
for _, c in circles.nlargest(12, "pop").iterrows():
    ax.annotate(c[best], (c.geometry.centroid.x, c.geometry.centroid.y), ha="center", va="center", fontsize=7)
ax.set_axis_off()
ax.set_title("Solar share of electricity, 2023 (%): Dorling cartogram, circle area = population 2023\n"
             "Sources: Our World in Data; World Bank WDI. "
             "Projection: Equal Earth (EPSG:8857). Antarctica omitted.", fontsize=11, loc="left")
cb = plt.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=norm), ax=ax, orientation="horizontal",
                  fraction=0.04, pad=0.02, ticks=BINS)
cb.set_label("Solar share of electricity generation (%)")
ax.legend(handles=[Patch(facecolor=NODATA, label="No data")], loc="lower left", frameon=False, fontsize=9)
fig.text(0.01, 0.01, SRC + "; population: World Bank WDI", fontsize=8, color="#444")
fig.savefig(f"{FIG}/bonus_dorling_cartogram_2023.svg", bbox_inches="tight")
plt.close(fig)

# population-weighted vs simple mean, to support the bonus answer
dd = d[d["solar_share_elec"].notna()]
say(f"Simple mean solar share (countries): {dd['solar_share_elec'].mean():.2f}%")
say(f"Population-weighted mean solar share: {np.average(dd['solar_share_elec'], weights=dd['pop']):.2f}%")
for _, c in d.nlargest(6, "pop").iterrows():
    v = c["solar_share_elec"]
    say(f"   {c['ADMIN']}: pop {c['pop']/1e6:.0f} m, solar {v:.2f}%" if pd.notna(v) else f"   {c['ADMIN']}: no data")

with open("code/results.txt", "w") as f:
    f.write(out.getvalue())
