import marimo

__generated_with = "0.10.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import matplotlib.pyplot as plt
    import pandas as pd

    df = pd.read_csv("kettle_ridge_returns.csv")
    df["return_rate_pct"] = (100.0 * df["units_returned"] / df["units_sold"]).round(1)
    df["refund_usd"] = df["units_returned"] * df["unit_price"]
    min_return_days = 30
    return df, min_return_days, mo, plt


@app.cell
def _(df, min_return_days):
    late_df = df[df["days_to_return"] >= min_return_days]
    return (late_df,)


@app.cell
def _(late_df, min_return_days, mo):
    mo.md(
        f"""
        ### Kettle Ridge Late-Return Summary (>= {min_return_days} days)
        - **Flagged SKUs:** {len(late_df)}
        - **Returned units:** {int(late_df['units_returned'].sum())}
        - **Refund exposure:** ${int(late_df['refund_usd'].sum()):,}
        """
    )
    return


@app.cell
def _(mo):
    rate_slider = mo.ui.slider(
        start=5, stop=18, step=1, value=12, label="Min return rate (%)"
    )
    rate_slider
    return (rate_slider,)


@app.cell
def _(df, mo, plt, rate_slider):
    high_return_df = df[df["return_rate_pct"] >= rate_slider.value].sort_values(
        "refund_usd", ascending=True
    )
    plt.style.use("dark_background")
    _fig, _ax = plt.subplots(figsize=(7, 3.8))
    _ax.barh(high_return_df["sku"], high_return_df["refund_usd"], color="#008000")
    _ax.set_xlabel("Refund exposure (USD)")
    _ax.set_title(
        f"SKUs with return rate >= {rate_slider.value}% ({len(high_return_df)} SKUs, ${int(high_return_df['refund_usd'].sum()):,})"
    )
    plt.tight_layout()
    mo.vstack(
        [
            mo.md(
                f"**{len(high_return_df)} SKUs** at or above **{rate_slider.value}%** return rate (**${int(high_return_df['refund_usd'].sum()):,}** exposure)"
            ),
            _fig,
            high_return_df[
                ["sku", "product_name", "return_rate_pct", "units_returned", "refund_usd"]
            ],
        ]
    )
    return (high_return_df,)


if __name__ == "__main__":
    app.run()
