"""Reproduce the Mekong Brew price-change analysis from the summary CSVs.

Run from the repo root:
    pip install -r requirements.txt
    python analysis/analysis.py

Prints the key numbers and writes charts to images/charts/.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "images" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

BEFORE, AFTER = "Before (Jan-Jun)", "After price cut (Jul-Sep)"
COLORS = {BEFORE: "#9ec5f8", AFTER: "#1f77d0"}

monthly = pd.read_csv(DATA / "monthly_summary.csv")
cups = pd.read_csv(DATA / "cups_by_drink_month.csv")
prices = pd.read_csv(DATA / "price_cost_by_drink.csv").set_index("drink")
hours = pd.read_csv(DATA / "orders_by_hour.csv")


def period(month_num: int) -> str:
    return AFTER if month_num >= 7 else BEFORE


# ---------- 1. Overall: busier, not richer ----------
monthly["period"] = monthly["month_num"].map(period)
overall = monthly.groupby("period", sort=False).agg(
    cups_per_month=("cups_sold", "mean"),
    revenue_per_month=("revenue", "mean"),
    profit_per_month=("profit", "mean"),
    revenue=("revenue", "sum"),
    profit=("profit", "sum"),
)
overall["margin"] = overall["profit"] / overall["revenue"]
print("Overall, per month:")
print(overall[["cups_per_month", "revenue_per_month", "profit_per_month", "margin"]].round(3), "\n")

# ---------- 2. Per drink unit economics ----------
long = cups.melt(id_vars="month_num", var_name="drink", value_name="cups")
long["period"] = long["month_num"].map(period)
per_drink = long.groupby(["drink", "period"])["cups"].mean().unstack()[[BEFORE, AFTER]]

rows = []
for drink, r in prices.iterrows():
    unit_before = r.price_jan_jun - r.cost_jan_jun
    unit_after = r.price_jul_sep - r.cost_jul_sep
    rows.append({
        "drink": drink,
        "cups_before": per_drink.loc[drink, BEFORE],
        "cups_after": per_drink.loc[drink, AFTER],
        "unit_profit_before": unit_before,
        "unit_profit_after": unit_after,
        "margin_before": unit_before / r.price_jan_jun,
        "margin_after": unit_after / r.price_jul_sep,
        "profit_pm_before": per_drink.loc[drink, BEFORE] * unit_before,
        "profit_pm_after": per_drink.loc[drink, AFTER] * unit_after,
    })
drinks = pd.DataFrame(rows).set_index("drink").sort_values("profit_pm_after", ascending=False)
drinks["volume_change"] = drinks["cups_after"] / drinks["cups_before"] - 1
drinks["profit_change"] = drinks["profit_pm_after"] / drinks["profit_pm_before"] - 1
print("Per drink:")
print(drinks.round(2), "\n")

mocha_cost_hit = drinks.loc["Mocha", "cups_after"] * (
    prices.loc["Mocha", "cost_jul_sep"] - prices.loc["Mocha", "cost_jan_jun"]
)
print(f"Monthly profit lost to the Mocha cost increase: ${mocha_cost_hit:,.0f}")
print(f"Q3 monthly profit without it: ${overall.loc[AFTER, 'profit_per_month'] + mocha_cost_hit:,.0f}\n")

peak = hours[hours["hour"].isin([8, 9])]["orders"].sum() / hours["orders"].sum()
print(f"Share of orders between 8 and 10am: {peak:.0%}")


# ---------- Charts ----------
def grouped_bar(df_before, df_after, title, ylabel, fname, fmt="{:.0f}"):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = range(len(df_before))
    w = 0.38
    b1 = ax.bar([i - w / 2 for i in x], df_before, w, label=BEFORE, color=COLORS[BEFORE])
    b2 = ax.bar([i + w / 2 for i in x], df_after, w, label=AFTER, color=COLORS[AFTER])
    for bars in (b1, b2):
        ax.bar_label(bars, labels=[fmt.format(v) for v in bars.datavalues], fontsize=8, padding=2)
    ax.set_xticks(list(x), df_before.index)
    ax.set_title(title, loc="left", fontsize=12)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / fname, dpi=150)
    plt.close(fig)


grouped_bar(drinks["profit_pm_before"], drinks["profit_pm_after"],
            "Average monthly profit by drink: only Mocha earns more", "$ per month",
            "profit_per_month_by_drink.png")
grouped_bar(drinks["margin_before"] * 100, drinks["margin_after"] * 100,
            "Profit margin by drink: Mocha falls from 80% to 50%", "Margin %",
            "margin_by_drink.png", fmt="{:.0f}%")

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(monthly["month"].str[:3], monthly["cups_sold"], marker="o", color="#1f77d0", label="Cups sold")
ax2 = ax.twinx()
ax2.plot(monthly["month"].str[:3], monthly["profit"], marker="s", color="#e07b39", label="Profit ($)")
ax.axvline(5.5, color="grey", ls="--", lw=1)
ax.text(5.4, 0.55, "20% price cut", fontsize=9, color="grey", ha="right",
        transform=ax.get_xaxis_transform())
ax.set_title("Volume jumped 45% after the price cut, profit stayed flat", loc="left", fontsize=12)
ax.set_ylabel("Cups sold")
ax2.set_ylabel("Profit ($)")
ax2.set_ylim(0, monthly["profit"].max() * 1.3)
fig.legend(loc="lower right", frameon=False, bbox_to_anchor=(0.9, 0.15))
ax.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "volume_vs_profit.png", dpi=150)
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.5))
colors = ["#1f77d0" if h in (8, 9, 15, 16) else "#9ec5f8" for h in hours["hour"]]
bars = ax.bar(hours["hour"], hours["orders"], color=colors)
ax.bar_label(bars, fontsize=8, padding=2)
ax.set_xticks(hours["hour"], [f"{h}:00" for h in hours["hour"]], rotation=45)
ax.set_title("Orders by hour: 8-10am rush, second wave 3-5pm", loc="left", fontsize=12)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "orders_by_hour.png", dpi=150)
plt.close(fig)

print(f"\nCharts written to {OUT.relative_to(ROOT)}/")
