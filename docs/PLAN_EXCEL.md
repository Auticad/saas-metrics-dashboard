# generate_excel.py — Implementation Plan

## Context
Create `tools/generate_excel.py` that reads `data/saas_metrics_2025.csv` (54 rows, 15 cols,
6 months × 3 plans × 3 regions) and produces `output/saas_workbook.xlsx` with 3 styled sheets.
openpyxl is not yet installed; requirements.txt must be updated. No generate_excel.py exists yet.

---

## Output: `output/saas_workbook.xlsx`

### Sheet 1 — "Raw Data"
- Write all 54 CSV rows verbatim (all 15 columns)
- Header row: dark navy fill (`0B1629`), white bold text, font size 10
- Auto-filter on entire header row (`ws.auto_filter.ref = ws.dimensions`)
- Auto-fit column widths: iterate each column, measure max string length, set `column_dimensions[letter].width = max_len + 4`
- Alternating row fill: white and `F4F7FC` for readability

### Sheet 2 — "Summary" (MRR Pivot)
- Pandas aggregation: `df.groupby(['month','plan'])['mrr_eur'].sum().unstack('plan').reindex(MONTH_ORDER)`
- Columns: Month | Free | Silver | Gold | Total (row sum)
- Header row: same dark navy + white bold style
- Month column: bold, left-aligned
- Numeric cells: number format `#,##0` (EUR integers)
- Totals row at bottom: bold, light navy fill (`1E3A5F`), white text
- Auto-fit column widths

### Sheet 3 — "Charts"
- Embed one native Excel LineChart referencing Summary sheet data
- 3 series: Free, Silver, Gold (columns B–D of Summary, rows 2–7)
- Categories: month names from Summary column A (rows 2–7)
- Chart title: "MRR Trend by Plan (EUR)"
- Axis labels: Y = "MRR (EUR)", X = "Month"
- Place chart at cell B2, size 20cm × 12cm (`chart.width = 20`, `chart.height = 12`)
- Add a brief label in A1: "MRR trend chart auto-generated from Summary sheet"

---

## Key openpyxl APIs

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill(fill_type="solid", fgColor="0B1629")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=10)
TOTAL_FILL  = PatternFill(fill_type="solid", fgColor="1E3A5F")
ALT_FILL    = PatternFill(fill_type="solid", fgColor="F4F7FC")
NUM_FMT     = '#,##0'

def auto_fit(ws):
    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 50)
```

---

## File Structure Changes

```
tools/
  generate_excel.py        ← NEW
output/
  saas_workbook.xlsx       ← generated output
requirements.txt           ← add openpyxl>=3.1
```

---

## Implementation Steps

0. Save a copy of this plan to `docs/PLAN_EXCEL.md`
1. `pip install openpyxl` and add `openpyxl>=3.1` to `requirements.txt`
2. Script structure:
   - `ROOT` / `CSV_PATH` / `OUT_PATH` constants (same pattern as generate_report_pdf.py)
   - `load_data()` → returns typed DataFrame with ordered month Categorical
   - `write_raw_data(wb, df)` → Sheet 1
   - `write_summary(wb, df)` → Sheet 2, returns ws reference
   - `write_charts(wb, ws_summary, n_months)` → Sheet 3
   - `main()` → orchestrate, print confirmation
3. Run: `python tools/generate_excel.py`

---

## Critical Files

- `tools/generate_excel.py` — new file to create
- `requirements.txt` — add openpyxl>=3.1
- `data/saas_metrics_2025.csv` — source data (54 rows × 15 cols)
- Reference pattern: `tools/generate_report_pdf.py:142` (load_and_filter function)

---

## Verification

1. `pip install openpyxl && python tools/generate_excel.py` exits with code 0
2. `output/saas_workbook.xlsx` exists and is non-empty
3. Open in Excel/LibreOffice: 3 sheets present — "Raw Data", "Summary", "Charts"
4. Raw Data: 54 data rows + 1 header = 55 rows; auto-filter arrows visible; headers dark navy
5. Summary: 6 month rows + header + totals row = 8 rows; Gold Jan = 42,300 (20400+15600+6300)
6. Charts sheet: line chart visible with 3 series (Free, Silver, Gold); title correct
