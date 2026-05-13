  1 ---
  2 name: quick-chart
  3 description: Generate a quick chart for a column or two columns from the CSV dataset.
  4   Use when the user asks for a chart, plot, graph, visualization, or comparison.
  5 ---
  6 Read `saas_metrics_*.csv` and generate a chart based on the user's request.
  7 
	Before building, consult `references/chart-style-guide.md` for styling rules.
	
  8 Include:
  9 1. **Chart type** - appropriate for the data (histogram, bar chart, line chart, scatter
 10 plot, etc.)
 11 2. **Axes labels and title**
 12 3. **Legend** (if comparing multiple columns)
 13 4. **Brief interpretation** - what the chart shows
 14 
 15 ## Workflow
 16 1. Parse the user's request to identify: metric, grouping, time range
 17 2. Choose the best chart type (line, bar, heatmap, scatter, etc.)
 18 3. Write a Python script using Plotly
 19 4. Save to charts/ directory as interactive HTML
 20 5. Run the script and confirm the output path
 21 
 22 Always end with: "💡 Suggested next step:" and recommend a follow-up analysis.