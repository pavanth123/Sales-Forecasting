"""Clean the raw data, run EDA, export Excel/Tableau files and forecast 2026."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# 1. Clean: each step fixes one problem, so totals are not wrong
df = pd.read_csv(ROOT / "data" / "raw_sales.csv", parse_dates=["order_date"])
raw_rows = len(df)
df = df.drop_duplicates()                        # avoid double counting
df["region"] = df["region"].fillna("Unknown")    # keep the revenue
df["category"] = df["category"].str.title()      # one spelling per category
assert df["order_id"].is_unique
assert (df["revenue"] == df["quantity"] * df["unit_price"]).all()
df.to_csv(ROOT / "tableau" / "clean_sales.csv", index=False)

# 2. Summaries
monthly = df.set_index("order_date").resample("MS")[["revenue", "quantity"]].sum()
yearly = df.groupby(df["order_date"].dt.year)[["revenue", "quantity"]].sum()
yearly["growth_pct"] = (yearly["revenue"].pct_change() * 100).round(2)
products = df.groupby("product")[["revenue", "quantity"]].sum().sort_values("revenue", ascending=False)
regions = df.groupby("region")[["revenue", "quantity"]].sum().sort_values("revenue", ascending=False)

# 3. Charts
def save(name, title, ylabel):
    plt.title(title)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(OUT / name, dpi=150)
    plt.close()

for col, label in [("revenue", "Revenue (INR)"), ("quantity", "Units sold")]:
    monthly[col].plot(figsize=(10, 4), marker="o")
    plt.ylim(bottom=0)
    save(f"monthly_{col}.png", f"Monthly {col}", label)
products["revenue"].sort_values().plot.barh(figsize=(8, 4))
plt.xlabel("Revenue (INR)")
save("product_revenue.png", "Revenue by product", "")

# 4. Forecast. Compare two simple methods on 2025; use the more accurate one.
s = monthly["revenue"]

def seasonal_naive(history):
    pred = history[-12:].copy()      # same month, previous year
    pred.index = pred.index + pd.DateOffset(years=1)
    return pred

# Test on 2025 using only 2023-2024, against a "repeat last year" baseline
actual = s["2025"]
history = s[:"2024"]
growth = history["2024"].sum() / history["2023"].sum()
pred = seasonal_naive(history)

def mape_of(p):
    return ((p - actual).abs() / actual).mean() * 100

mape, growth_mape = mape_of(pred), mape_of(pred * growth)
future = seasonal_naive(s)

plt.figure(figsize=(10, 4))
plt.plot(s.index, s, label="Actual")
plt.plot(future.index, future, "--", label="Forecast 2026")
plt.ylim(bottom=0)
plt.legend()
save("forecast_2026.png", "Monthly revenue forecast", "Revenue (INR)")

# 5. Excel report and results file
with pd.ExcelWriter(OUT / "sales_report.xlsx", engine="openpyxl") as xl:
    for name, table in [("Monthly", monthly), ("Yearly", yearly), ("Products", products),
                        ("Regions", regions), ("Forecast_2026", future.round(0).to_frame("forecast_revenue"))]:
        table = table.copy()
        if isinstance(table.index, pd.DatetimeIndex):
            table.index = table.index.strftime("%Y-%m")
        table.to_excel(xl, sheet_name=name, index_label=name)
        xl.sheets[name].column_dimensions["A"].width = 20
        for col in "BCD":
            xl.sheets[name].column_dimensions[col].width = 18

summary = f"""Raw rows: {raw_rows}, clean rows: {len(df)}
Total revenue (INR): {df['revenue'].sum():,}
{yearly.to_string()}
Top product: {products.index[0]} ({products['revenue'].iloc[0] / df['revenue'].sum():.1%} of revenue)
2025 test error (MAPE): seasonal naive {mape:.1f}% | growth-adjusted {growth_mape:.1f}%
Forecast 2026 revenue (INR): {future.sum():,.0f}
"""
(OUT / "results.txt").write_text(summary)
print(summary)
