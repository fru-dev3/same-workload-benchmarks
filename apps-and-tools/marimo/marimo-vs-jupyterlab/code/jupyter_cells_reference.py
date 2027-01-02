# Reference cells for jupyter_returns.ipynb (copy into 4 cells in JupyterLab)

# --- CELL 1 ---
import matplotlib.pyplot as plt
import pandas as pd
import ipywidgets as widgets

df = pd.read_csv("kettle_ridge_returns.csv")
df["return_rate_pct"] = (100.0 * df["units_returned"] / df["units_sold"]).round(1)
df["refund_usd"] = df["units_returned"] * df["unit_price"]
min_return_days = 30
df.head()

# --- CELL 2 ---
late_df = df[df["days_to_return"] >= min_return_days]
late_df[["sku", "product_name", "days_to_return", "units_returned", "refund_usd"]]

# --- CELL 3 ---
print(f"Threshold: >= {min_return_days} days")
print(f"Flagged SKUs: {len(late_df)}")
print(f"Returned units: {int(late_df['units_returned'].sum())}")
print(f"Refund exposure: ${int(late_df['refund_usd'].sum()):,}")

# --- CELL 4 ---
@widgets.interact(min_rate=widgets.IntSlider(min=5, max=18, step=1, value=12, description="Min rate (%)"))
def plot_high_returns(min_rate):
    sub = df[df["return_rate_pct"] >= min_rate].sort_values("refund_usd", ascending=True)
    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.barh(sub["sku"], sub["refund_usd"], color="#008000")
    ax.set_xlabel("Refund exposure (USD)")
    ax.set_title(f"SKUs with return rate >= {min_rate}% ({len(sub)} SKUs, ${int(sub['refund_usd'].sum()):,})")
    plt.tight_layout()
    plt.show()
