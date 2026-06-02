"""
Claude Design Finance - Generator
Produces all datasets, prompts, config and validation files.
"""
import os, csv, json, random
from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter

random.seed(42)
OUT = os.path.dirname(os.path.abspath(__file__))

# ─────────────────────────────────────────────────────────────────────────────
# STYLE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

NAVY   = "FF0F2D5E"
BLUE   = "FF1E3A8A"
LGRAY  = "FFF1F5F9"
WHITE  = "FFFFFFFF"
GREEN  = "FF16A34A"
RED    = "FFDC2626"
AMBER  = "FFD97706"
DKGRAY = "FF475569"

def hdr(ws, row, col, text, bg=NAVY, fg=WHITE, bold=True, align="center"):
    c = ws.cell(row=row, column=col, value=text)
    c.font = Font(bold=bold, color=fg, size=10)
    c.fill = PatternFill("solid", fgColor=bg)
    c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=True)
    return c

def val(ws, row, col, v, fmt=None, bold=False, fg="FF000000", bg=None, align="right"):
    c = ws.cell(row=row, column=col, value=v)
    c.font = Font(bold=bold, color=fg, size=10)
    c.alignment = Alignment(horizontal=align, vertical="center")
    if fmt:
        c.number_format = fmt
    if bg:
        c.fill = PatternFill("solid", fgColor=bg)
    return c

def thin_border():
    s = Side(border_style="thin", color="FFCBD5E1")
    return Border(left=s, right=s, top=s, bottom=s)

def apply_border(ws, min_row, max_row, min_col, max_col):
    for r in range(min_row, max_row+1):
        for c in range(min_col, max_col+1):
            ws.cell(r, c).border = thin_border()

def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

def freeze(ws, cell="B2"):
    ws.freeze_panes = cell

# ─────────────────────────────────────────────────────────────────────────────
# 1. utilities_financial_complete.xlsx
# ─────────────────────────────────────────────────────────────────────────────

MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
MONTHS_FULL = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]

def rand_trend(base, lo, hi, n=12, drift=0.003):
    vals = []
    v = base
    for _ in range(n):
        v = v * (1 + random.uniform(-0.015, 0.015) + drift)
        v = max(lo, min(hi, v))
        vals.append(round(v, 2))
    return vals

def build_utilities():
    wb = Workbook()
    wb.remove(wb.active)

    # ── SUMMARY ──────────────────────────────────────────────────────────────
    ws = wb.create_sheet("Summary")
    ws.sheet_view.showGridLines = False
    freeze(ws, "B3")

    # Title
    ws.merge_cells("A1:N1")
    c = ws["A1"]
    c.value = "PowerGrid Utilities Corp — Financial Summary Dashboard (FY 2025)"
    c.font = Font(bold=True, size=14, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    headers = ["Metric"] + MONTHS + ["FY Total / Avg"]
    for j, h in enumerate(headers, 1):
        hdr(ws, 2, j, h, bg=BLUE)

    revenues = rand_trend(505, 480, 560)
    cogs_pct = 0.35
    opex_pct = 0.22
    depr_pct = 0.055
    int_rate  = 0.018
    tax_rate  = 0.27

    ebitdas   = [round(r * random.uniform(0.39, 0.43), 2) for r in revenues]
    margins   = [round(e/r*100, 1) for e, r in zip(ebitdas, revenues)]
    customers = rand_trend(2580, 2550, 2640)

    rows = [
        ("Revenue (M USD)",     revenues,   "#,##0.0",  False),
        ("EBITDA (M USD)",      ebitdas,    "#,##0.0",  False),
        ("EBITDA Margin (%)",   margins,    "0.0%",     False),
        ("Customers (M)",       [round(c/1000,3) for c in customers], "0.000", False),
    ]

    # fix margin format
    for i, (label, data, fmt, bold) in enumerate(rows):
        row_i = i + 3
        bg_row = LGRAY if i % 2 == 0 else WHITE
        val(ws, row_i, 1, label, align="left", bold=True, bg=bg_row)
        fy = sum(data) if label != "EBITDA Margin (%)" else round(sum(data)/12,1)
        for j, d in enumerate(data, 2):
            fmtx = "0.0%" if "Margin" in label else fmt
            v_cell = val(ws, row_i, j, d/100 if "Margin" in label else d, fmtx, bg=bg_row)
        fy_val = fy/100 if "Margin" in label else fy
        val(ws, row_i, 14, fy_val, fmtx if "Margin" in label else fmt, bold=True, bg=LGRAY)

    apply_border(ws, 2, 6, 1, 14)
    set_col_widths(ws, [22] + [10]*12 + [14])

    # ── INCOME STATEMENT ─────────────────────────────────────────────────────
    ws2 = wb.create_sheet("Income Statement")
    ws2.sheet_view.showGridLines = False
    freeze(ws2, "B3")

    ws2.merge_cells("A1:N1")
    c = ws2["A1"]
    c.value = "PowerGrid Utilities Corp — Income Statement (USD Millions)"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 28

    for j, h in enumerate(["Line Item"] + MONTHS + ["FY 2025"], 1):
        hdr(ws2, 2, j, h, bg=BLUE)

    is_rows = []
    rev  = revenues
    cogs = [round(r * cogs_pct, 2) for r in rev]
    gp   = [round(r - c, 2) for r, c in zip(rev, cogs)]
    opex = [round(r * opex_pct, 2) for r in rev]
    ebit_da = [round(g - o, 2) for g, o in zip(gp, opex)]
    depr = [round(r * depr_pct, 2) for r in rev]
    ebit = [round(e - d, 2) for e, d in zip(ebit_da, depr)]
    intr = [round(r * int_rate, 2) for r in rev]
    ebt  = [round(e - i, 2) for e, i in zip(ebit, intr)]
    tax  = [round(max(0, e * tax_rate), 2) for e in ebt]
    ni   = [round(e - t, 2) for e, t in zip(ebt, tax)]

    is_data = [
        ("Revenue",          rev,    "#,##0.0", False, WHITE),
        ("  COGS (35%)",     cogs,   "#,##0.0", False, LGRAY),
        ("Gross Profit",     gp,     "#,##0.0", True,  "FFE0F2FE"),
        ("  OpEx (22%)",     opex,   "#,##0.0", False, LGRAY),
        ("EBITDA",           ebit_da,"#,##0.0", True,  "FFDBEAFE"),
        ("  Depreciation",   depr,   "#,##0.0", False, LGRAY),
        ("EBIT",             ebit,   "#,##0.0", True,  "FFE0F2FE"),
        ("  Interest Exp.",  intr,   "#,##0.0", False, LGRAY),
        ("EBT",              ebt,    "#,##0.0", True,  "FFE0F2FE"),
        ("  Income Tax",     tax,    "#,##0.0", False, LGRAY),
        ("Net Income",       ni,     "#,##0.0", True,  "FFD1FAE5"),
    ]

    for i, (label, data, fmt, bold, bg) in enumerate(is_data):
        r = i + 3
        val(ws2, r, 1, label, align="left", bold=bold, bg=bg)
        for j, d in enumerate(data, 2):
            val(ws2, r, j, d, fmt, bold=bold, bg=bg)
        val(ws2, r, 14, round(sum(data),2), fmt, bold=True, bg=LGRAY)

    apply_border(ws2, 2, 13, 1, 14)
    set_col_widths(ws2, [22] + [10]*12 + [12])

    # ── BALANCE SHEET ────────────────────────────────────────────────────────
    ws3 = wb.create_sheet("Balance Sheet")
    ws3.sheet_view.showGridLines = False
    freeze(ws3, "B3")

    ws3.merge_cells("A1:F1")
    c = ws3["A1"]
    c.value = "PowerGrid Utilities Corp — Balance Sheet (USD Millions, Quarterly)"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws3.row_dimensions[1].height = 28

    for j, h in enumerate(["Item", "Q1", "Q2", "Q3", "Q4", "YoY Chg"], 1):
        hdr(ws3, 2, j, h, bg=BLUE)

    def qvals(base, lo, hi):
        return [round(random.uniform(lo, hi), 1) for _ in range(4)]

    cash   = qvals(320, 280, 380)
    ar     = qvals(210, 185, 240)
    inv    = qvals(95,  80, 115)
    ppe    = qvals(1850, 1800, 1920)

    tot_assets = [round(cash[i]+ar[i]+inv[i]+ppe[i], 1) for i in range(4)]

    ap     = qvals(145, 120, 170)
    cd     = qvals(180, 150, 210)
    ltd    = qvals(820, 790, 860)
    equity = [round(tot_assets[i]-ap[i]-cd[i]-ltd[i], 1) for i in range(4)]

    bs_data = [
        ("ASSETS",              None,  True, NAVY,  WHITE),
        ("  Cash & Equivalents",cash,  False, LGRAY, "FF000000"),
        ("  Accounts Receivable",ar,   False, WHITE, "FF000000"),
        ("  Inventory",         inv,   False, LGRAY, "FF000000"),
        ("  PP&E (net)",         ppe,  False, WHITE, "FF000000"),
        ("Total Assets",        tot_assets, True, "FFE0F2FE", "FF000000"),
        ("",                    None,  False, WHITE, "FF000000"),
        ("LIABILITIES & EQUITY",None,  True, NAVY,  WHITE),
        ("  Accounts Payable",  ap,    False, LGRAY, "FF000000"),
        ("  Current Debt",      cd,    False, WHITE, "FF000000"),
        ("  Long-term Debt",    ltd,   False, LGRAY, "FF000000"),
        ("  Shareholders Equity",equity,True,"FFD1FAE5","FF000000"),
        ("Total L + E",         tot_assets,True,"FFE0F2FE","FF000000"),
    ]

    for i, (label, data, bold, bg, fg) in enumerate(bs_data):
        r = i + 3
        val(ws3, r, 1, label, align="left", bold=bold, fg=fg, bg=bg)
        if data:
            for j, d in enumerate(data, 2):
                val(ws3, r, j, d, "#,##0.0", bold=bold, fg=fg, bg=bg)
            chg = round(data[3]-data[0], 1)
            chg_fg = GREEN if chg >= 0 else RED
            val(ws3, r, 6, chg, "+#,##0.0;-#,##0.0", bold=bold, fg=chg_fg, bg=bg)

    apply_border(ws3, 2, 15, 1, 6)
    set_col_widths(ws3, [26, 12, 12, 12, 12, 12])

    # ── CASH FLOW ────────────────────────────────────────────────────────────
    ws4 = wb.create_sheet("Cash Flow")
    ws4.sheet_view.showGridLines = False
    freeze(ws4, "B3")

    ws4.merge_cells("A1:N1")
    c = ws4["A1"]
    c.value = "PowerGrid Utilities Corp — Cash Flow Statement (USD Millions)"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws4.row_dimensions[1].height = 28

    for j, h in enumerate(["Category"] + MONTHS + ["FY Total"], 1):
        hdr(ws4, 2, j, h, bg=BLUE)

    cfo = rand_trend(290, 250, 340)
    cfi = [round(random.uniform(-60, -40), 1) for _ in range(12)]
    cff = [round(random.uniform(-95, -65), 1) for _ in range(12)]
    ncf = [round(a+b+c, 1) for a,b,c in zip(cfo,cfi,cff)]

    cf_data = [
        ("Operating Cash Flow",  cfo, "FF000000", WHITE),
        ("  Investing Activities",cfi,"FF000000", LGRAY),
        ("  Financing Activities",cff,"FF000000", LGRAY),
        ("Net Change in Cash",   ncf, "FF000000", "FFD1FAE5"),
    ]

    for i, (label, data, fg, bg) in enumerate(cf_data):
        r = i + 3
        bold = label in ("Operating Cash Flow","Net Change in Cash")
        val(ws4, r, 1, label, align="left", bold=bold, bg=bg)
        for j, d in enumerate(data, 2):
            val(ws4, r, j, d, "+#,##0.0;-#,##0.0", bold=bold, bg=bg)
        val(ws4, r, 14, round(sum(data),1), "+#,##0.0;-#,##0.0", bold=True, bg=LGRAY)

    apply_border(ws4, 2, 6, 1, 14)
    set_col_widths(ws4, [24] + [10]*12 + [12])

    # ── RISK ─────────────────────────────────────────────────────────────────
    ws5 = wb.create_sheet("Risk")
    ws5.sheet_view.showGridLines = False
    freeze(ws5, "B3")

    ws5.merge_cells("A1:G1")
    c = ws5["A1"]
    c.value = "PowerGrid Utilities Corp — Risk Register (Quarterly)"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws5.row_dimensions[1].height = 28

    for j, h in enumerate(["Risk Category","Q1","Q2","Q3","Q4","Threshold","Status"], 1):
        hdr(ws5, 2, j, h, bg=BLUE)

    risk_rows = [
        ("Debt Covenant (Net Debt/EBITDA)",  [3.1,3.0,2.9,2.8], 3.5, ""),
        ("Regulatory Compliance Score",      [94,95,96,97],      90,  ""),
        ("Operational Uptime (%)",           [98.7,98.9,99.1,99.2],98,""),
        ("Market Risk (VaR 95%, M)",         [42,45,41,43],      55,  ""),
        ("Customer Churn Rate (%)",          [1.2,1.1,1.0,0.9],  2.0, ""),
        ("CapEx vs Budget (%)",              [98,101,99,102],     110, ""),
    ]

    for i, (label, qdata, threshold, _) in enumerate(risk_rows):
        r = i + 3
        bg = LGRAY if i % 2 == 0 else WHITE
        val(ws5, r, 1, label, align="left", bold=False, bg=bg)
        for j, d in enumerate(qdata, 2):
            is_ok = d <= threshold if label not in ("Regulatory Compliance Score","Operational Uptime (%)","Customer Churn Rate (%)") else d >= threshold if label != "Customer Churn Rate (%)" else d <= threshold
            cell_bg = "FFD1FAE5" if is_ok else "FFFEE2E2"
            val(ws5, r, j, d, "0.0", bg=cell_bg)
        val(ws5, r, 6, threshold, "0.0", bold=True, bg=LGRAY)
        last = qdata[-1]
        trend_ok = last <= threshold if label not in ("Regulatory Compliance Score","Operational Uptime (%)") else last >= threshold
        val(ws5, r, 7, "Within Limits" if trend_ok else "Monitor", align="center",
            fg=GREEN if trend_ok else AMBER, bg=bg, bold=True)

    apply_border(ws5, 2, 8, 1, 7)
    set_col_widths(ws5, [34, 10, 10, 10, 10, 12, 16])

    path = os.path.join(OUT, "utilities_financial_complete.xlsx")
    wb.save(path)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 2. variance_retail.csv
# ─────────────────────────────────────────────────────────────────────────────

def build_variance_retail():
    rows = [
        ["Account",           "Plan",    "Actual",  "Prior"],
        ["Total Revenue",     12500000,  12843000,  11920000],
        ["  In-Store Sales",   7800000,   7650000,   7400000],
        ["  E-Commerce",       3200000,   3780000,   2900000],
        ["  Wholesale",        1500000,   1413000,   1620000],
        ["COGS",               7250000,   7480000,   7100000],
        ["Gross Profit",       5250000,   5363000,   4820000],
        ["SG&A",               2100000,   2215000,   1980000],
        ["EBITDA",             3150000,   3148000,   2840000],
    ]
    path = os.path.join(OUT, "variance_retail.csv")
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. variance_manufacturing.xlsx
# ─────────────────────────────────────────────────────────────────────────────

def build_variance_manufacturing():
    wb = Workbook()
    ws = wb.active
    ws.title = "P&L"
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:E1")
    c = ws["A1"]
    c.value = "Precision Manufacturing Inc — Cost Variance Analysis (USD)"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    for j, h in enumerate(["Cost_Category","Budget","Forecast","Actual","Variance"], 1):
        hdr(ws, 2, j, h, bg=BLUE)

    data = [
        ("Direct Materials",   4200000, 4350000, 4480000),
        ("Direct Labor",       2100000, 2080000, 2145000),
        ("Manufacturing OH",   1550000, 1580000, 1610000),
        ("SG&A",                980000,  995000, 1020000),
        ("R&D",                 450000,  460000,  438000),
    ]

    for i, (cat, bud, fore, act) in enumerate(data):
        r = i + 3
        bg = LGRAY if i % 2 == 0 else WHITE
        var = act - bud
        val(ws, r, 1, cat, align="left", bg=bg, bold=False)
        val(ws, r, 2, bud,  "#,##0", bg=bg)
        val(ws, r, 3, fore, "#,##0", bg=bg)
        val(ws, r, 4, act,  "#,##0", bg=bg)
        var_fg = RED if var > 0 else GREEN
        val(ws, r, 5, var, "+#,##0;-#,##0", fg=var_fg, bold=True, bg=bg)

    # Totals
    r = 8
    totals = [sum(x[i] for x in data) for i in range(1,4)]
    val(ws, r, 1, "TOTAL", align="left", bold=True, bg=LGRAY)
    for j, t in enumerate(totals, 2):
        val(ws, r, j, t, "#,##0", bold=True, bg=LGRAY)
    var_t = totals[2] - totals[0]
    val(ws, r, 5, var_t, "+#,##0;-#,##0", fg=RED if var_t>0 else GREEN, bold=True, bg=LGRAY)

    apply_border(ws, 2, 8, 1, 5)
    set_col_widths(ws, [26, 14, 14, 14, 14])

    path = os.path.join(OUT, "variance_manufacturing.xlsx")
    wb.save(path)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 4. variance_services.xlsx
# ─────────────────────────────────────────────────────────────────────────────

def build_variance_services():
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:E1")
    c = ws["A1"]
    c.value = "Apex Consulting Group — Revenue Variance Summary (USD)"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    for j, h in enumerate(["Revenue_Stream","Target","Realized","Prior_Year","YoY Growth"], 1):
        hdr(ws, 2, j, h, bg=BLUE)

    streams = [
        ("Management Consulting", 8500000,  8920000,  7800000),
        ("Technology Services",   5200000,  5640000,  4750000),
        ("Outsourcing Contracts",  3100000,  2980000,  3250000),
    ]

    for i, (stream, tgt, real, prior) in enumerate(streams):
        r = i + 3
        bg = LGRAY if i % 2 == 0 else WHITE
        yoy = round((real - prior) / prior * 100, 1)
        val(ws, r, 1, stream, align="left", bg=bg)
        val(ws, r, 2, tgt,   "#,##0", bg=bg)
        val(ws, r, 3, real,  "#,##0", bg=bg)
        val(ws, r, 4, prior, "#,##0", bg=bg)
        val(ws, r, 5, yoy/100, "0.0%", fg=GREEN if yoy>=0 else RED, bold=True, bg=bg)

    # Total row
    totals = [sum(x[i] for x in streams) for i in range(1,4)]
    yoy_t = round((totals[1]-totals[2])/totals[2]*100, 1)
    val(ws, 6, 1, "TOTAL", align="left", bold=True, bg=LGRAY)
    for j, t in enumerate(totals, 2):
        val(ws, 6, j, t, "#,##0", bold=True, bg=LGRAY)
    val(ws, 6, 5, yoy_t/100, "0.0%", fg=GREEN if yoy_t>=0 else RED, bold=True, bg=LGRAY)

    apply_border(ws, 2, 6, 1, 5)
    set_col_widths(ws, [28, 14, 14, 14, 14])

    path = os.path.join(OUT, "variance_services.xlsx")
    wb.save(path)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 5. investment_banking_complete.xlsx
# ─────────────────────────────────────────────────────────────────────────────

HALF_MONTHS = ["Jan","Feb","Mar","Apr","May","Jun"]
SECTORS = ["Technology","Healthcare","Finance","Energy","Consumer","Industrials"]
DEAL_NAMES = [
    "Nexus Capital Merger","MedCore Acquisition","FinServ IPO","EnergyPlus LBO",
    "TechVenture Series D","HealthHub Carve-out","GreenBridge Bond","RetailCo Refi",
    "DataStream M&A","PharmaCo Strategic","CloudBase PE Exit","InfraCo Privatization",
    "BioTech SPAC","AutoMotive Debt","LogiCore Expansion","MediaGroup Sale",
    "AgriTech Venture","RealEstate REIT","TeleCo Spectrum","FinTech Strategic"
]
CLIENT_NAMES = [
    "Vanguard Capital Partners","Meridian Asset Management","Apex Sovereign Fund",
    "BlueStar Pension Fund","Crestwood Family Office","Horizon Growth Fund",
    "Pinnacle Endowment","Summit Credit Partners","Atlas Infrastructure",
    "Cascade Private Equity"
]

def build_ib():
    wb = Workbook()
    wb.remove(wb.active)

    # ── TRADING ──────────────────────────────────────────────────────────────
    ws = wb.create_sheet("Trading")
    ws.sheet_view.showGridLines = False
    freeze(ws, "B3")

    ws.merge_cells("A1:H1")
    c = ws["A1"]
    c.value = "AlphaBank Investment Banking — Trading Revenue H1 2025 (USD Millions)"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    for j, h in enumerate(["Desk"] + HALF_MONTHS + ["H1 Total"], 1):
        hdr(ws, 2, j, h, bg=BLUE)

    fi_rev  = rand_trend(47, 43, 51, 6)
    eq_rev  = rand_trend(16, 14, 19, 6)
    der_rev = rand_trend(9,  7,  11, 6)
    fi_wr   = [1.0]*6
    eq_wr   = [round(random.uniform(0.60, 0.70), 2) for _ in range(6)]
    der_wr  = [round(random.uniform(0.55, 0.75), 2) for _ in range(6)]

    trading_rows = [
        ("Fixed Income",     fi_rev,  fi_wr,  WHITE),
        ("  Win Rate",        fi_wr,  None,   LGRAY),
        ("Equities",          eq_rev,  eq_wr,  WHITE),
        ("  Win Rate",         eq_wr,  None,  LGRAY),
        ("Derivatives",       der_rev, der_wr, WHITE),
        ("  Win Rate",         der_wr, None,  LGRAY),
        ("Total Trading Rev", [round(fi_rev[i]+eq_rev[i]+der_rev[i],2) for i in range(6)], None, "FFD1FAE5"),
    ]

    row_idx = 3
    for (label, data, _, bg) in trading_rows:
        is_wr = "Win Rate" in label or label in ("  Win Rate",)
        bold = "Total" in label
        val(ws, row_idx, 1, label, align="left", bold=bold, bg=bg)
        for j, d in enumerate(data, 2):
            fmt = "0%" if is_wr else "#,##0.0"
            val(ws, row_idx, j, d, fmt, bold=bold, bg=bg)
        if not is_wr:
            val(ws, row_idx, 8, round(sum(data),2), "#,##0.0", bold=True, bg=LGRAY)
        else:
            val(ws, row_idx, 8, round(sum(data)/len(data),2), "0%", bold=True, bg=LGRAY)
        row_idx += 1

    apply_border(ws, 2, row_idx-1, 1, 8)
    set_col_widths(ws, [24] + [10]*6 + [12])

    # ── DEALS ────────────────────────────────────────────────────────────────
    ws2 = wb.create_sheet("Deals")
    ws2.sheet_view.showGridLines = False
    freeze(ws2, "A3")

    ws2.merge_cells("A1:G1")
    c = ws2["A1"]
    c.value = "AlphaBank Investment Banking — Deal Pipeline H1 2025"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 28

    for j, h in enumerate(["Deal Name","Sector","Size (M)","Status","Close Month","Fee (M)","Fee %"], 1):
        hdr(ws2, 2, j, h, bg=BLUE)

    statuses = ["Won","Won","Won","Won","Won","Won","Won","Won","Lost","Lost",
                "Lost","Pipeline","Pipeline","Pipeline","Pipeline","Pipeline",
                "Pipeline","Pipeline","Pipeline","Pipeline"]
    random.shuffle(statuses)

    for i, (name, status) in enumerate(zip(DEAL_NAMES, statuses)):
        r = i + 3
        bg = LGRAY if i % 2 == 0 else WHITE
        sector = random.choice(SECTORS)
        size = round(random.uniform(50, 500), 1)
        month = random.choice(HALF_MONTHS)
        fee_pct = round(random.uniform(0.5, 5.0) / 100, 4)
        fee = round(size * fee_pct, 2)
        status_bg = {"Won":"FFD1FAE5","Lost":"FFFEE2E2","Pipeline":"FFFEF3C7"}[status]
        val(ws2, r, 1, name,    align="left", bg=bg)
        val(ws2, r, 2, sector,  align="left", bg=bg)
        val(ws2, r, 3, size,    "#,##0.0",    bg=bg)
        val(ws2, r, 4, status,  align="center", fg={"Won":GREEN,"Lost":RED,"Pipeline":AMBER}[status],
            bold=True, bg=status_bg)
        val(ws2, r, 5, month,   align="center", bg=bg)
        val(ws2, r, 6, fee,     "#,##0.00",   bg=bg)
        val(ws2, r, 7, fee_pct, "0.00%",      bg=bg)

    apply_border(ws2, 2, 22, 1, 7)
    set_col_widths(ws2, [28, 16, 12, 12, 14, 10, 8])

    # ── CLIENTS ──────────────────────────────────────────────────────────────
    ws3 = wb.create_sheet("Clients")
    ws3.sheet_view.showGridLines = False
    freeze(ws3, "A3")

    ws3.merge_cells("A1:F1")
    c = ws3["A1"]
    c.value = "AlphaBank Investment Banking — Client Book H1 2025"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws3.row_dimensions[1].height = 28

    for j, h in enumerate(["Client","AUM (M)","YoY Growth","Revenue (M)","Risk Tier","Relationship Mgr"], 1):
        hdr(ws3, 2, j, h, bg=BLUE)

    tiers = ["Tier 1","Tier 1","Tier 1","Tier 2","Tier 2","Tier 2","Tier 2","Tier 3","Tier 3","Tier 3"]
    mgrs  = ["Sarah Chen","Michael Torres","David Kim","Lisa Patel","James Wright"] * 2
    random.shuffle(mgrs)

    for i, (name, tier, mgr) in enumerate(zip(CLIENT_NAMES, tiers, mgrs)):
        r = i + 3
        bg = LGRAY if i % 2 == 0 else WHITE
        aum = round(random.uniform(100, 5000), 1)
        growth = round(random.uniform(-0.05, 0.20), 3)
        revenue = round(aum * random.uniform(0.005, 0.020), 2)
        tier_bg = {"Tier 1":"FFD1FAE5","Tier 2":"FFFEF3C7","Tier 3":"FFE0F2FE"}[tier]
        val(ws3, r, 1, name,    align="left", bg=bg)
        val(ws3, r, 2, aum,     "#,##0.0",    bg=bg)
        val(ws3, r, 3, growth,  "0.0%", fg=GREEN if growth>=0 else RED, bold=True, bg=bg)
        val(ws3, r, 4, revenue, "#,##0.00",   bg=bg)
        val(ws3, r, 5, tier, align="center", bold=True, bg=tier_bg,
            fg={"Tier 1":GREEN,"Tier 2":AMBER,"Tier 3":BLUE}[tier])
        val(ws3, r, 6, mgr, align="left", bg=bg)

    apply_border(ws3, 2, 12, 1, 6)
    set_col_widths(ws3, [30, 12, 14, 14, 12, 20])

    # ── RISK ─────────────────────────────────────────────────────────────────
    ws4 = wb.create_sheet("Risk")
    ws4.sheet_view.showGridLines = False
    freeze(ws4, "B3")

    ws4.merge_cells("A1:H1")
    c = ws4["A1"]
    c.value = "AlphaBank Investment Banking — Risk Metrics H1 2025"
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws4.row_dimensions[1].height = 28

    for j, h in enumerate(["Metric"] + HALF_MONTHS + ["Limit"], 1):
        hdr(ws4, 2, j, h, bg=BLUE)

    var_vals    = rand_trend(140, 125, 155, 6)
    util_vals   = [round(v/200*100, 1) for v in var_vals]
    conc_vals   = rand_trend(28, 22, 35, 6)
    liq_vals    = rand_trend(1.45, 1.35, 1.60, 6)
    lev_vals    = rand_trend(12.5, 11, 14, 6)
    stress_vals = rand_trend(310, 280, 350, 6)

    risk_data = [
        ("VaR 95% (M)",           var_vals,    200,   "#,##0.0"),
        ("Limit Utilization (%)",  util_vals,   100,   "0.0%"),
        ("Concentration Risk (%)", conc_vals,   40,    "0.0%"),
        ("Liquidity Ratio",        liq_vals,    1.20,  "0.00"),
        ("Leverage Ratio",         lev_vals,    15,    "0.0"),
        ("Stress Test Loss (M)",   stress_vals, 400,   "#,##0.0"),
    ]

    for i, (label, data, limit, fmt) in enumerate(risk_data):
        r = i + 3
        bg = LGRAY if i % 2 == 0 else WHITE
        val(ws4, r, 1, label, align="left", bg=bg)
        for j, d in enumerate(data, 2):
            is_pct_wr = "%" in fmt or "Utilization" in label or "Concentration" in label
            raw = d/100 if is_pct_wr else d
            # color: green if below limit, red if above
            is_ok = d <= limit if label != "Liquidity Ratio" else d >= limit
            cell_bg = "FFD1FAE5" if is_ok else "FFFEE2E2"
            val(ws4, r, j, raw, fmt, bg=cell_bg)
        lim_raw = limit/100 if "%" in fmt and limit <= 100 else limit
        val(ws4, r, 8, lim_raw, fmt, bold=True, bg=LGRAY)

    apply_border(ws4, 2, 8, 1, 8)
    set_col_widths(ws4, [26] + [10]*6 + [10])

    path = os.path.join(OUT, "investment_banking_complete.xlsx")
    wb.save(path)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 6. PROMPT FILES
# ─────────────────────────────────────────────────────────────────────────────

def build_prompts():

    board = """You are a senior finance professional preparing a board-level presentation for the executive committee and board of directors.

Dataset: PowerGrid Utilities Corp — utilities_financial_complete.xlsx (12 months of financial data across 5 tabs: Summary, Income Statement, Balance Sheet, Cash Flow, Risk).

Your task: Build a complete executive board deck with 15 or more slides that tells the full business story of the year. Do NOT ask which slides to create or request clarification. Instead:

1. ANALYZE the data — read all 5 tabs, form your own interpretation of performance, trends, and anomalies.
2. IDENTIFY the key narrative — what is the central financial story? Growth? Margin pressure? Strong cash generation? Risk management?
3. DECIDE the slide structure — choose the sequence that best communicates the story to a board audience.
4. BUILD the full presentation — each slide must be self-contained with a clear title, insight headline, and supporting data.

Required slide coverage:
- Executive Summary: One-page snapshot of the year
- Performance vs Plan: Revenue, EBITDA, Net Income actuals vs targets
- Revenue Drivers: Mix, volume, pricing commentary
- Margin Analysis: Gross, EBITDA, Net margin bridge
- Liquidity & Cash Flow: Operating cash generation, FCF, working capital
- Operational Efficiency: OpEx as % of revenue, cost trend
- Balance Sheet Health: Leverage ratios, debt maturity, covenant status
- Capital Allocation: CapEx, dividends, buybacks
- Risk Dashboard: Covenant, regulatory, operational, market risks
- Outlook & Guidance: FY forecast, key assumptions, sensitivities
- Appendix: Detailed financials, reconciliations

Visual standards:
- Executive, minimal, data-forward design
- Each slide: one clear message, one supporting chart or table
- Use precise numbers (no rounding to the nearest 10M unless appropriate)
- Flag any variances >5% from prior period
- Green for favorable, red for unfavorable, consistent throughout

Process: As you build each slide, review it before moving to the next. Auto-correct any layout inconsistencies, number formatting errors, or narrative contradictions. The deck must be presentation-ready without any further editing."""

    variance = """You are a financial analyst expert building a reusable variance analysis application.

You have access to variance-analysis.md which contains the full methodology. Apply it strictly to the dataset provided.

Build an interactive variance analysis application that:

1. AUTO-DETECTS the input format:
   - Identify line items and comparison columns automatically
   - Recognize column variations: Budget/Plan/Forecast/Actual/Prior/Target/Realized
   - Handle both USD amounts and percentages
   - Work with any number of rows (3 to 300+)

2. OUTPUT STRUCTURE (in this exact order):
   a) Header Summary Box — total favorable/unfavorable variance, materiality count, period
   b) Top Drivers Panel — top 5 favorable and top 5 unfavorable variances with impact amounts
   c) Full Variance Table — sortable by: Variance $, Variance %, Line Item name
   d) Materiality Filter — toggle to show only material variances (>10% AND >$100K)
   e) Click-to-Explain — click any line item to get: What Changed | $ Impact | Root Cause Driver | Recommended Action

3. DRIVER CLASSIFICATION (auto-apply):
   - Price variance: unit rate change, rate adjustment
   - Volume variance: quantity, headcount, units
   - Mix variance: channel, product, geography shift
   - Timing variance: phasing, acceleration, delay
   - One-time: restructuring, write-off, non-recurring

4. FORMATTING:
   - Favorable = Green background, + prefix
   - Unfavorable = Red background, - prefix
   - Material items = Bold + flag icon
   - Immaterial = Gray, normal weight

CRITICAL RULES:
- Make all assumptions yourself — do not ask the user for clarification
- The app must work with different file formats without rebuilding
- If a column label is ambiguous, default to: first numeric column = Plan/Budget, last numeric column = Actual
- Always show the variance direction (F = Favorable, U = Unfavorable) next to every number
- Test with at least 3 different mental scenarios before finalizing"""

    dashboard = """You are a senior management consultant building an investment banking performance dashboard.

Dataset: AlphaBank Investment Banking — investment_banking_complete.xlsx (6 months H1 2025, 4 tabs: Trading, Deals, Clients, Risk).

PHASE 1 — DATA VALIDATION (do this first, before any visuals):
- Validate all numeric fields for completeness and consistency
- Understand the time periods covered
- Identify data quality issues (missing values, outliers, format inconsistencies)
- Fix or flag any issues found
- Document your data validation findings in a brief summary

PHASE 2 — DASHBOARD BUILD:
Construct a management-pack-quality dashboard with 4 tab navigation:

TAB 1: OVERVIEW
- H1 headline KPIs: Total Trading Revenue, Deal Count, Win Rate, Total Fees, AUM managed
- Period-over-period trend (month-by-month sparklines)
- Executive narrative: 3-4 sentences answering "How did the business perform in H1?"
- Traffic light status for each business line

TAB 2: TRADING
- Revenue by desk (Fixed Income, Equities, Derivatives) — monthly trend chart
- Win rate analysis with benchmark comparison
- Month-over-month variance table with driver commentary
- Best and worst performing months highlighted

TAB 3: DEALS
- Pipeline funnel: Won / Lost / Pipeline counts and values
- Revenue by sector — ranked bar chart
- Deal size distribution — histogram
- Top 5 deals by fee, Top 5 by size
- Conversion rate analysis (Pipeline to Won)

TAB 4: CLIENTS & RISK
- Client AUM ranking — horizontal bar chart
- Revenue per client with Tier color coding
- Risk utilization gauge: VaR vs Limit (125-155M vs 200M limit)
- Monthly VaR trend with limit line
- Concentration risk heatmap

ANALYTICAL STANDARDS:
Answer explicitly in the dashboard:
1. How did the overall business perform vs H1 expectations?
2. Which division (Trading/Deals/Clients) over- or underperformed?
3. What are the top 3 opportunities for H2?
4. What are the top 3 risks requiring management attention?

Design: Real management pack structure. No decorative elements. Every visual must drive a decision or insight."""

    path_b = os.path.join(OUT, "board_deck_prompt.txt")
    with open(path_b, "w") as f: f.write(board)
    print(f"  Created: {path_b}")

    path_v = os.path.join(OUT, "variance_app_prompt.txt")
    with open(path_v, "w") as f: f.write(variance)
    print(f"  Created: {path_v}")

    path_d = os.path.join(OUT, "dashboard_prompt.txt")
    with open(path_d, "w") as f: f.write(dashboard)
    print(f"  Created: {path_d}")


# ─────────────────────────────────────────────────────────────────────────────
# 7. variance_analysis.md
# ─────────────────────────────────────────────────────────────────────────────

def build_variance_md():
    content = """# Variance Analysis Methodology — Claude Design Finance

## 1. MATERIALITY THRESHOLDS

A variance is **Material** when BOTH conditions are met:
- Absolute variance exceeds **10%** of the plan/budget figure, AND
- Absolute dollar variance exceeds **$100,000**

A variance is **Immaterial** when either condition fails.
Flag material variances with bold formatting and a warning icon.

---

## 2. DRIVER DECOMPOSITION FRAMEWORK

For every material variance, decompose into one or more of these drivers:

| Driver | Definition | Example |
|--------|-----------|---------|
| **Price** | Change in unit rate, fee, or cost per unit | Rate increase from $45 to $52/hour |
| **Volume** | Change in quantity, headcount, or units sold | 1,200 units sold vs 1,400 planned |
| **Mix** | Shift in channel, product, or geographic composition | Higher proportion of low-margin SKUs |
| **Timing** | Revenue or cost recognized in a different period | Q3 campaign pulled forward to Q2 |
| **One-time** | Non-recurring items: restructuring, write-offs, windfalls | $2.3M asset impairment charge |

---

## 3. NARRATIVE STRUCTURE

Every explained variance must follow this 4-part structure:

```
What Changed   | Revenue was $843K above plan (+6.7%)
$ Impact       | +$843,000 favorable
Driver         | Volume: E-commerce orders grew 18% vs planned 12%
Action         | Sustain: Digital marketing budget increased for Q3
```

---

## 4. FAVORABLE vs UNFAVORABLE CLASSIFICATION

| Account Type | Actual > Plan | Actual < Plan |
|-------------|--------------|--------------|
| Revenue / Income | **Favorable (F)** | Unfavorable (U) |
| Cost / Expense | Unfavorable (U) | **Favorable (F)** |
| Margin / Profit | **Favorable (F)** | Unfavorable (U) |
| Debt / Liability | Unfavorable (U) | **Favorable (F)** |

---

## 5. COLOR CODING STANDARD

| Status | Background | Text | Prefix |
|--------|-----------|------|--------|
| Favorable (material) | `#D1FAE5` (green-100) | `#16A34A` (green-700) | `▲ +` |
| Unfavorable (material) | `#FEE2E2` (red-100) | `#DC2626` (red-700) | `▼ -` |
| Favorable (immaterial) | `#F8FAFC` (gray-50) | `#64748B` (gray-500) | `+` |
| Unfavorable (immaterial) | `#F8FAFC` (gray-50) | `#64748B` (gray-500) | `-` |
| Neutral / Zero | White | Gray | `—` |

---

## 6. REPORTING FORMAT RULES

- **Dollar amounts**: Use `$#,##0` format. Show thousands with comma. No cents unless < $10K.
- **Percentages**: Show to one decimal place. Always show sign: `+6.7%` or `-3.2%`.
- **Direction indicator**: Always include F (Favorable) or U (Unfavorable) tag.
- **Sort order default**: Most impactful unfavorable variances first, then favorable.
- **Subtotals**: Show subtotal for each category group before the grand total.

---

## 7. COLUMN DETECTION LOGIC

When reading an input file, auto-detect columns using this priority:

1. Exact match: `Budget`, `Plan`, `Forecast`, `Target`, `Actual`, `Realized`, `Prior`, `Prior Year`
2. Fuzzy match: `Bud`, `Fcst`, `Act`, `PY`, `LY`, `Curr`
3. Default fallback: First numeric column = Plan, Last numeric column = Actual

The **variance** is always: `Actual - Plan` (or equivalent).
The **variance %** is always: `(Actual - Plan) / |Plan| × 100`.

---

## 8. AUTOMATED COMMENTARY TEMPLATES

Use these templates for auto-generating narrative when manual commentary is unavailable:

**Revenue above plan:**
> "[Account] was [+$X / +Y%] above plan, driven by [driver]. This represents a [favorable/unfavorable] outcome for the period."

**Cost above budget:**
> "[Account] exceeded budget by [$X / Y%]. Primary driver: [driver]. Recommend [action] to bring back within tolerance."

**Immaterial variance:**
> "[Account] variance of [$X / Y%] is within acceptable tolerance — no action required."

---

## 9. QUALITY CONTROL CHECKLIST

Before finalizing any variance report, verify:
- [ ] All material variances have driver commentary
- [ ] Favorable/Unfavorable classification is correct for account type
- [ ] Subtotals and grand totals mathematically reconcile
- [ ] Percentages calculated on absolute plan value (no division by negative base)
- [ ] One-time items are clearly flagged and excluded from run-rate analysis
- [ ] Comparison period labels are unambiguous (e.g., "Budget FY25" not just "Budget")
"""
    path = os.path.join(OUT, "variance_analysis.md")
    with open(path, "w") as f: f.write(content)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 8. workflow_config.json
# ─────────────────────────────────────────────────────────────────────────────

def build_config():
    config = {
        "project": "Claude Design Finance",
        "version": "1.0.0",
        "generated": "2026-05-01",
        "description": "Automated financial analysis workflows for Claude Design",
        "workflows": {
            "board_deck": {
                "name": "Board Deck Generator",
                "prompt_file": "board_deck_prompt.txt",
                "dataset": "utilities_financial_complete.xlsx",
                "estimated_time_minutes": 15,
                "output": "Executive board presentation (15+ slides)",
                "tabs_used": ["Summary", "Income Statement", "Balance Sheet", "Cash Flow", "Risk"],
                "use_case": "Quarterly board meeting, investor relations, annual review"
            },
            "variance_app": {
                "name": "Variance Analysis App Builder",
                "prompt_file": "variance_app_prompt.txt",
                "methodology_file": "variance_analysis.md",
                "compatible_datasets": [
                    "variance_retail.csv",
                    "variance_manufacturing.xlsx",
                    "variance_services.xlsx"
                ],
                "estimated_time_minutes": 10,
                "output": "Interactive variance analysis application",
                "use_case": "Monthly close, budget review, FP&A reporting"
            },
            "dashboard": {
                "name": "Investment Banking Dashboard",
                "prompt_file": "dashboard_prompt.txt",
                "dataset": "investment_banking_complete.xlsx",
                "estimated_time_minutes": 20,
                "output": "4-tab management pack dashboard",
                "tabs_used": ["Trading", "Deals", "Clients", "Risk"],
                "use_case": "Daily P&L review, management reporting, risk monitoring"
            }
        },
        "datasets": {
            "utilities_financial_complete.xlsx": {
                "entity": "PowerGrid Utilities Corp",
                "period": "FY 2025 (12 months)",
                "currency": "USD Millions",
                "tabs": ["Summary", "Income Statement", "Balance Sheet", "Cash Flow", "Risk"],
                "key_metrics": {
                    "revenue_range_M": [480, 560],
                    "ebitda_range_M": [195, 245],
                    "customers_B": [2.55, 2.64],
                    "ebitda_margin_pct": [39, 43]
                }
            },
            "investment_banking_complete.xlsx": {
                "entity": "AlphaBank Investment Banking",
                "period": "H1 2025 (6 months)",
                "currency": "USD Millions",
                "tabs": ["Trading", "Deals", "Clients", "Risk"],
                "key_metrics": {
                    "deals": 20,
                    "clients": 10,
                    "var_limit_M": 200,
                    "var_range_M": [125, 155]
                }
            },
            "variance_retail.csv": {
                "entity": "Retail Co (generic)",
                "period": "Single period",
                "currency": "USD",
                "format": "CSV",
                "columns": ["Account", "Plan", "Actual", "Prior"]
            },
            "variance_manufacturing.xlsx": {
                "entity": "Precision Manufacturing Inc",
                "period": "Single period",
                "currency": "USD",
                "tab": "P&L",
                "columns": ["Cost_Category", "Budget", "Forecast", "Actual"]
            },
            "variance_services.xlsx": {
                "entity": "Apex Consulting Group",
                "period": "Single period",
                "currency": "USD",
                "tab": "Summary",
                "columns": ["Revenue_Stream", "Target", "Realized", "Prior_Year"]
            }
        },
        "validation": {
            "script": "validate_datasets.py",
            "run_command": "python3 validate_datasets.py",
            "checks": [
                "Excel tab structure",
                "Financial balance (Assets = Liabilities + Equity)",
                "Variance calculations",
                "Data quality and completeness"
            ]
        }
    }
    path = os.path.join(OUT, "workflow_config.json")
    with open(path, "w") as f: json.dump(config, f, indent=2)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 9. validate_datasets.py
# ─────────────────────────────────────────────────────────────────────────────

def build_validator():
    code = '''#!/usr/bin/env python3
"""
Claude Design Finance — Dataset Validator
Checks structure, financial balance, variance calculations, and data quality.
"""
import os, csv, sys
from openpyxl import load_workbook

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PASS = "\\033[92m[PASS]\\033[0m"
FAIL = "\\033[91m[FAIL]\\033[0m"
WARN = "\\033[93m[WARN]\\033[0m"
INFO = "\\033[94m[INFO]\\033[0m"

errors = 0
warnings = 0

def check(condition, label, detail=""):
    global errors
    if condition:
        print(f"  {PASS} {label}")
    else:
        print(f"  {FAIL} {label}" + (f" — {detail}" if detail else ""))
        errors += 1

def warn(condition, label, detail=""):
    global warnings
    if condition:
        print(f"  {PASS} {label}")
    else:
        print(f"  {WARN} {label}" + (f" — {detail}" if detail else ""))
        warnings += 1

def section(title):
    print(f"\\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

# ── 1. utilities_financial_complete.xlsx ─────────────────────────────────────
section("utilities_financial_complete.xlsx")
path = os.path.join(SCRIPT_DIR, "utilities_financial_complete.xlsx")
check(os.path.exists(path), "File exists")

if os.path.exists(path):
    wb = load_workbook(path, data_only=True)
    expected_tabs = ["Summary", "Income Statement", "Balance Sheet", "Cash Flow", "Risk"]
    for tab in expected_tabs:
        check(tab in wb.sheetnames, f"Tab exists: {tab}")

    # Income Statement: Revenue check
    if "Income Statement" in wb.sheetnames:
        ws = wb["Income Statement"]
        revs = [ws.cell(3, j).value for j in range(2, 14)]
        valid_revs = [v for v in revs if v is not None and isinstance(v, (int, float))]
        check(len(valid_revs) == 12, "Income Statement: 12 months of Revenue data")
        if valid_revs:
            check(all(480 <= v <= 560 for v in valid_revs),
                  "Revenue within [480-560]M range",
                  f"Min={min(valid_revs):.1f}, Max={max(valid_revs):.1f}")

    # Balance Sheet: Assets = L + E check
    if "Balance Sheet" in wb.sheetnames:
        ws = wb["Balance Sheet"]
        # Row 6 = Total Assets, Row 13 = Total L+E
        assets = [ws.cell(6, j).value for j in range(2, 6)]
        total_le = [ws.cell(13, j).value for j in range(2, 6)]
        for q_idx, (a, le) in enumerate(zip(assets, total_le), 1):
            if a is not None and le is not None:
                check(abs(a - le) < 0.5,
                      f"Balance Sheet Q{q_idx}: Assets = L+E",
                      f"Assets={a:.1f}, L+E={le:.1f}")

    # Cash Flow: 12 months present
    if "Cash Flow" in wb.sheetnames:
        ws = wb["Cash Flow"]
        cfo = [ws.cell(3, j).value for j in range(2, 14)]
        valid = [v for v in cfo if v is not None and isinstance(v, (int, float))]
        check(len(valid) == 12, "Cash Flow: 12 months of Operating CF data")
        if valid:
            check(all(250 <= v <= 340 for v in valid),
                  "Operating CF within [250-340]M range",
                  f"Min={min(valid):.1f}, Max={max(valid):.1f}")

# ── 2. variance_retail.csv ────────────────────────────────────────────────────
section("variance_retail.csv")
path_csv = os.path.join(SCRIPT_DIR, "variance_retail.csv")
check(os.path.exists(path_csv), "File exists")

if os.path.exists(path_csv):
    with open(path_csv) as f:
        rows = list(csv.reader(f))
    check(len(rows) == 9, f"Row count: 9 (header + 8 data)", f"Found: {len(rows)}")
    if rows:
        headers = rows[0]
        check(set(["Account","Plan","Actual","Prior"]).issubset(set(headers)),
              "Required columns present: Account, Plan, Actual, Prior")
    # Variance calc: Gross Profit = Revenue - COGS
    if len(rows) >= 7:
        try:
            rev_act  = float(rows[1][2])
            cogs_act = float(rows[5][2])
            gp_act   = float(rows[6][2])
            check(abs(rev_act - cogs_act - gp_act) < 1,
                  "Gross Profit reconciles: Revenue - COGS",
                  f"{rev_act:.0f} - {cogs_act:.0f} = {rev_act-cogs_act:.0f} vs {gp_act:.0f}")
        except Exception as e:
            warn(False, f"Could not verify GP reconciliation: {e}")

# ── 3. variance_manufacturing.xlsx ────────────────────────────────────────────
section("variance_manufacturing.xlsx")
path_m = os.path.join(SCRIPT_DIR, "variance_manufacturing.xlsx")
check(os.path.exists(path_m), "File exists")

if os.path.exists(path_m):
    wb = load_workbook(path_m, data_only=True)
    check("P&L" in wb.sheetnames, "Tab exists: P&L")
    if "P&L" in wb.sheetnames:
        ws = wb["P&L"]
        headers = [ws.cell(2, j).value for j in range(1, 6)]
        expected = ["Cost_Category","Budget","Forecast","Actual","Variance"]
        check(headers == expected, f"Column headers match: {expected}",
              f"Found: {headers}")
        # Total row check
        budgets = [ws.cell(r, 2).value for r in range(3, 8)]
        actuals = [ws.cell(r, 4).value for r in range(3, 8)]
        valid_b = [v for v in budgets if v is not None and isinstance(v, (int, float))]
        valid_a = [v for v in actuals if v is not None and isinstance(v, (int, float))]
        check(len(valid_b) == 5, "5 cost category rows present")
        if valid_b and valid_a:
            total_var = sum(valid_a) - sum(valid_b)
            total_row_var = ws.cell(8, 5).value
            if total_row_var is not None:
                check(abs(total_var - total_row_var) < 1,
                      "Total variance row reconciles",
                      f"Calc={total_var:.0f}, Row={total_row_var:.0f}")

# ── 4. variance_services.xlsx ─────────────────────────────────────────────────
section("variance_services.xlsx")
path_s = os.path.join(SCRIPT_DIR, "variance_services.xlsx")
check(os.path.exists(path_s), "File exists")

if os.path.exists(path_s):
    wb = load_workbook(path_s, data_only=True)
    check("Summary" in wb.sheetnames, "Tab exists: Summary")
    if "Summary" in wb.sheetnames:
        ws = wb["Summary"]
        headers = [ws.cell(2, j).value for j in range(1, 6)]
        check("Revenue_Stream" in headers, "Column Revenue_Stream present")
        check("Target" in headers and "Realized" in headers, "Target and Realized columns present")
        streams = [ws.cell(r, 1).value for r in range(3, 6)]
        check(all(s is not None for s in streams), "3 revenue streams present")

# ── 5. investment_banking_complete.xlsx ───────────────────────────────────────
section("investment_banking_complete.xlsx")
path_ib = os.path.join(SCRIPT_DIR, "investment_banking_complete.xlsx")
check(os.path.exists(path_ib), "File exists")

if os.path.exists(path_ib):
    wb = load_workbook(path_ib, data_only=True)
    for tab in ["Trading","Deals","Clients","Risk"]:
        check(tab in wb.sheetnames, f"Tab exists: {tab}")

    if "Deals" in wb.sheetnames:
        ws = wb["Deals"]
        deals = [ws.cell(r, 1).value for r in range(3, 23)]
        valid_deals = [d for d in deals if d is not None]
        check(len(valid_deals) == 20, f"20 deals present", f"Found: {len(valid_deals)}")
        statuses = [ws.cell(r, 4).value for r in range(3, 23)]
        valid_st = [s for s in statuses if s in ("Won","Lost","Pipeline")]
        check(len(valid_st) == 20, "All deal statuses valid (Won/Lost/Pipeline)")

    if "Clients" in wb.sheetnames:
        ws = wb["Clients"]
        clients = [ws.cell(r, 1).value for r in range(3, 13)]
        valid_clients = [c for c in clients if c is not None]
        check(len(valid_clients) == 10, f"10 clients present", f"Found: {len(valid_clients)}")

    if "Risk" in wb.sheetnames:
        ws = wb["Risk"]
        var_vals = [ws.cell(3, j).value for j in range(2, 8)]
        valid_var = [v for v in var_vals if v is not None and isinstance(v, (int, float))]
        check(len(valid_var) == 6, "VaR data for 6 months present")

# ── SUMMARY ───────────────────────────────────────────────────────────────────
print(f"\\n{'='*60}")
print(f"  VALIDATION COMPLETE")
print(f"{'='*60}")
print(f"  Errors:   {errors}")
print(f"  Warnings: {warnings}")
if errors == 0:
    print(f"  {PASS} All datasets are valid and production-ready.")
else:
    print(f"  {FAIL} {errors} error(s) found. Review output above.")
sys.exit(0 if errors == 0 else 1)
'''
    path = os.path.join(OUT, "validate_datasets.py")
    with open(path, "w") as f: f.write(code)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# 10. README.md
# ─────────────────────────────────────────────────────────────────────────────

def build_readme():
    content = """# Claude Design Finance

Production-ready financial analysis workflows for Claude Design. Five datasets,
three prompts, one methodology guide, and a validation script.

## Project Structure

```
claude-design-finance/
├── datasets/
│   ├── utilities_financial_complete.xlsx   # 12-month P&U financials (5 tabs)
│   ├── investment_banking_complete.xlsx    # H1 IB data (4 tabs)
│   ├── variance_retail.csv                 # Retail variance (CSV)
│   ├── variance_manufacturing.xlsx         # Mfg cost variance (1 tab)
│   └── variance_services.xlsx              # Services revenue variance (1 tab)
├── board_deck_prompt.txt                   # Board presentation generator
├── variance_app_prompt.txt                 # Reusable variance app builder
├── dashboard_prompt.txt                    # IB management dashboard
├── variance_analysis.md                    # Variance methodology reference
├── workflow_config.json                    # Workflow + dataset registry
├── validate_datasets.py                    # Automated validation script
└── README.md                               # This file
```

## Quick Start

### 1. Validate all datasets
```bash
python3 validate_datasets.py
```
Expected: All green PASS, 0 errors.

### 2. Run a workflow in Claude Design

**Board Deck (Utilities):**
1. Open Claude Design
2. Upload `utilities_financial_complete.xlsx`
3. Paste `board_deck_prompt.txt` and send

**Variance Analysis App:**
1. Upload any variance file (retail CSV, manufacturing, or services XLSX)
2. Paste `variance_app_prompt.txt` and send
3. The app auto-detects your format

**IB Dashboard:**
1. Upload `investment_banking_complete.xlsx`
2. Paste `dashboard_prompt.txt` and send

## Workflows

| Workflow | Dataset | Est. Time | Output |
|----------|---------|-----------|--------|
| Board Deck | utilities_financial_complete.xlsx | 15 min | 15+ slide executive deck |
| Variance App | Any variance file | 10 min | Interactive analysis app |
| IB Dashboard | investment_banking_complete.xlsx | 20 min | 4-tab management pack |

## Dataset Reference

### utilities_financial_complete.xlsx
- **Entity:** PowerGrid Utilities Corp
- **Period:** FY 2025 (12 months)
- **Revenue:** USD 480-560M/month
- **EBITDA Margin:** 39-43%
- **Tabs:** Summary, Income Statement, Balance Sheet, Cash Flow, Risk

### investment_banking_complete.xlsx
- **Entity:** AlphaBank Investment Banking
- **Period:** H1 2025 (6 months)
- **Trading desks:** Fixed Income, Equities, Derivatives
- **Deals:** 20 (Won/Lost/Pipeline)
- **Clients:** 10 (Tier 1-3)
- **Tabs:** Trading, Deals, Clients, Risk

### Variance Files
| File | Entity | Format | Columns |
|------|--------|--------|---------|
| variance_retail.csv | Retail Co | CSV | Account, Plan, Actual, Prior |
| variance_manufacturing.xlsx | Precision Mfg | Excel | Cost_Category, Budget, Forecast, Actual |
| variance_services.xlsx | Apex Consulting | Excel | Revenue_Stream, Target, Realized, Prior_Year |

## Variance Methodology

See `variance_analysis.md` for the complete framework including:
- Materiality thresholds (10% AND $100K)
- Driver classification (Price/Volume/Mix/Timing/One-time)
- Narrative structure (What Changed | Impact | Driver | Action)
- Color coding standards
- Column auto-detection logic

## Troubleshooting

**Validation fails with "File not found":**
Run `python3 generate_all.py` from this directory to regenerate all files.

**Claude asks for clarification:**
All prompts are designed to be self-directive. Add "Do not ask any questions.
Proceed with your best assumptions." to any prompt if needed.

**Excel file won't open:**
Requires Excel 2016+, LibreOffice 6+, or Google Sheets. All files use
standard .xlsx format with no macros.

## Generation

All files generated by `generate_all.py` using Python + openpyxl.
Data is seeded (random.seed=42) for reproducibility.
Re-run `python3 generate_all.py` to regenerate identical files.
"""
    path = os.path.join(OUT, "README.md")
    with open(path, "w") as f: f.write(content)
    print(f"  Created: {path}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\nClaude Design Finance — Generating all files...")
    print(f"Output directory: {OUT}\n")

    print("[ Datasets ]")
    build_utilities()
    build_variance_retail()
    build_variance_manufacturing()
    build_variance_services()
    build_ib()

    print("\n[ Prompts & Methodology ]")
    build_prompts()
    build_variance_md()

    print("\n[ Config & Docs ]")
    build_config()
    build_readme()
    build_validator()

    print("\n[ Done ] All files generated successfully.")
    print(f"  Run: python3 {os.path.join(OUT, 'validate_datasets.py')}")
