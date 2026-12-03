# Belgian house prices 2010–2026

Project for the course *Advanced Mathematics for Business and Technology*.

🌐 **Website:** https://ivanna-132.github.io/Belgian-house-prices/

## Research question

**How have house prices developed in Belgium's three regions (Flanders, Wallonia and Brussels) since 2010, and did they rise faster than general inflation?**

## Data

Both datasets come from [Statbel](https://statbel.fgov.be), the Belgian statistical office, and are included in `data/`:

| File | Content | Source |
|---|---|---|
| `data/statbel_prices_by_region_quarterly.csv` | Number of sales and median, 1st and 3rd quartile price of houses and apartments, per region and quarter (2010 Q1 – 2026 Q2) | [Statbel – Real estate](https://statbel.fgov.be/en/themes/housing/real-estate) |
| `data/statbel_cpi_quarterly.csv` | Consumer price index (base 2013 = 100), quarterly average of monthly values | [Statbel – Consumer price index (open data)](https://statbel.fgov.be/en/open-data/consumer-price-index-and-health-index) |

To rebuild the CSV files from the original Statbel downloads:

```bash
pip install -r requirements.txt
python src/download_data.py
```

## Analyses

Run `python src/analysis.py` to reproduce all results and figures.

1. **Linear trend.** Least-squares regression `price = a + b·(year − 2010)` per region. The slope `b` is the average price increase in € per year. Results: `results/analysis1_linear_trend.csv`, figure: `figures/fig1_price_trends.pdf`.
2. **Inflation adjustment.** Prices are converted to 2026 euros with the CPI (`real price = price × CPI(2026 Q2) / CPI(t)`), and the 2010 and 2025 yearly averages are compared. Results: `results/analysis2_inflation_adjusted.csv`, figure: `figures/fig2_prices_vs_inflation.pdf`.

## Main findings

| Region | Trend (€ per year) | R² | Change 2010→2025 | Change after inflation |
|---|---|---|---|---|
| Brussels | +14,768 | 0.91 | +61.7% | +11.0% |
| Flanders | +9,947 | 0.94 | +73.3% | +19.0% |
| Wallonia | +5,790 | 0.87 | +69.8% | +16.6% |

Inflation (CPI) between 2010 and 2025: **+45.7%**.

- House prices rose faster than inflation in all three regions, but most of the increase in euros is inflation.
- Brussels is the most expensive region and adds the most euros per year, but grew the slowest in percent. Flanders grew the fastest.
- Limitations: the median price does not account for size or quality of the houses, a straight line is a simplification (growth was faster after 2020), and regions hide big local differences.

## Repository structure

```
├── README.md
├── requirements.txt
├── data/        CSV files from Statbel
├── src/
│   ├── download_data.py   downloads and cleans the Statbel data
│   └── analysis.py        both analyses + figures
├── results/     result tables (CSV)
├── figures/     figures as PDF
└── docs/        website (GitHub Pages): index.html + img/
```

Author: Ivanna Levytska
