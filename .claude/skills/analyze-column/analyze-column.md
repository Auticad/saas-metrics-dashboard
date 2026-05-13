  1 ---
  2 name: analyze-column
  3 description: Analyze a specific column from the CSV dataset. Use when the user asks
  4   about a column's statistics, distribution, outliers, or data quality.
  5   Also use when the user says "analyze", "describe", or "profile" a column.
  6 ---
  7 Read `saas_metrics_*.csv` and provide a complete statistical analysis of
  8 the column specified by the user.
  9 
 11 Include:
 12 1. **Data type and unique value count**
 13 2. **Min, max, mean, median, std deviation** (if numeric)
 14 3. **Distribution shape** - is it normal, skewed, bimodal?
 15 4. **Outliers or anomalies** - flag anything unusual
 16 5. **ASCII histogram** (if numeric, 10 bins)
 17 6. **Business interpretation** - what does this column tell us about the business?
 18 
 19 Always end with: "💡 Suggested next step:" and recommend a follow-up analysis.