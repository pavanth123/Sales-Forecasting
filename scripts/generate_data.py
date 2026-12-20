"""Create a SYNTHETIC retail sales dataset (not real company data).

The data has a growth trend, festive-season peaks and a few deliberate
quality problems, so that the cleaning phase has real work to do.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # fixed seed: same data on every run

PRODUCTS = [
    # name, category, unit price (INR), average units per order
    ("LED TV", "Electronics", 22000, 1.2),
    ("Bluetooth Speaker", "Electronics", 1800, 1.8),
    ("Mixer Grinder", "Home Appliances", 3200, 1.3),
    ("Ceiling Fan", "Home Appliances", 1900, 2.0),
    ("Cotton Shirt", "Clothing", 800, 2.5),
    ("Saree", "Clothing", 1500, 2.0),
    ("Rice 10kg", "Grocery", 750, 2.2),
    ("Cooking Oil 5L", "Grocery", 820, 2.0),
]
REGIONS = ["Nashik", "Pune", "Mumbai", "Nagpur"]
MONTH_FACTOR = {1: 0.95, 2: 0.90, 3: 1.00, 4: 1.00, 5: 1.05, 6: 0.85,
                7: 0.85, 8: 0.95, 9: 1.05, 10: 1.35, 11: 1.45, 12: 1.15}

rows = []
order_id = 1000
for i, date in enumerate(pd.date_range("2023-01-01", "2025-12-31")):
    trend = 1 + 0.25 * i / 1095  # slow growth over three years
    weekend = 1.25 if date.dayofweek >= 5 else 1.0
    for _ in range(rng.poisson(8 * trend * weekend * MONTH_FACTOR[date.month])):
        name, category, price, avg_qty = PRODUCTS[rng.integers(len(PRODUCTS))]
        quantity = 1 + rng.poisson(avg_qty - 1)
        order_id += 1
        rows.append([order_id, date.strftime("%Y-%m-%d"), rng.choice(REGIONS),
                     name, category, quantity, price, quantity * price])

df = pd.DataFrame(rows, columns=["order_id", "order_date", "region", "product",
                                 "category", "quantity", "unit_price", "revenue"])

# Deliberate problems to fix in Phase 2
df.loc[df.sample(frac=0.01, random_state=1).index, "region"] = None
idx = df.sample(frac=0.02, random_state=2).index
df.loc[idx, "category"] = df.loc[idx, "category"].str.upper()
df = pd.concat([df, df.sample(frac=0.005, random_state=3)])
df = df.sort_values(["order_date", "order_id"])

out = Path(__file__).resolve().parents[1] / "data" / "raw_sales.csv"
out.parent.mkdir(exist_ok=True)
df.to_csv(out, index=False)
print(f"Saved {len(df)} rows to {out.name}")
print("Missing regions:", df["region"].isna().sum())
print("Duplicate rows:", df.duplicated().sum())
