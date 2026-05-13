"""
tools/generate_excel.py
────────────────────────
Generates output/saas_workbook.xlsx with three sheets:
  1. "Raw Data"  — full CSV, auto-filter, styled headers, alternating rows
  2. "Summary"   — MRR pivot (months × plans), totals row
  3. "Charts"    — native Excel line chart referencing the Summary sheet

Run from project root:
    python tools/generate_excel.py
"""

import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference
from openpyxl.utils import get_column_letter

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "data", "saas_metrics_2025.csv")
OUT_DIR  = os.path.join(ROOT, "output")
OUT_PATH = os.path.join(OUT_DIR, "saas_workbook.xlsx")
os.makedirs(OUT_DIR, exist_ok=True)

MONTH_ORDER = ["January", "February", "March", "April", "May", "June"]

# ── Shared styles ─────────────────────────────────────────────────────────────
HEADER_FILL = PatternFill(fill_type="solid", fgColor="0B1629")   # dark navy
HEADER_FONT = Font(bold=True, color="FFFFFF", size=10)
TOTAL_FILL  = PatternFill(fill_type="solid", fgColor="1E3A5F")   # mid navy
TOTAL_FONT  = Font(bold=True, color="FFFFFF", size=10)
ALT_FILL    = PatternFill(fill_type="solid", fgColor="F4F7FC")   # light blue-grey
BOLD_FONT   = Font(bold=True, size=10)
BASE_FONT   = Font(size=10)
CENTRE      = Alignment(horizontal="center", vertical="center")
LEFT        = Alignment(horizontal="left",   vertical="center")
RIGHT       = Alignment(horizontal="right",  vertical="center")
NUM_FMT     = "#,##0"

def thin_border():
    s = Side(style="thin", color="CBD5E1")
    return Border(left=s, right=s, top=s, bottom=s)

def header_border():
    s = Side(style="medium", color="1DC9A4")   # mint bottom line
    t = Side(style="thin",   color="CBD5E1")
    return Border(left=t, right=t, top=t, bottom=s)

# ── Helper: auto-fit column widths ────────────────────────────────────────────
def auto_fit(ws):
    for col in ws.columns:
        max_len = max(
            (len(str(cell.value)) for cell in col if cell.value is not None),
            default=8,
        )
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 50)

# ── Helper: apply header style to a row ──────────────────────────────────────
def style_header_row(ws, row_num: int, n_cols: int):
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_num, column=c)
        cell.fill   = HEADER_FILL
        cell.font   = HEADER_FONT
        cell.border = header_border()
        cell.alignment = CENTRE


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 1 — Raw Data
# ═══════════════════════════════════════════════════════════════════════════════
def write_raw_data(wb: Workbook, df: pd.DataFrame):
    ws = wb.active
    ws.title = "Raw Data"

    # ── Header row ──
    headers = list(df.columns)
    ws.append(headers)
    style_header_row(ws, 1, len(headers))
    ws.row_dimensions[1].height = 22

    # ── Data rows ──
    for i, row in enumerate(df.itertuples(index=False), start=2):
        ws.append(list(row))
        fill = ALT_FILL if i % 2 == 0 else PatternFill()   # alt rows
        for c, cell in enumerate(ws[i], start=1):
            cell.font   = BASE_FONT
            cell.border = thin_border()
            cell.fill   = fill
            # Align: text left, numbers right
            if isinstance(cell.value, (int, float)):
                cell.alignment  = RIGHT
                cell.number_format = NUM_FMT
            else:
                cell.alignment = LEFT

    # ── Freeze header, auto-filter ──
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    auto_fit(ws)
    print("  Sheet 1 'Raw Data' written")


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 2 — Summary (MRR pivot)
# ═══════════════════════════════════════════════════════════════════════════════
def write_summary(wb: Workbook, df: pd.DataFrame) -> object:
    ws = wb.create_sheet("Summary")

    # ── Compute pivot: months × plans, values = sum(mrr_eur) ──
    pivot = (
        df.groupby(["month", "plan"], observed=True)["mrr_eur"]
        .sum()
        .unstack("plan")
        .reindex(MONTH_ORDER)
        .fillna(0)
        .astype(int)
    )
    # Ensure column order: Free, Silver, Gold
    for col in ["Free", "Silver", "Gold"]:
        if col not in pivot.columns:
            pivot[col] = 0
    pivot = pivot[["Free", "Silver", "Gold"]]
    pivot["Total"] = pivot.sum(axis=1)

    # ── Header ──
    headers = ["Month", "Free (€)", "Silver (€)", "Gold (€)", "Total (€)"]
    ws.append(headers)
    style_header_row(ws, 1, len(headers))
    ws.row_dimensions[1].height = 22

    # ── Month rows ──
    for i, (month, row) in enumerate(pivot.iterrows(), start=2):
        ws.append([month, row["Free"], row["Silver"], row["Gold"], row["Total"]])
        fill = ALT_FILL if i % 2 == 0 else PatternFill()
        for c, cell in enumerate(ws[i], start=1):
            cell.fill   = fill
            cell.border = thin_border()
            if c == 1:
                cell.font      = BOLD_FONT
                cell.alignment = LEFT
            else:
                cell.font          = BASE_FONT
                cell.alignment     = RIGHT
                cell.number_format = NUM_FMT

    # ── Totals row ──
    n_data = len(pivot)
    total_row = n_data + 2   # 1-indexed, after header + data
    totals = ["TOTAL"] + [int(pivot[col].sum()) for col in ["Free", "Silver", "Gold", "Total"]]
    ws.append(totals)
    ws.row_dimensions[total_row].height = 20
    for c, cell in enumerate(ws[total_row], start=1):
        cell.fill   = TOTAL_FILL
        cell.font   = TOTAL_FONT
        cell.border = thin_border()
        if c == 1:
            cell.alignment = LEFT
        else:
            cell.alignment     = RIGHT
            cell.number_format = NUM_FMT

    ws.freeze_panes = "B2"
    auto_fit(ws)
    print("  Sheet 2 'Summary' written")
    return ws


# ═══════════════════════════════════════════════════════════════════════════════
# SHEET 3 — Charts
# ═══════════════════════════════════════════════════════════════════════════════
def write_charts(wb: Workbook, ws_summary, n_months: int):
    ws = wb.create_sheet("Charts")

    # Label
    ws["A1"] = "MRR trend chart — auto-generated from Summary sheet data"
    ws["A1"].font      = Font(bold=True, size=10, color="0B1629")
    ws["A1"].alignment = LEFT

    # ── LineChart referencing Summary sheet ──
    chart = LineChart()
    chart.title  = "MRR Trend by Plan (EUR)"
    chart.style  = 10
    chart.y_axis.title     = "MRR (EUR)"
    chart.x_axis.title     = "Month"
    chart.y_axis.numFmt    = '#,##0'
    chart.y_axis.majorGridlines = None   # cleaner look
    chart.width  = 22
    chart.height = 13

    # Data: columns B–D (Free, Silver, Gold) of Summary, rows 1–7 (header + 6 months)
    data = Reference(
        ws_summary,
        min_col=2, max_col=4,         # Free, Silver, Gold (not Total)
        min_row=1, max_row=n_months + 1,   # row 1 = header with series names
    )
    chart.add_data(data, titles_from_data=True)

    # Categories: column A (month names), rows 2–7
    cats = Reference(ws_summary, min_col=1, min_row=2, max_row=n_months + 1)
    chart.set_categories(cats)

    # Series styling (matches dashboard colours)
    SERIES_COLORS = ["94A3B8", "6366F1", "F59E0B"]   # Free, Silver, Gold
    for i, series in enumerate(chart.series):
        series.graphicalProperties.line.solidFill  = SERIES_COLORS[i]
        series.graphicalProperties.line.width      = 25000   # ~2pt in EMUs
        series.marker.symbol  = "circle"
        series.marker.size    = 6
        series.marker.graphicalProperties.solidFill  = SERIES_COLORS[i]
        series.marker.graphicalProperties.line.solidFill = SERIES_COLORS[i]

    ws.add_chart(chart, "B3")
    print("  Sheet 3 'Charts' written")


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════
def load_data() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH)
    df["month"] = pd.Categorical(df["month"], categories=MONTH_ORDER, ordered=True)
    return df

def main():
    print(f"Reading  → {CSV_PATH}")
    df = load_data()

    wb = Workbook()
    write_raw_data(wb, df)
    ws_summary = write_summary(wb, df)
    write_charts(wb, ws_summary, n_months=len(MONTH_ORDER))

    wb.save(OUT_PATH)
    print(f"Saved    → {OUT_PATH}")

if __name__ == "__main__":
    main()
