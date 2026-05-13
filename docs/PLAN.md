# SaaS Metrics Dashboard — Implementation Plan

## Context
The user has a SaaS metrics CSV (54 rows, Jan–Jun 2025, 3 plans × 3 regions) and wants to build a 4-chart analytics dashboard using **Python + matplotlib**. Charts will be generated as static PNG files saved to `docs/charts/`.

**Goal:** Python script that reads the CSV and produces 4 publication-quality charts, saved to a `docs/` folder.

---

## Tech Stack
**Python + matplotlib + pandas**

- `pandas` — CSV loading, groupby aggregations, pivot tables
- `matplotlib` — all 4 chart types (line, bar, heatmap via `imshow`)
- `seaborn` (optional) — cleaner heatmap styling via `sns.heatmap`
- No web server, no build step, no CDN dependencies

---

## File Structure

```
saas-dashboard-project/
├── data/
│   └── saas_metrics_2025.csv       # Source data
├── docs/
│   ├── PLAN.md                     # This file
│   └── charts/
│       ├── 00_dashboard_overview.png
│       ├── 01_mrr_trend.png
│       ├── 02_signups_by_region.png
│       ├── 03_churn_rate.png
│       └── 04_feature_heatmap.png
├── dashboard.py                    # Main script: generates all 4 charts
└── requirements.txt                # pandas, matplotlib, seaborn
```

---

## Chart Specifications

### Chart 1: MRR Trend (Line)
- **Data:** Group by `month` × `plan`, sum `mrr_eur`
- **Type:** `ax.plot()` — one line per plan
- **X:** Month labels (Jan–Jun) | **Y:** MRR in EUR (€K formatted)
- **Colors:** Free `#94a3b8`, Silver `#6366f1`, Gold `#f59e0b`
- **Extras:** Filled area `ax.fill_between()` at 15% alpha, grid lines, legend

### Chart 2: Signups by Region (Line)
- **Data:** Group by `month` × `region`, sum `new_signups`
- **Type:** `ax.plot()` — one line per region
- **X:** Months | **Y:** Count
- **Colors:** Europe `#3b82f6`, North America `#10b981`, Asia Pacific `#f97316`
- **Extras:** Annotate Asia Pacific peak with "+83.6% growth Jan→Jun"

### Chart 3: Churn Rate Comparison (Grouped Bar)
- **Data:** `churned_users / active_users` per plan × region, averaged across all months
- **Type:** `ax.bar()` with manual x-offset per region group
- **X:** Plans (Free / Silver / Gold) | **Y:** Churn rate %
- **Groups:** 3 bars per plan (one per region), region colors match Chart 2
- **Extras:** Horizontal dashed line at dataset mean churn rate

### Chart 4: Feature Usage Heatmap (Matrix)
- **Data:** Pivot table — rows = 3 features, columns = months; values = sum of usage
- **Normalization:** Row-wise min-max (0–100) so features are comparable
- **Type:** `sns.heatmap()` with `cmap='Blues'`
- **X:** Months Jan–Jun | **Y:** AI Chat / Voice / Translation
- **Extras:** Cell annotations showing raw count values

---

## Data Transformation (pandas)

```python
df = pd.read_csv('data/saas_metrics_2025.csv')
month_order = ['January','February','March','April','May','June']

# Chart 1
mrr = df.groupby(['month','plan'])['mrr_eur'].sum().unstack()

# Chart 2
signups = df.groupby(['month','region'])['new_signups'].sum().unstack()

# Chart 3
df['churn_rate'] = df['churned_users'] / df['active_users']
churn = df.groupby(['plan','region'])['churn_rate'].mean().unstack()

# Chart 4
feat_cols = ['feature_usage_ai_chat','feature_usage_voice','feature_usage_translation']
heatmap_data = df.groupby('month')[feat_cols].sum().T
heatmap_norm = heatmap_data.div(heatmap_data.max(axis=1), axis=0) * 100
```

---

## Verification

1. `pip install -r requirements.txt && python dashboard.py` — runs without errors
2. `docs/charts/` contains 5 PNG files (4 individual + 1 overview)
3. Chart 1 Gold January MRR = €42,300 (sum: 20,400 + 15,600 + 6,300)
4. Chart 2 Asia Pacific June signups = 1,045 (780 + 195 + 70)
5. Chart 4 heatmap rows sum-normalized: AI Chat max cell = 100
6. All charts have titles, axis labels, legends, and readable font sizes
