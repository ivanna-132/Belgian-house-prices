# Belgian house prices 2010–2026

Project for the course *Advanced Mathematics for Business and Technology*.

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

Run `python src/analysis.py` to reproduce everything.

1. **Linear trend.** Least-squares regression `price = a + b·(year − 2010)` per region. The slope `b` is the average price increase in € per year. Results: `results/analysis1_linear_trend.csv`, figure: `figures/fig1_price_trends.pdf`.
2. **Inflation adjustment.** Prices are converted to 2026 euros with the CPI (`real price = price × CPI(2026 Q2) / CPI(t)`), and the 2010 and 2025 yearly averages are compared. Results: `results/analysis2_inflation_adjusted.csv`, figure: `figures/fig2_prices_vs_inflation.pdf`.

## Status

🚧 Work in progress: interpretation and website will follow.
