# Mekong Brew: Did the 20% Price Cut Pay Off?

A Power BI and Python case study of nine months (January–September) of sales at a coffee shop.
In July, every drink got 20% cheaper. The shop sold far more coffee, but did it make more money?

![Price Change Impact page](images/report/03-price-change-impact.png)

## TL;DR

| | Jan–Jun (avg/month) | Jul–Sep (avg/month) | Change |
|---|---:|---:|---:|
| Cups sold | 1,072 | 1,558 | **+45%** |
| Revenue | $2,755 | $3,393 | **+23%** |
| Profit | $2,168 | $2,162 | **≈ 0%** |
| Profit margin | 78.7% | 63.7% | **−15 pts** |

**The shop got 45% busier and earned the same profit.**

The price cut itself worked. A cost increase on one drink, Mocha, quietly cancelled the gain.

## Key insights

1. **Busier, not richer.** After July, volume rose 45% and revenue rose 23%. Monthly profit stayed flat at about $2,160, so staff now serve roughly half as many cups again for the same money.

2. **The Mocha cost doubling cancelled the gain.** In July, Mocha's cost per cup went from $0.70 to $1.40 while its price fell from $3.50 to $2.80. Its margin dropped from **80% to 50%**. That costs about **$338 a month**. Without it, Q3 profit would have been about **$2,500 a month (+15%)**.

3. **Customers moved toward the least profitable drink.** Mocha volume grew **+145%** (197 to 483 cups a month), while other drinks grew only 11–34%. Mocha still makes the most total profit, but only through volume.

4. **Cappuccino lost the most from the discount.** Its volume grew only 11%, so monthly profit fell **18%**.

5. **The boost may be fading.** Cups sold peaked in August (1,617) and fell 8% in September.

6. **Two daily peaks.** 8–10am brings **28%** of all orders, and there's a second wave from 3 to 5pm (`OrderHour`).

![Volume vs profit](images/charts/volume_vs_profit.png)
![Profit per month by drink](images/charts/profit_per_month_by_drink.png)

## Recommendations

- **Fix Mocha first.** Renegotiate the ingredient cost or bring the price back to about $3.20. This recovers most of the lost margin.
- **Bring back the old Cappuccino price.** The discount bought the least extra volume there.
- **Watch Q4 volume.** If it keeps falling, the 20% cut is giving away margin without lasting growth.
- **Staff for the peaks.** Plan the most staff for 8–10am and 3–5pm.

## Data-model fixes made along the way

| Issue | Fix |
|---|---|
| The "Customers" KPI counted rows (cups), showing 11,102 | Switched to a distinct count of `OrderID`: **7,093 orders**, 1.57 cups per order |
| Profit Margin % showed `0.73` | Set the measure to percentage format: **73.00%** |
| The "Sales by Drink" funnel actually counted cups | Renamed it to **Cups Sold by Drink** |

All measures and the `Period` column are in [`dax/measures.dax`](dax/measures.dax).

## Report pages

| Overview | September detail |
|---|---|
| ![Overview](images/report/01-overview.png) | ![September](images/report/02-september-detail.png) |

## Reproduce the numbers

```bash
pip install -r requirements.txt
python analysis/analysis.py
```

The script prints every figure in this README and regenerates the charts in `images/charts/`.

## Repository layout

```
data/       Summary tables extracted from the Power BI model (monthly, per drink, per hour, price list)
dax/        DAX measures and calculated column used in the report
analysis/   Python script that reproduces the analysis and charts
images/     Report screenshots and generated charts
```

**About the data:** The CSVs are aggregates taken from the published Power BI report. The raw order-level table is not included in this repo.

## Tools

Power BI (semantic model, DAX, report design) · Python (pandas, matplotlib)

---

Built by **Nuon Visessvitia (Tia)**, Information Systems & Data Analytics, American University of Phnom Penh.
