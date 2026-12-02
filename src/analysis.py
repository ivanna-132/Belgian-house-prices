# Belgian house prices 2010-2026
# Question: how did house prices change in Flanders, Wallonia and Brussels
# since 2010, and did they go up faster than inflation?
#
# run from the repo folder:  python src/analysis.py

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
(ROOT / "figures").mkdir(exist_ok=True)
(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "docs" / "img").mkdir(parents=True, exist_ok=True)

regions = ["Brussels", "Flanders", "Wallonia"]
colors = {"Brussels": "#c0392b", "Flanders": "#e6a817", "Wallonia": "#2471a3"}

# --- data ---
prices = pd.read_csv(ROOT / "data" / "statbel_prices_by_region_quarterly.csv")
cpi = pd.read_csv(ROOT / "data" / "statbel_cpi_quarterly.csv")
df = prices.merge(cpi, on=["year", "quarter"])

# time as one number, e.g. 2010 Q3 -> 2010.5
df["t"] = df["year"] + (df["quarter"].str[1].astype(int) - 1) / 4

# --- analysis 1: linear regression price = a + b * (t - 2010) ---
rows = []
for r in regions:
    d = df[df["region"] == r]
    x = d["t"] - 2010
    y = d["house_median"]
    b, a = np.polyfit(x, y, 1)  # least squares line
    pred = a + b * x
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    rows.append([r, round(a), round(b), round(r2, 3)])
trend = pd.DataFrame(rows, columns=["region", "a", "b_eur_per_year", "R2"])
print("Analysis 1 - linear trend")
print(trend.to_string(index=False), "\n")

# --- analysis 2: correct for inflation ---
# real price = price * CPI(last quarter) / CPI(that quarter)
# -> every price is in euros of 2026 Q2
cpi_now = df["cpi"].iloc[-1]
df["house_real"] = df["house_median"] * cpi_now / df["cpi"]

# compare yearly averages 2010 and 2025 (full years, so less noise
# than taking one single quarter)
year_avg = df[df["year"].isin([2010, 2025])].groupby(["region", "year"])[
    ["house_median", "house_real", "cpi"]].mean()

rows = []
for r in regions:
    old, new = year_avg.loc[(r, 2010)], year_avg.loc[(r, 2025)]
    nominal = 100 * (new["house_median"] / old["house_median"] - 1)
    real = 100 * (new["house_real"] / old["house_real"] - 1)
    rows.append([r, round(old["house_median"]), round(new["house_median"]),
                 round(nominal, 1), round(real, 1)])
growth = pd.DataFrame(rows, columns=["region", "avg_2010", "avg_2025",
                                     "nominal_change_%", "real_change_%"])
c2010 = year_avg.xs(2010, level="year")["cpi"].iloc[0]
c2025 = year_avg.xs(2025, level="year")["cpi"].iloc[0]
inflation = 100 * (c2025 / c2010 - 1)
print(f"Analysis 2 - inflation 2010 -> 2025: {inflation:.1f}%")
print(growth.to_string(index=False), "\n")

trend.to_csv(ROOT / "results" / "analysis1_linear_trend.csv", index=False)
growth.to_csv(ROOT / "results" / "analysis2_inflation_adjusted.csv", index=False)

# --- figures ---
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False})

# figure 1: prices + regression lines
fig, ax = plt.subplots(figsize=(9, 5.2))
for _, row in trend.iterrows():
    r = row["region"]
    d = df[df["region"] == r]
    ax.plot(d["t"], d["house_median"] / 1000, "o", ms=3.5, alpha=0.75, color=colors[r])
    xs = np.array([2010, d["t"].max()])
    ys = (row["a"] + row["b_eur_per_year"] * (xs - 2010)) / 1000
    ax.plot(xs, ys, lw=2, color=colors[r],
            label=f"{r}: +€{row['b_eur_per_year']/1000:.1f}k per year (R² = {row['R2']:.2f})")
ax.set_title("Median house price per quarter with linear trend")
ax.set_xlabel("Year")
ax.set_ylabel("Median price (thousand €)")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "fig1_price_trends.pdf")
fig.savefig(ROOT / "docs" / "img" / "fig1_price_trends.png", dpi=150)
plt.close(fig)

# figure 2: prices vs inflation, everything = 100 in 2010
fig, ax = plt.subplots(figsize=(9, 5.2))
for r in regions:
    d = df[df["region"] == r]
    ax.plot(d["t"], 100 * d["house_median"] / d["house_median"].iloc[0],
            lw=2, color=colors[r], label=f"{r} house prices")
d = df[df["region"] == "Brussels"]
ax.plot(d["t"], 100 * d["cpi"] / d["cpi"].iloc[0], "--", lw=2.2, color="#444",
        label="Consumer prices (inflation)")
ax.axhline(100, color="#999", lw=0.8)
ax.set_title("House prices vs. inflation (2010 Q1 = 100)")
ax.set_xlabel("Year")
ax.set_ylabel("Index (2010 Q1 = 100)")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "fig2_prices_vs_inflation.pdf")
fig.savefig(ROOT / "docs" / "img" / "fig2_prices_vs_inflation.png", dpi=150)
plt.close(fig)

print("done, figures saved in figures/ and docs/img/")
