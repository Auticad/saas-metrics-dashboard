"""
SaaS Metrics Dashboard
Generates 4 charts from saas_metrics_2025.csv and saves them to docs/charts/
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import numpy as np

# ── Config ──────────────────────────────────────────────────────────────────
DATA_PATH = "data/saas_metrics_2025.csv"
OUT_DIR = "docs/charts"
DPI = 300
MONTH_ORDER = ["January", "February", "March", "April", "May", "June"]
MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]

PLAN_COLORS = {"Free": "#94a3b8", "Silver": "#6366f1", "Gold": "#f59e0b"}
REGION_COLORS = {
    "Europe": "#3b82f6",
    "North America": "#10b981",
    "Asia Pacific": "#f97316",
}

os.makedirs(OUT_DIR, exist_ok=True)

# ── Load & prepare data ──────────────────────────────────────────────────────
df = pd.read_csv(DATA_PATH)
df["month"] = pd.Categorical(df["month"], categories=MONTH_ORDER, ordered=True)
df["churn_rate"] = df["churned_users"] / df["active_users"]

# ── Aggregations ─────────────────────────────────────────────────────────────
mrr = (
    df.groupby(["month", "plan"], observed=True)["mrr_eur"]
    .sum()
    .unstack("plan")
    .reindex(MONTH_ORDER)
)

signups = (
    df.groupby(["month", "region"], observed=True)["new_signups"]
    .sum()
    .unstack("region")
    .reindex(MONTH_ORDER)
)

churn = (
    df.groupby(["plan", "region"], observed=True)["churn_rate"]
    .mean()
    .unstack("region")
)

feat_cols = ["feature_usage_ai_chat", "feature_usage_voice", "feature_usage_translation"]
feat_labels = ["AI Chat", "Voice", "Translation"]
heatmap_raw = (
    df.groupby("month", observed=True)[feat_cols]
    .sum()
    .reindex(MONTH_ORDER)
    .T
)
heatmap_raw.index = feat_labels
heatmap_norm = heatmap_raw.div(heatmap_raw.max(axis=1), axis=0) * 100


# ── Shared style ──────────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family": "sans-serif",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
    "figure.facecolor": "white",
    "axes.facecolor": "#f8fafc",
})


def save(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    print(f"  Saved {path}")
    plt.close(fig)


# ─────────────────────────────────────────────────────────────────────────────
# Chart 1: MRR Trend
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))

for plan in ["Free", "Silver", "Gold"]:
    if plan in mrr.columns:
        vals = mrr[plan].values
        color = PLAN_COLORS[plan]
        ax.plot(MONTH_LABELS, vals, color=color, linewidth=2.5, marker="o",
                markersize=5, label=plan)
        ax.fill_between(MONTH_LABELS, vals, alpha=0.12, color=color)

ax.set_title("Monthly Recurring Revenue (MRR) by Plan", fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Month", fontsize=11)
ax.set_ylabel("MRR (EUR)", fontsize=11)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x/1000:.0f}K" if x >= 1000 else f"€{x:.0f}"))
ax.legend(title="Plan", framealpha=0.8)
ax.set_xlim(-0.3, 5.3)

save(fig, "01_mrr_trend.png")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 2: Signups by Region
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))

for region in ["Europe", "North America", "Asia Pacific"]:
    if region in signups.columns:
        vals = signups[region].values
        color = REGION_COLORS[region]
        ax.plot(MONTH_LABELS, vals, color=color, linewidth=2.5, marker="o",
                markersize=5, label=region)
        ax.fill_between(MONTH_LABELS, vals, alpha=0.10, color=color)

# Annotate Asia Pacific growth
apac = signups["Asia Pacific"].values
ax.annotate(
    "+83.6% growth\nJan → Jun",
    xy=(MONTH_LABELS[-1], apac[-1]),
    xytext=(4.5, apac[-1] + 200),
    fontsize=8.5,
    color=REGION_COLORS["Asia Pacific"],
    arrowprops=dict(arrowstyle="->", color=REGION_COLORS["Asia Pacific"], lw=1.2),
)

ax.set_title("New Signups by Region", fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Month", fontsize=11)
ax.set_ylabel("New Signups", fontsize=11)
ax.legend(title="Region", framealpha=0.8)
ax.set_xlim(-0.3, 5.3)

save(fig, "02_signups_by_region.png")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 3: Churn Rate Comparison (Grouped Bar)
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))

plans = ["Free", "Silver", "Gold"]
regions = ["Europe", "North America", "Asia Pacific"]
x = np.arange(len(plans))
bar_width = 0.25
offsets = [-bar_width, 0, bar_width]

for i, region in enumerate(regions):
    vals = [churn.loc[p, region] * 100 if region in churn.columns else 0 for p in plans]
    bars = ax.bar(x + offsets[i], vals, width=bar_width * 0.9,
                  color=REGION_COLORS[region], label=region, alpha=0.88)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                f"{val:.1f}%", ha="center", va="bottom", fontsize=7.5)

# Mean churn reference line
mean_churn = df["churn_rate"].mean() * 100
ax.axhline(mean_churn, color="#ef4444", linestyle="--", linewidth=1.5,
           label=f"Dataset mean ({mean_churn:.1f}%)")

ax.set_title("Average Churn Rate by Plan and Region", fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Plan", fontsize=11)
ax.set_ylabel("Churn Rate (%)", fontsize=11)
ax.set_xticks(x)
ax.set_xticklabels(plans, fontsize=11)
ax.legend(framealpha=0.8)

save(fig, "03_churn_rate.png")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 4: Feature Usage Heatmap
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 4))

sns.heatmap(
    heatmap_norm,
    ax=ax,
    cmap="Blues",
    annot=heatmap_raw.values,
    fmt=".0f",
    linewidths=0.5,
    linecolor="#e2e8f0",
    cbar_kws={"label": "Normalized usage (0–100 per feature)", "shrink": 0.8},
    xticklabels=MONTH_LABELS,
    yticklabels=feat_labels,
    annot_kws={"size": 9},
)

ax.set_title("Feature Usage Heatmap (row-normalized)", fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel("Month", fontsize=11)
ax.set_ylabel("Feature", fontsize=11)
ax.tick_params(axis="x", rotation=0)
ax.tick_params(axis="y", rotation=0)

save(fig, "04_feature_heatmap.png")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 0: Combined 2×2 Overview
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle("SaaS Metrics Dashboard — Jan–Jun 2025", fontsize=16, fontweight="bold", y=1.01)

# -- Top-left: MRR Trend --
ax = axes[0, 0]
for plan in ["Free", "Silver", "Gold"]:
    if plan in mrr.columns:
        vals = mrr[plan].values
        color = PLAN_COLORS[plan]
        ax.plot(MONTH_LABELS, vals, color=color, linewidth=2, marker="o", markersize=4, label=plan)
        ax.fill_between(MONTH_LABELS, vals, alpha=0.10, color=color)
ax.set_title("MRR Trend by Plan", fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("MRR (EUR)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x/1000:.0f}K" if x >= 1000 else f"€{x:.0f}"))
ax.legend(title="Plan", fontsize=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(True, alpha=0.3, linestyle="--")

# -- Top-right: Signups by Region --
ax = axes[0, 1]
for region in ["Europe", "North America", "Asia Pacific"]:
    if region in signups.columns:
        vals = signups[region].values
        color = REGION_COLORS[region]
        ax.plot(MONTH_LABELS, vals, color=color, linewidth=2, marker="o", markersize=4, label=region)
        ax.fill_between(MONTH_LABELS, vals, alpha=0.10, color=color)
ax.set_title("New Signups by Region", fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("New Signups")
ax.legend(title="Region", fontsize=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(True, alpha=0.3, linestyle="--")

# -- Bottom-left: Churn Rate --
ax = axes[1, 0]
x = np.arange(len(plans))
for i, region in enumerate(regions):
    vals = [churn.loc[p, region] * 100 if region in churn.columns else 0 for p in plans]
    ax.bar(x + offsets[i], vals, width=bar_width * 0.9,
           color=REGION_COLORS[region], label=region, alpha=0.88)
ax.axhline(mean_churn, color="#ef4444", linestyle="--", linewidth=1.2,
           label=f"Mean ({mean_churn:.1f}%)")
ax.set_title("Avg Churn Rate by Plan & Region", fontweight="bold")
ax.set_xlabel("Plan")
ax.set_ylabel("Churn Rate (%)")
ax.set_xticks(x)
ax.set_xticklabels(plans)
ax.legend(fontsize=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(True, alpha=0.3, linestyle="--", axis="y")

# -- Bottom-right: Heatmap --
ax = axes[1, 1]
sns.heatmap(
    heatmap_norm,
    ax=ax,
    cmap="Blues",
    annot=heatmap_raw.values,
    fmt=".0f",
    linewidths=0.4,
    linecolor="#e2e8f0",
    cbar_kws={"label": "Normalized (0–100)", "shrink": 0.8},
    xticklabels=MONTH_LABELS,
    yticklabels=feat_labels,
    annot_kws={"size": 8},
)
ax.set_title("Feature Usage Heatmap", fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Feature")
ax.tick_params(axis="x", rotation=0)
ax.tick_params(axis="y", rotation=0)

plt.tight_layout()
save(fig, "00_dashboard_overview.png")

print("\nDone. Charts saved to docs/charts/")
