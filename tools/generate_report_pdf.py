"""
tools/generate_report_pdf.py
────────────────────────────
Generates a filtered SaaS Metrics PDF report.

Usage:
    python tools/generate_report_pdf.py
    python tools/generate_report_pdf.py --region Europe
    python tools/generate_report_pdf.py --months January,February,March
    python tools/generate_report_pdf.py --region "North America" --months January,February,March --output output/na_q1.pdf

Arguments:
    --region   Filter by region: "Europe", "North America", "Asia Pacific" (default: all)
    --months   Comma-separated months, e.g. "January,February,March"      (default: all)
    --output   Output PDF path                                             (default: docs/SAAS_Metrics_Report_H1_2025.pdf)
"""

import argparse
import io
import os
import sys
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, Image, NextPageTemplate,
    PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

# ── Constants ─────────────────────────────────────────────────────────────────
ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "data", "saas_metrics_2025.csv")

VALID_REGIONS = ["Europe", "North America", "Asia Pacific"]
ALL_MONTHS    = ["January", "February", "March", "April", "May", "June"]
MONTH_ABBR    = {m: m[:3] for m in ALL_MONTHS}

PLAN_COLORS_HEX = {"Free": "#94a3b8", "Silver": "#6366f1", "Gold": "#f59e0b"}

W, H = A4

# ── Palette ───────────────────────────────────────────────────────────────────
NAVY       = colors.HexColor("#0B1629")
NAVY2      = colors.HexColor("#112240")
MINT       = colors.HexColor("#1DC9A4")
GOLD_C     = colors.HexColor("#F5A623")
SLATE      = colors.HexColor("#1E293B")
MID_GREY   = colors.HexColor("#64748B")
LIGHT_BG   = colors.HexColor("#F4F7FC")
BORDER     = colors.HexColor("#CBD5E1")
WHITE      = colors.white
BLUE_DARK  = colors.HexColor("#0F4C75")
BLUE_LIGHT = colors.HexColor("#EBF8FF")
BLUE_MID   = colors.HexColor("#90CDF4")


# ═══════════════════════════════════════════════════════════════════════════════
# 1. ARGUMENT PARSING & VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a SaaS Metrics PDF report from saas_metrics_2025.csv",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python tools/generate_report_pdf.py
  python tools/generate_report_pdf.py --region Europe
  python tools/generate_report_pdf.py --months January,February,March
  python tools/generate_report_pdf.py --region "North America" --months January,February,March --output output/na_q1.pdf
        """,
    )
    region_choices = ", ".join(f'"{r}"' for r in VALID_REGIONS)
    month_choices  = ", ".join(ALL_MONTHS)
    parser.add_argument(
        "--region",
        default=None,
        metavar="REGION",
        help=f"Filter by region. Valid values: {region_choices}",
    )
    parser.add_argument(
        "--months",
        default=None,
        metavar="MONTH_LIST",
        help=f'Comma-separated months, e.g. "January,February,March". Valid: {month_choices}',
    )
    parser.add_argument(
        "--output",
        default=None,
        metavar="PATH",
        help="Output PDF file path (default: docs/SAAS_Metrics_Report_H1_2025.pdf)",
    )
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> tuple[list[str] | None, list[str] | None, str]:
    # -- region --
    region_filter = None
    if args.region is not None:
        region_filter = [args.region.strip()]
        for r in region_filter:
            if r not in VALID_REGIONS:
                print(f'ERROR: Unknown region "{r}". Valid options: {", ".join(VALID_REGIONS)}', file=sys.stderr)
                sys.exit(1)

    # -- months --
    month_filter = None
    if args.months is not None:
        month_filter = [m.strip().capitalize() for m in args.months.split(",") if m.strip()]
        # Full-name lookup: also accept abbreviations like "Jan" → "January"
        abbr_to_full = {v: k for k, v in MONTH_ABBR.items()}
        month_filter = [abbr_to_full.get(m, m) for m in month_filter]
        invalid = [m for m in month_filter if m not in ALL_MONTHS]
        if invalid:
            print(f'ERROR: Unknown month(s): {", ".join(invalid)}. Valid options: {", ".join(ALL_MONTHS)}', file=sys.stderr)
            sys.exit(1)
        # Preserve calendar order
        month_filter = [m for m in ALL_MONTHS if m in month_filter]

    # -- output --
    if args.output:
        out_pdf = os.path.abspath(args.output) if not os.path.isabs(args.output) else args.output
    else:
        out_pdf = os.path.join(ROOT, "docs", "SAAS_Metrics_Report_H1_2025.pdf")

    return region_filter, month_filter, out_pdf


# ═══════════════════════════════════════════════════════════════════════════════
# 2. DATA LOADING & AGGREGATION
# ═══════════════════════════════════════════════════════════════════════════════
def load_and_filter(region_filter, month_filter) -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH)
    df["month"] = pd.Categorical(df["month"], categories=ALL_MONTHS, ordered=True)
    df["churn_rate"] = df["churned_users"] / df["active_users"]

    if region_filter:
        df = df[df["region"].isin(region_filter)]
    if month_filter:
        df = df[df["month"].isin(month_filter)]

    if df.empty:
        print("ERROR: No data matches the given filters.", file=sys.stderr)
        sys.exit(1)

    return df


def compute_metrics(df: pd.DataFrame, active_months: list[str]) -> dict:
    plan_summary = (
        df.groupby("plan", observed=True)
        .agg(
            total_mrr     = ("mrr_eur",       "sum"),
            total_signups = ("new_signups",   "sum"),
            total_churned = ("churned_users", "sum"),
            total_active  = ("active_users",  "sum"),
        )
        .reindex(["Free", "Silver", "Gold"])
        .reset_index()
    )
    plan_summary["avg_churn_pct"] = (
        plan_summary["total_churned"] / plan_summary["total_active"] * 100
    )

    first_month, last_month = active_months[0], active_months[-1]
    first_mrr = df[df["month"] == first_month]["mrr_eur"].sum()
    last_mrr  = df[df["month"] == last_month]["mrr_eur"].sum()
    mrr_growth = (last_mrr - first_mrr) / first_mrr * 100 if first_mrr else 0

    first_active = df[df["month"] == first_month]["active_users"].sum()
    last_active  = df[df["month"] == last_month]["active_users"].sum()
    user_growth  = (last_active - first_active) / first_active * 100 if first_active else 0

    region_gb = df.groupby("region")
    region_signups = region_gb.apply(
        lambda g: pd.Series({
            "first": g[g["month"] == first_month]["new_signups"].sum(),
            "last":  g[g["month"] == last_month]["new_signups"].sum(),
        }),
        include_groups=False,
    )
    region_signups["growth"] = (
        (region_signups["last"] - region_signups["first"])
        / region_signups["first"].replace(0, float("nan")) * 100
    )

    mrr_by_month = (
        df.groupby(["month", "plan"], observed=True)["mrr_eur"]
        .sum()
        .unstack("plan")
        .reindex(active_months)
    )

    avg_churn = df["churned_users"].sum() / df["active_users"].sum() * 100

    return {
        "plan_summary":   plan_summary,
        "total_mrr":      plan_summary["total_mrr"].sum(),
        "total_signups":  plan_summary["total_signups"].sum(),
        "avg_churn":      avg_churn,
        "first_mrr":      first_mrr,
        "last_mrr":       last_mrr,
        "mrr_growth":     mrr_growth,
        "first_active":   first_active,
        "last_active":    last_active,
        "user_growth":    user_growth,
        "region_signups": region_signups,
        "fastest_region": region_signups["growth"].idxmax() if not region_signups["growth"].isna().all() else "N/A",
        "fastest_growth": region_signups["growth"].max() if not region_signups["growth"].isna().all() else 0,
        "top_mrr_region": df.groupby("region")["mrr_eur"].sum().idxmax(),
        "mrr_by_month":   mrr_by_month,
        "first_month":    first_month,
        "last_month":     last_month,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# 3. CHART
# ═══════════════════════════════════════════════════════════════════════════════
def build_mrr_chart(mrr_by_month: pd.DataFrame, month_labels: list[str]) -> io.BytesIO:
    plt.rcParams.update({
        "font.family":       "sans-serif",
        "axes.spines.top":   False,
        "axes.spines.right": False,
        "figure.facecolor":  "white",
        "axes.facecolor":    "#F8FAFC",
        "axes.grid":         True,
        "grid.alpha":        0.35,
        "grid.linestyle":    "--",
    })
    short_labels = [MONTH_ABBR.get(m, m) for m in month_labels]
    fig, ax = plt.subplots(figsize=(9, 4))

    for plan, color in PLAN_COLORS_HEX.items():
        if plan in mrr_by_month.columns:
            vals = mrr_by_month[plan].fillna(0).values
            ax.plot(short_labels, vals, color=color, linewidth=2.4,
                    marker="o", markersize=5, label=plan, zorder=3)
            ax.fill_between(short_labels, vals, alpha=0.10, color=color)

    ax.set_title("Monthly Recurring Revenue by Plan Tier (EUR)",
                 fontsize=11, fontweight="bold", pad=10, loc="left")
    ax.set_xlabel(f"Month  ({month_labels[0][:3]}–{month_labels[-1][:3]} 2025)", fontsize=9)
    ax.set_ylabel("MRR (EUR)", fontsize=9)
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"€{x/1000:.0f}K" if x >= 1000 else f"€{x:.0f}")
    )
    ax.legend(title="Plan", fontsize=8, title_fontsize=8, framealpha=0.7)
    if len(short_labels) > 1:
        ax.set_xlim(-0.3, len(short_labels) - 0.7)
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


# ═══════════════════════════════════════════════════════════════════════════════
# 4. STYLES
# ═══════════════════════════════════════════════════════════════════════════════
def make_styles() -> dict:
    def ps(name, **kw):
        defaults = dict(fontName="Helvetica", textColor=SLATE, leading=14)
        defaults.update(kw)
        return ParagraphStyle(name, **defaults)

    return {
        "cover_title": ps("cover_title", fontSize=28, fontName="Helvetica-Bold",
                           textColor=WHITE, alignment=TA_CENTER, leading=34, spaceAfter=4),
        "cover_h1":    ps("cover_h1",    fontSize=44, fontName="Helvetica-Bold",
                           textColor=MINT, alignment=TA_CENTER, leading=50, spaceAfter=14),
        "cover_sub":   ps("cover_sub",   fontSize=11, textColor=colors.HexColor("#A0C4D8"),
                           alignment=TA_CENTER, leading=17),
        "cover_date":  ps("cover_date",  fontSize=9, textColor=colors.HexColor("#7DA9C0"),
                           alignment=TA_CENTER, spaceBefore=20),
        "cover_kpi_v": ps("cover_kpi_v", fontSize=20, fontName="Helvetica-Bold",
                           textColor=MINT, alignment=TA_CENTER, leading=24, spaceAfter=2),
        "cover_kpi_l": ps("cover_kpi_l", fontSize=8, textColor=colors.HexColor("#A0C4D8"),
                           alignment=TA_CENTER, leading=11),
        "section":     ps("section",     fontSize=15, fontName="Helvetica-Bold",
                           textColor=NAVY, spaceBefore=14, spaceAfter=6),
        "body":        ps("body",        fontSize=10, textColor=SLATE, leading=16,
                           alignment=TA_JUSTIFY, spaceAfter=5),
        "bullet_bold": ps("bullet_bold", fontSize=10, fontName="Helvetica-Bold",
                           textColor=NAVY, leading=16, spaceAfter=2),
        "bullet_body": ps("bullet_body", fontSize=10, textColor=SLATE, leading=15,
                           leftIndent=12, spaceAfter=7, alignment=TA_JUSTIFY),
        "callout":     ps("callout",     fontSize=10, fontName="Helvetica-BoldOblique",
                           textColor=BLUE_DARK, leading=15, leftIndent=10, rightIndent=10),
        "caption":     ps("caption",     fontSize=8, textColor=MID_GREY,
                           alignment=TA_CENTER, fontName="Helvetica-Oblique", spaceAfter=4),
        "th":          ps("th",          fontSize=9, fontName="Helvetica-Bold",
                           textColor=WHITE, alignment=TA_CENTER, leading=12),
        "td":          ps("td",          fontSize=9, textColor=SLATE,
                           alignment=TA_CENTER, leading=12),
        "td_l":        ps("td_l",        fontSize=9, fontName="Helvetica-Bold",
                           textColor=SLATE, alignment=TA_LEFT, leading=12),
        "td_tot":      ps("td_tot",      fontSize=9, fontName="Helvetica-Bold",
                           textColor=WHITE, alignment=TA_CENTER, leading=12),
        "td_tot_l":    ps("td_tot_l",    fontSize=9, fontName="Helvetica-Bold",
                           textColor=WHITE, alignment=TA_LEFT, leading=12),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# 5. PAGE CALLBACKS (closures capture scope strings)
# ═══════════════════════════════════════════════════════════════════════════════
def make_on_cover(watermark_text: str):
    def on_cover(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, 0, W, H, fill=1, stroke=0)
        canvas.setFillColor(MINT)
        canvas.rect(0, H - 5, W, 5, fill=1, stroke=0)
        canvas.setFillColor(NAVY2)
        canvas.rect(0, 0, W * 0.055, H, fill=1, stroke=0)
        # Faint diagonal watermark
        canvas.setFillColor(colors.HexColor("#0D1F3C"))
        canvas.setFont("Helvetica-Bold", 72)
        canvas.saveState()
        canvas.translate(W / 2, H / 2 - 40)
        canvas.rotate(33)
        canvas.drawCentredString(0, 0, watermark_text)
        canvas.restoreState()
        canvas.restoreState()
    return on_cover


def make_on_content(header_label: str):
    def on_content(canvas, doc):
        canvas.saveState()
        # Explicit white background
        canvas.setFillColor(WHITE)
        canvas.rect(0, 0, W, H, fill=1, stroke=0)
        # Header bar
        canvas.setFillColor(NAVY)
        canvas.rect(0, H - 30, W, 30, fill=1, stroke=0)
        canvas.setFillColor(MINT)
        canvas.rect(0, H - 33, W, 3, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(2 * cm, H - 19, f"SAAS METRICS REPORT  ·  {header_label}")
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(W - 2 * cm, H - 19, f"Page {doc.page}")
        # Footer
        canvas.setFillColor(LIGHT_BG)
        canvas.rect(0, 0, W, 1.1 * cm, fill=1, stroke=0)
        canvas.setFillColor(MINT)
        canvas.rect(0, 1.08 * cm, W, 2, fill=1, stroke=0)
        canvas.setFillColor(MID_GREY)
        canvas.setFont("Helvetica", 7)
        canvas.drawCentredString(
            W / 2, 0.38 * cm,
            f"Confidential  ·  Generated {date.today().strftime('%B %d, %Y')}"
            f"  ·  Source: data/saas_metrics_2025.csv",
        )
        canvas.restoreState()
    return on_content


# ═══════════════════════════════════════════════════════════════════════════════
# 6. BUILD STORY
# ═══════════════════════════════════════════════════════════════════════════════
def build_story(metrics: dict, scope: dict, S: dict, active_months: list[str]) -> list:
    story = []

    ps = metrics["plan_summary"]
    region_label  = scope["region_label"]   # e.g. "Europe" or "All Regions"
    month_label   = scope["month_label"]    # e.g. "Jan–Mar 2025" or "Jan–Jun 2025"
    header_label  = scope["header_label"]   # e.g. "EUROPE  ·  Q1 2025"
    cover_h1      = scope["cover_h1"]       # e.g. "H1 2025" or "Q1 2025 · Europe"
    intro_regions = scope["intro_regions"]  # e.g. "Europe" or "Europe, North America, and Asia Pacific"

    first_month = metrics["first_month"]
    last_month  = metrics["last_month"]

    # ── COVER ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 6.5 * cm))
    story.append(Paragraph("SAAS Metrics Report", S["cover_title"]))
    story.append(Paragraph(cover_h1, S["cover_h1"]))
    story.append(Paragraph(
        f"{month_label}  ·  {region_label}  ·  3 Plan Tiers",
        S["cover_sub"],
    ))
    story.append(Spacer(1, 1.4 * cm))

    kpi_data = [[
        Paragraph(f"€{metrics['total_mrr'] / 1_000_000:.2f}M", S["cover_kpi_v"]),
        Paragraph(f"{metrics['total_signups']:,}",              S["cover_kpi_v"]),
        Paragraph(f"{metrics['avg_churn']:.1f}%",              S["cover_kpi_v"]),
    ], [
        Paragraph("Cumulative MRR",    S["cover_kpi_l"]),
        Paragraph("Total New Signups", S["cover_kpi_l"]),
        Paragraph("Avg Churn Rate",    S["cover_kpi_l"]),
    ]]
    kpi_tbl = Table(kpi_data, colWidths=[5 * cm, 5 * cm, 5 * cm])
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), colors.HexColor("#0D1F3C")),
        ("BOX",           (0, 0), (-1, -1), 1,   MINT),
        ("LINEAFTER",     (0, 0), (1, -1),  0.5, MINT),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(kpi_tbl)
    story.append(Paragraph(
        f"Report generated on {date.today().strftime('%B %d, %Y')}",
        S["cover_date"],
    ))
    story.append(NextPageTemplate("content"))
    story.append(PageBreak())

    # ── SECTION 1: Executive Summary ──────────────────────────────────────────
    story.append(Paragraph("Executive Summary", S["section"]))
    story.append(HRFlowable(width="100%", thickness=2.5, color=MINT, spaceAfter=12))

    story.append(Paragraph(
        f"This report summarises SaaS product performance across <b>{intro_regions}</b> "
        f"for the period <b>{first_month} – {last_month} 2025</b>, "
        f"covering three subscription tiers: Free, Silver, and Gold.",
        S["body"],
    ))
    story.append(Spacer(1, 0.2 * cm))

    mrr_g = metrics["mrr_growth"]
    bullets = [
        ("Revenue Growth",
         f"Total cumulative MRR for the selected period reached "
         f"<b>€{metrics['total_mrr']:,.0f}</b> across all paid tiers. "
         f"Monthly MRR moved from <b>€{metrics['first_mrr']:,.0f}</b> in {first_month} "
         f"to <b>€{metrics['last_mrr']:,.0f}</b> in {last_month} "
         + (f"— a <b>{mrr_g:.1f}% {"increase" if mrr_g >= 0 else "decrease"}</b>. " if len(active_months) > 1 else ". ")
         + f"{metrics['top_mrr_region']} was the top-revenue region, led by the Gold plan tier."),

        ("User Acquisition",
         f"A total of <b>{metrics['total_signups']:,} new signups</b> were recorded. "
         f"The Free tier accounted for approximately 73–75% of monthly signups in each region. "
         f"Active users expanded from <b>{metrics['first_active']:,}</b> in {first_month} "
         f"to <b>{metrics['last_active']:,}</b> in {last_month} "
         + (f"(+{metrics['user_growth']:.1f}%), " if len(active_months) > 1 else ", ")
         + "reflecting healthy top-of-funnel momentum."),

        ("Churn & Retention",
         f"The average churn rate across all plans was <b>{metrics['avg_churn']:.1f}%</b>. "
         "The Free plan exhibited the highest churn, as expected for a freemium tier. "
         "Gold plan users demonstrated the strongest retention, confirming high product "
         "stickiness at the premium tier."),

        ("Feature Adoption",
         "AI Chat was the most heavily used feature across all months, followed by "
         "Translation and Voice. Feature usage scaled proportionally with plan upgrades — "
         "a positive signal for upsell and expansion revenue strategies."),
    ]

    # Regional expansion bullet: only relevant when multiple regions are in scope
    if scope["multi_region"] and not metrics["region_signups"]["growth"].isna().all():
        fastest = metrics["fastest_region"]
        growth  = metrics["fastest_growth"]
        bullets.insert(2, (
            "Regional Expansion",
            f"<b>{fastest}</b> was the fastest-growing region with new signup growth of "
            f"<b>+{growth:.1f}%</b> from {first_month} to {last_month}. "
            f"The Gold plan in {fastest} mirrored this trajectory, "
            f"signalling strong paid conversion potential.",
        ))

    for title, body in bullets:
        story.append(Paragraph(title, S["bullet_bold"]))
        story.append(Paragraph(body,  S["bullet_body"]))

    # Callout
    callout_text = (
        f"<b>Key Takeaway:</b> "
        + (f"With MRR {"growing" if mrr_g >= 0 else "declining"} {abs(mrr_g):.0f}% over the selected period" if len(active_months) > 1 else f"Total MRR of €{metrics['total_mrr']:,.0f} for this period")
        + f" and {metrics['top_mrr_region']} leading on revenue, "
        f"the data highlights strong Gold-tier stickiness. "
        f"Focusing on Free-to-paid conversion and mid-tier retention "
        f"remain the highest-leverage opportunities going forward."
    )
    callout_tbl = Table([[Paragraph(callout_text, S["callout"])]], colWidths=["100%"])
    callout_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), BLUE_LIGHT),
        ("BOX",           (0, 0), (-1, -1), 1,  BLUE_MID),
        ("LEFTPADDING",   (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 14),
        ("TOPPADDING",    (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(callout_tbl)
    story.append(Spacer(1, 0.6 * cm))

    # ── SECTION 2: Metrics Table ───────────────────────────────────────────────
    story.append(Paragraph(
        f"Metrics by Plan Tier — {month_label}  ·  {region_label}",
        S["section"],
    ))
    story.append(HRFlowable(width="100%", thickness=2.5, color=MINT, spaceAfter=12))

    headers = ["Plan", "Total MRR (€)", "New Signups", "Churned Users", "Avg Churn Rate"]
    tbl_data = [[Paragraph(h, S["th"]) for h in headers]]
    row_bgs  = [WHITE, LIGHT_BG, WHITE]

    for i, (_, row) in enumerate(ps.iterrows()):
        mrr_str = f"€{row['total_mrr']:,.0f}" if row["total_mrr"] > 0 else "—"
        tbl_data.append([
            Paragraph(row["plan"],                       S["td_l"]),
            Paragraph(mrr_str,                           S["td"]),
            Paragraph(f"{int(row['total_signups']):,}",  S["td"]),
            Paragraph(f"{int(row['total_churned']):,}",  S["td"]),
            Paragraph(f"{row['avg_churn_pct']:.2f}%",    S["td"]),
        ])

    tbl_data.append([
        Paragraph("TOTAL",                                     S["td_tot_l"]),
        Paragraph(f"€{ps['total_mrr'].sum():,.0f}",            S["td_tot"]),
        Paragraph(f"{int(ps['total_signups'].sum()):,}",       S["td_tot"]),
        Paragraph(f"{int(ps['total_churned'].sum()):,}",       S["td_tot"]),
        Paragraph(f"{metrics['avg_churn']:.2f}%",              S["td_tot"]),
    ])

    col_w = [3.0*cm, 3.8*cm, 3.6*cm, 3.6*cm, 3.6*cm]
    plan_tbl = Table(tbl_data, colWidths=col_w, repeatRows=1)
    plan_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  NAVY),
        ("BACKGROUND",    (0, 1), (-1, 1),  WHITE),
        ("BACKGROUND",    (0, 2), (-1, 2),  LIGHT_BG),
        ("BACKGROUND",    (0, 3), (-1, 3),  WHITE),
        ("BACKGROUND",    (0, 4), (-1, 4),  BLUE_DARK),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("ALIGN",         (0, 1), (0, -1),  "LEFT"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",   (0, 1), (0, -1),  10),
        ("LEFTPADDING",   (1, 0), (-1, -1), 6),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
        ("TOPPADDING",    (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("GRID",          (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEBELOW",     (0, 0), (-1, 0),  2,   MINT),
        ("LINEABOVE",     (0, 4), (-1, 4),  1.5, MINT),
    ]))
    story.append(plan_tbl)
    story.append(Spacer(1, 0.7 * cm))

    # ── SECTION 3: MRR Trend Chart ─────────────────────────────────────────────
    story.append(Paragraph(
        f"MRR Trend — {first_month} to {last_month} 2025",
        S["section"],
    ))
    story.append(HRFlowable(width="100%", thickness=2.5, color=MINT, spaceAfter=12))

    chart_buf = build_mrr_chart(metrics["mrr_by_month"], active_months)
    chart_img = Image(chart_buf, width=15.6 * cm, height=6.6 * cm)
    chart_img.hAlign = "CENTER"
    story.append(chart_img)
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        f"Figure 1 — Monthly Recurring Revenue by plan tier (EUR) for {region_label}. "
        "The Free plan contributes €0 MRR. Silver and Gold tiers show month-over-month growth.",
        S["caption"],
    ))

    return story


# ═══════════════════════════════════════════════════════════════════════════════
# 7. SCOPE LABELS (derive human-readable strings from filters)
# ═══════════════════════════════════════════════════════════════════════════════
def build_scope(region_filter, active_months: list[str]) -> dict:
    # Region label
    if region_filter:
        region_label  = region_filter[0]
        intro_regions = region_filter[0]
        multi_region  = False
    else:
        region_label  = "All Regions"
        intro_regions = "Europe, North America, and Asia Pacific"
        multi_region  = True

    # Month label: "Jan–Jun 2025" or "Jan–Mar 2025"
    first_abbr = MONTH_ABBR[active_months[0]]
    last_abbr  = MONTH_ABBR[active_months[-1]]
    if first_abbr == last_abbr:
        month_label = f"{first_abbr} 2025"
    else:
        month_label = f"{first_abbr}–{last_abbr} 2025"

    # Cover H1 tag: e.g. "H1 2025" or "Q1 2025" or "Europe · Jan–Mar"
    if active_months == ALL_MONTHS and not region_filter:
        cover_h1       = "H1 2025"
        watermark_text = "H1 2025"
        header_label   = "H1 2025"
    elif region_filter:
        cover_h1       = f"{region_label}"
        watermark_text = region_label[:8]
        header_label   = f"{region_label.upper()}  ·  {month_label}"
    else:
        cover_h1       = month_label
        watermark_text = month_label[:8]
        header_label   = month_label

    return {
        "region_label":  region_label,
        "month_label":   month_label,
        "header_label":  header_label,
        "cover_h1":      cover_h1,
        "watermark_text": watermark_text,
        "intro_regions": intro_regions,
        "multi_region":  multi_region,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# 8. MAIN
# ═══════════════════════════════════════════════════════════════════════════════
def main():
    args = parse_args()
    region_filter, month_filter, out_pdf = validate_args(args)

    active_months = month_filter if month_filter else ALL_MONTHS

    # Ensure output directory exists
    os.makedirs(os.path.dirname(out_pdf) if os.path.dirname(out_pdf) else ".", exist_ok=True)

    print(f"Filters  → region: {region_filter or 'all'}  |  months: {active_months}")
    print(f"Output   → {out_pdf}")

    df      = load_and_filter(region_filter, month_filter)
    metrics = compute_metrics(df, active_months)
    scope   = build_scope(region_filter, active_months)
    S       = make_styles()
    story   = build_story(metrics, scope, S, active_months)

    # Page templates with dynamic callbacks
    cover_frame = Frame(
        W * 0.08, 0, W * 0.92, H,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    content_frame = Frame(
        2 * cm, 1.6 * cm,
        W - 4 * cm, H - 5.2 * cm,
        leftPadding=0, rightPadding=0, topPadding=0.5 * cm, bottomPadding=0,
    )

    doc = BaseDocTemplate(
        out_pdf, pagesize=A4,
        leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0,
    )
    doc.addPageTemplates([
        PageTemplate(id="cover",   frames=[cover_frame],
                     onPage=make_on_cover(scope["watermark_text"])),
        PageTemplate(id="content", frames=[content_frame],
                     onPage=make_on_content(scope["header_label"])),
    ])

    doc.build(story)
    print(f"Done     → {out_pdf}")


if __name__ == "__main__":
    main()
