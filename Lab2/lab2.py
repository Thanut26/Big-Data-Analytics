import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ==============================================================================
# Step 2 - Data Preparation (ETL: Extract, Transform, Load)
# ==============================================================================
# EXTRACT: load CSV with keep_default_na=False to preserve "None" strings
df = pd.read_csv(
    "retail_analytics.csv",
    parse_dates=["TransactionDate"],
    keep_default_na=False
)

# TRANSFORM: derive time features
df["Year"] = df["TransactionDate"].dt.year
df["Month"] = df["TransactionDate"].dt.month
df["Quarter"] = df["TransactionDate"].dt.quarter.map({1: "Q1", 2: "Q2", 3: "Q3", 4: "Q4"})

# TRANSFORM: flag low-profit transactions (bottom 25th percentile)
profit_q25 = df["Profit"].quantile(0.25)  # = $663.23
df["LowProfit"] = (df["Profit"] < profit_q25).astype(int)

# ==============================================================================
# Step 3 - Descriptive Analytics: What Happened?
# ==============================================================================
# Revenue & Profit by Region
region_stats = df.groupby("Region").agg(
    TotalRevenue=("Revenue", "sum"),
    TotalProfit=("Profit", "sum"),
    AvgMarginPct=("ProfitMarginPct", "mean"),
    Transactions=("TransactionID", "count")
).sort_values("TotalRevenue", ascending=False)
print("--- Revenue & Profit by Region ---")
print(region_stats, "\n")

# Revenue by Product Category
cat_stats = df.groupby("ProductCategory").agg(
    TotalRevenue=("Revenue", "sum"),
    TotalUnits=("UnitsSold", "sum"),
    AvgPrice=("UnitPrice", "mean")
).sort_values("TotalRevenue", ascending=False)
print("--- Revenue by Product Category ---")
print(cat_stats, "\n")

# Overall Business Summary
print("--- Overall Business Summary ---")
print(f"Total Revenue     : ${df['Revenue'].sum():>14,.2f}")
print(f"Avg Profit Margin : {df['ProfitMarginPct'].mean():>8.1f}%")
print(f"Avg Satisfaction  : {df['SatisfactionScore'].mean():>8.2f} / 5.0\n")

# ==============================================================================
# Step 4 - Diagnostic Analytics: Why Did It Happen?
# ==============================================================================
# Flag low-profit rows (bottom 25th percentile)
profit_q25 = df["Profit"].quantile(0.25)
df["LowProfit"] = (df["Profit"] < profit_q25).astype(int)

# Compare low-profit vs normal-profit characteristics
lp_stats = df.groupby("LowProfit")[
    ["Revenue", "Profit", "ProfitMarginPct", "DiscountPct", "ReturnRate", "DaysToShip"]
].mean().round(3)
print("--- Low-Profit vs Normal-Profit Comparison ---")
print(lp_stats, "\n")

# Promotion Type vs Profit (Root Cause)
promo_profit = df.groupby("PromotionType").agg(
    AvgProfit=("Profit", "mean"),
    AvgDiscount=("DiscountPct", "mean"),
    LowProfitRate=("LowProfit", "mean"),
    Count=("TransactionID", "count")
).sort_values("AvgProfit", ascending=False)
print("--- Promotion Type Analysis ---")
print(promo_profit, "\n")

# Outlier Detection (IQR Method)
Q1, Q3 = df["Revenue"].quantile([0.25, 0.75])
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR  # lower fence
upper = Q3 + 1.5 * IQR  # upper fence
outliers = df[(df["Revenue"] < lower) | (df["Revenue"] > upper)]
print(f"Outliers: {len(outliers)} transactions")

# ==============================================================================
# Step 5 - Visualisation Dashboard
# ==============================================================================
fig, axes = plt.subplots(3, 3, figsize=(16, 12))

# 1. Horizontal bar: Revenue by Region (Descriptive)
axes[0, 0].barh(region_stats.index, region_stats["TotalRevenue"])
axes[0, 0].invert_yaxis()
axes[0, 0].set_title("Descriptive: Total Revenue by Region")
axes[0, 0].set_xlabel("Revenue ($)")
axes[0, 0].set_ylabel("Region")

# 2. Horizontal bar: Top 6 Categories (Descriptive)
top6 = cat_stats.head(6)
axes[0, 1].barh(top6.index, top6["TotalRevenue"])
axes[0, 1].invert_yaxis()
axes[0, 1].set_title("Descriptive: Revenue by Product Category (Top 6)")
axes[0, 1].set_xlabel("Revenue ($)")
axes[0, 1].set_ylabel("ProductCategory")

# 3. Pie chart: Satisfaction distribution (Descriptive)
sat_counts = df["SatisfactionScore"].value_counts().sort_index(ascending=False)
axes[0, 2].pie(sat_counts, labels=sat_counts.index, autopct="%1.0f%%")
axes[0, 2].set_title("Descriptive: Customer Satisfaction Distribution")

# 4. Line chart: Monthly Revenue Trend 2022 vs 2023 (Descriptive)
monthly = df.groupby(["Year", "Month"])["Revenue"].sum().unstack(level=0)
for year in monthly.columns:
    axes[1, 0].plot(monthly.index, monthly[year], marker="o", label=year)
axes[1, 0].set_title("Descriptive: Monthly Revenue Trend (2022 vs 2023)")
axes[1, 0].set_xlabel("Month")
axes[1, 0].set_ylabel("Revenue ($)")
axes[1, 0].legend()

# 5. Bar: Avg Profit by Promotion Type red=worst (Diagnostic)
colors = ["red" if idx == promo_profit["AvgProfit"].idxmin() else "green" for idx in promo_profit.index]
axes[1, 1].barh(promo_profit.index, promo_profit["AvgProfit"], color=colors)
axes[1, 1].invert_yaxis()
axes[1, 1].set_title("Diagnostic: Avg Profit by Promotion Type")
axes[1, 1].set_xlabel("Avg Profit ($)")
axes[1, 1].set_ylabel("PromotionType")

# 6. Bar: Low-Profit Rate by Customer Segment (Diagnostic)
seg_lp = df.groupby("CustomerSegment")["LowProfit"].mean() * 100
axes[1, 2].bar(seg_lp.index, seg_lp.values)
axes[1, 2].set_title("Diagnostic: Low-Profit Rate by Segment (%)")
axes[1, 2].set_xlabel("CustomerSegment")
axes[1, 2].set_ylabel("Low-Profit Rate (%)")

# 7. Scatter: Discount Rate vs Profit, red dots=low profit (Diagnostic)
normal = df[df["LowProfit"] == 0]
low = df[df["LowProfit"] == 1]
axes[2, 0].scatter(normal["DiscountPct"], normal["Profit"], color="green", alpha=0.5)
axes[2, 0].scatter(low["DiscountPct"], low["Profit"], color="red", alpha=0.7)
axes[2, 0].set_title("Diagnostic: Discount Rate vs Profit (red=low profit)")
axes[2, 0].set_xlabel("Discount %")
axes[2, 0].set_ylabel("Profit ($)")

# 8. Bar: Avg Satisfaction by Channel (Diagnostic)
chan_sat = df.groupby("Channel")["SatisfactionScore"].mean()
axes[2, 1].bar(chan_sat.index, chan_sat.values)
axes[2, 1].set_ylim(0, 5)
axes[2, 1].set_title("Diagnostic: Avg Satisfaction by Channel")
axes[2, 1].set_xlabel("Channel")
axes[2, 1].set_ylabel("Avg Score (1-5)")

# ปิดช่องที่ 9 ที่ไม่ได้ใช้งาน
axes[2, 2].axis("off")

plt.tight_layout()
plt.show()