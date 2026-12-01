"""
Belgian house prices 2010-2026: analysis and figures.

Question: How have house prices developed in Belgium's three regions
(Flanders, Wallonia, Brussels) since 2010, and did they rise faster than
general inflation?

Analysis 1: linear trend (least-squares regression) of the median house price
            over time, per region.
Analysis 2: inflation adjustment with the consumer price index (CPI):
            real prices and real growth per region.

Run from the repository root:  python src/analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIG = ROOT / "figures"
WEB_IMG = ROOT / "docs" / "img"
FIG.mkdir(exist_ok=True)
WEB_IMG.mkdir(parents=True, exist_ok=True)

REGIONS = ["Brussels", "Flanders", "Wallonia"]
COLORS = {"Brussels": "#c0392b", "Flanders": "#e6a817", "Wallonia": "#2471a3"}

# ---------------------------------------------------------------- load data
prices = pd.read_csv(DATA / "statbel_prices_by_region_quarterly.csv")
cpi = pd.read_csv(DATA / "statbel_cpi_quarterly.csv")
df = prices.merge(cpi, on=["year", "quarter"], how="left")

# time as a number: 2010 Q1 -> 2010.00, Q2 -> 2010.25, ...
df["t"] = df["year"] + (df["quarter"].str[1].astype(int) - 1) / 4

# --------------------------------------------------------- descriptive stats
first, last = df["t"].min(), df["t"].max()
years = last - first
print(f"Period: {first:.2f} - {last:.2f} ({years:.2f} years), {len(df)} rows\n")

summary = []
for r in REGIONS:
    d = df[df.region == r].sort_values("t")
    start, end = d.house_median.iloc[0], d.house_median.iloc[-1]
    summary.append({
        "region": r,
        "median_2010Q1": start,
        "median_2026Q2": end,
        "total_change_%": 100 * (end / start - 1),
        "avg_yearly_growth_%": 100 * ((end / start) ** (1 / years) - 1),
        "houses_sold_total": d.house_n.sum(),
    })
summary = pd.DataFrame(summary).set_index("region")
print("Descriptive summary (houses, median price in EUR)")
print(summary.round(1).to_string(), "\n")

# ------------------------------------------- Analysis 1: linear regression
# Model per region: price = a + b * (t - 2010)   (ordinary least squares)
# b = how many euros the median house price rises per year on average.
trend = []
for r in REGIONS:
    d = df[df.region == r]
    x = d["t"] - 2010
    y = d["house_median"]
    b, a = np.polyfit(x, y, 1)          # slope b, intercept a
    y_hat = a + b * x
    r2 = 1 - ((y - y_hat) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    trend.append({"region": r, "intercept_a": a, "slope_b_eur_per_year": b,
                  "R2": r2, "slope_as_%_of_2010_price": 100 * b / a})
trend = pd.DataFrame(trend).set_index("region")
print("Analysis 1 - linear trend of median house price")
print(trend.round(3).to_string(), "\n")

# ------------------------------------- Analysis 2: inflation-adjusted prices
# real price = nominal price * CPI(latest) / CPI(t)  -> expressed in 2026-Q2 euros
cpi_last = df.loc[df.t == last, "cpi"].iloc[0]
cpi_first = df.loc[df.t == first, "cpi"].iloc[0]
df["house_real"] = df["house_median"] * cpi_last / df["cpi"]
inflation_total = 100 * (cpi_last / cpi_first - 1)

real = []
for r in REGIONS:
    d = df[df.region == r].sort_values("t")
    s, e = d.house_real.iloc[0], d.house_real.iloc[-1]
    real.append({"region": r,
                 "nominal_change_%": summary.loc[r, "total_change_%"],
                 "inflation_%": inflation_total,
                 "real_change_%": 100 * (e / s - 1),
                 "real_yearly_growth_%": 100 * ((e / s) ** (1 / years) - 1)})
real = pd.DataFrame(real).set_index("region")
print("Analysis 2 - prices corrected for inflation (CPI, base 2013=100)")
print(f"Total inflation {first:.2f}-{last:.2f}: {inflation_total:.1f}%")
print(real.round(1).to_string(), "\n")

# index 2010Q1 = 100 for the comparison figure
for r in REGIONS:
    m = df.region == r
    base = df.loc[m & (df.t == first), "house_median"].iloc[0]
    df.loc[m, "index"] = 100 * df.loc[m, "house_median"] / base
df["cpi_index"] = 100 * df["cpi"] / cpi_first

# --------------------------------------------------------------- figures
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False})

# Figure 1: nominal median prices with fitted linear trends
fig, ax = plt.subplots(figsize=(9, 5.2))
for r in REGIONS:
    d = df[df.region == r]
    ax.plot(d.t, d.house_median / 1000, "o", ms=3.5, color=COLORS[r], alpha=.75)
    a, b = trend.loc[r, "intercept_a"], trend.loc[r, "slope_b_eur_per_year"]
    xs = np.array([first, last])
    ax.plot(xs, (a + b * (xs - 2010)) / 1000, "-", lw=2, color=COLORS[r],
            label=f"{r}: +€{b/1000:.1f}k per year (R² = {trend.loc[r,'R2']:.2f})")
ax.set_title("Median house price per quarter, with linear trend (2010–2026)")
ax.set_ylabel("Median price (thousand €)")
ax.set_xlabel("Year")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="y", alpha=.3)
fig.tight_layout()
fig.savefig(FIG / "fig1_price_trends.pdf")
fig.savefig(WEB_IMG / "fig1_price_trends.png", dpi=150)
plt.close(fig)

# Figure 2: house prices vs inflation (index 2010 Q1 = 100)
fig, ax = plt.subplots(figsize=(9, 5.2))
for r in REGIONS:
    d = df[df.region == r]
    ax.plot(d.t, d["index"], lw=2, color=COLORS[r], label=f"{r} house prices")
c = df[df.region == REGIONS[0]]
ax.plot(c.t, c.cpi_index, "--", lw=2.2, color="#444", label="Consumer prices (CPI)")
ax.axhline(100, color="#999", lw=.8)
ax.set_title("House prices grew faster than inflation (index, 2010 Q1 = 100)")
ax.set_ylabel("Index (2010 Q1 = 100)")
ax.set_xlabel("Year")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="y", alpha=.3)
fig.tight_layout()
fig.savefig(FIG / "fig2_prices_vs_inflation.pdf")
fig.savefig(WEB_IMG / "fig2_prices_vs_inflation.png", dpi=150)
plt.close(fig)

# save result tables
(ROOT / "results").mkdir(exist_ok=True)
summary.round(2).to_csv(ROOT / "results" / "summary.csv")
trend.round(4).to_csv(ROOT / "results" / "analysis1_linear_trend.csv")
real.round(2).to_csv(ROOT / "results" / "analysis2_inflation_adjusted.csv")
print("Figures written to", FIG)
