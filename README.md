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

## Status

🚧 Work in progress: analyses, figures and website will follow.
