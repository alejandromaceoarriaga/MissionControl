"""
Banking Dataset — Complete Analysis Generator
Input: 3db27521-banking_dataset.xlsx (10,000 records)
Output: banking_analysis_report.xlsx + banking_analysis_dashboard.html
"""
import os, statistics
from collections import defaultdict, Counter
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.series import DataPoint

SRC  = "/root/.claude/uploads/4265b593-9caf-43e2-b4c2-a9d0a99b2fe4/3db27521-banking_dataset.xlsx"
OUT  = "/home/user/MissionControl/claude-design-finance"

# ── STYLES ──────────────────────────────────────────────────────────────────
NAVY  = "FF0F2D5E"; BLUE  = "FF1E3A8A"; LGRAY = "FFF1F5F9"
WHITE = "FFFFFFFF"; GREEN = "FF16A34A"; RED   = "FFDC2626"
AMBER = "FFD97706"; TEAL  = "FF0D9488"

def thin():
    s = Side(border_style="thin", color="FFCBD5E1")
    return Border(left=s, right=s, top=s, bottom=s)

def hdr(ws, r, c, text, bg=NAVY, fg=WHITE, align="center", wrap=False):
    cell = ws.cell(r, c, text)
    cell.font = Font(bold=True, color=fg, size=10)
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.alignment = Alignment(horizontal=align, vertical="center", wrap_text=wrap)
    return cell

def cel(ws, r, c, v, fmt=None, bold=False, fg="FF000000", bg=None, align="right"):
    cell = ws.cell(r, c, v)
    cell.font = Font(bold=bold, color=fg, size=10)
    cell.alignment = Alignment(horizontal=align, vertical="center")
    if fmt:  cell.number_format = fmt
    if bg:   cell.fill = PatternFill("solid", fgColor=bg)
    return cell

def border_range(ws, r1, r2, c1, c2):
    for r in range(r1, r2+1):
        for c in range(c1, c2+1):
            ws.cell(r, c).border = thin()

def col_w(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

def title_row(ws, text, cols, row=1):
    ws.merge_cells(f"A{row}:{get_column_letter(cols)}{row}")
    c = ws[f"A{row}"]
    c.value = text
    c.font = Font(bold=True, size=13, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[row].height = 30

# ── LOAD DATA ───────────────────────────────────────────────────────────────
print("Loading dataset...")
src_wb = load_workbook(SRC, data_only=True)
src_ws = src_wb["Sheet1"]
rows = []
for r in range(2, src_ws.max_row + 1):
    v = lambda c: src_ws.cell(r, c).value
    if v(1):
        rows.append({
            "id":    v(1), "customer": v(2), "at": v(3),
            "branch":v(4), "txn_type": v(5),
            "amount":float(v(6)) if v(6) else 0,
            "balance":float(v(7)) if v(7) else 0,
            "cur":   v(8),
        })

N = len(rows)
print(f"  {N:,} records loaded.")

# ── PRE-COMPUTE AGGREGATES ──────────────────────────────────────────────────
total_vol    = sum(r["amount"] for r in rows)
total_bal    = sum(r["balance"] for r in rows)
avg_bal      = total_bal / N
avg_txn      = total_vol / N
credits      = [r for r in rows if r["txn_type"] == "Credit"]
debits       = [r for r in rows if r["txn_type"] == "Debit"]
credit_vol   = sum(r["amount"] for r in credits)
debit_vol    = sum(r["amount"] for r in debits)
net_flow     = credit_vol - debit_vol
hi_val       = [r for r in rows if r["balance"] > 90000]

# Branch aggregates
branch_agg = defaultdict(lambda:{"n":0,"cr":0,"dr":0,"cr_v":0,"dr_v":0,"bals":[],"ats":Counter(),"curs":Counter()})
for r in rows:
    b = r["branch"]
    branch_agg[b]["n"]    += 1
    branch_agg[b]["bals"].append(r["balance"])
    branch_agg[b]["ats"][r["at"]] += 1
    branch_agg[b]["curs"][r["cur"]] += 1
    if r["txn_type"] == "Credit": branch_agg[b]["cr"] += 1; branch_agg[b]["cr_v"] += r["amount"]
    else:                          branch_agg[b]["dr"] += 1; branch_agg[b]["dr_v"] += r["amount"]

branches = sorted(branch_agg, key=lambda x: branch_agg[x]["n"], reverse=True)

# Account type aggregates
at_agg = defaultdict(lambda:{"n":0,"cr":0,"dr":0,"cr_v":0,"dr_v":0,"bals":[]})
for r in rows:
    k = r["at"]
    at_agg[k]["n"] += 1; at_agg[k]["bals"].append(r["balance"])
    if r["txn_type"] == "Credit": at_agg[k]["cr"] += 1; at_agg[k]["cr_v"] += r["amount"]
    else:                          at_agg[k]["dr"] += 1; at_agg[k]["dr_v"] += r["amount"]

account_types = sorted(at_agg, key=lambda x: at_agg[x]["n"], reverse=True)

# Currency aggregates
cur_agg = defaultdict(lambda:{"n":0,"amounts":[],"balances":[],"cr_v":0,"dr_v":0})
for r in rows:
    c = r["cur"]
    cur_agg[c]["n"] += 1
    cur_agg[c]["amounts"].append(r["amount"])
    cur_agg[c]["balances"].append(r["balance"])
    if r["txn_type"] == "Credit": cur_agg[c]["cr_v"] += r["amount"]
    else:                          cur_agg[c]["dr_v"] += r["amount"]

currencies = sorted(cur_agg, key=lambda x: cur_agg[x]["n"], reverse=True)

# Amount percentiles
amounts_sorted = sorted(r["amount"] for r in rows if r["amount"] > 0)
p25  = amounts_sorted[int(N*0.25)]
p50  = amounts_sorted[int(N*0.50)]
p75  = amounts_sorted[int(N*0.75)]
p90  = amounts_sorted[int(N*0.90)]
p99  = amounts_sorted[int(N*0.99)]
stdev_amt = statistics.stdev(r["amount"] for r in rows)

# ── BUILD EXCEL REPORT ──────────────────────────────────────────────────────
wb = Workbook()
wb.remove(wb.active)

# ================================================================
#  TAB 1: EXECUTIVE SUMMARY
# ================================================================
ws1 = wb.create_sheet("Executive Summary")
ws1.sheet_view.showGridLines = False
title_row(ws1, "Banking Portfolio Analysis — Executive Summary  |  10,000 Accounts", 8)

# KPI Block headers
kpi_labels = ["Metric", "Value", "Detail", "Benchmark / Insight"]
for j, h in enumerate(kpi_labels, 1):
    hdr(ws1, 2, j, h, bg=BLUE, align="left" if j == 1 else "center")
ws1.merge_cells("C2:D2")
hdr(ws1, 2, 3, "Detail / Context", bg=BLUE, align="left")

kpi_rows = [
    ("Portfolio Size",          f"{N:,} accounts",           f"8 branches | 5 currencies",       "Well-diversified across geography"),
    ("Total Transaction Volume",f"{total_vol:,.0f}",          f"Avg per txn: {avg_txn:,.0f}",     "Txn range: $11 — $5,000 (uniform dist.)"),
    ("Total Deposits (Balance)", f"{total_bal:,.0f}",         f"Avg balance: {avg_bal:,.0f}",     "All currencies combined"),
    ("Net Cash Flow",           f"{net_flow:+,.0f}",           f"Credit: {credit_vol:,.0f}",       "Credit > Debit: net inflow position"),
    ("Credit Ratio",            f"{len(credits)/N*100:.1f}%", f"{len(credits):,} credits",        ">50% credits = healthy deposit growth"),
    ("High-Value Accounts",     f"{len(hi_val):,} ({len(hi_val)/N*100:.1f}%)", "Balance > 90,000","Top 10.5% by balance — concentration low"),
    ("Avg Transaction Amount",  f"{avg_txn:,.2f}",            f"Median: {p50:,.2f}",              "Symmetric distribution — no skew"),
    ("Largest Branch",          "Philadelphia (1,288)",        "12.9% of portfolio",               "Balanced — range 1,183–1,288 accounts"),
    ("Top Account Type",        "Savings (2,580)",             "25.8% of portfolio",               "Roughly equal across all 4 types"),
    ("Dominant Currency",       "JPY (2,041)",                 "20.4% of accounts",               "Multi-currency: USD/EUR/JPY/GBP/INR"),
]

for i, (m, v, d, ins) in enumerate(kpi_rows):
    r = i + 3
    bg = LGRAY if i % 2 == 0 else WHITE
    cel(ws1, r, 1, m,   align="left",   bold=True,  bg=bg)
    cel(ws1, r, 2, v,   align="center", bold=True,  bg=bg, fg=NAVY)
    ws1.cell(r, 3).value = d
    ws1.cell(r, 3).font  = Font(size=10, color="FF475569")
    ws1.cell(r, 3).alignment = Alignment(horizontal="left", vertical="center")
    ws1.cell(r, 3).fill  = PatternFill("solid", fgColor=bg)
    ws1.merge_cells(f"C{r}:D{r}")

border_range(ws1, 2, 12, 1, 4)
col_w(ws1, [30, 22, 34, 0])

# Branch mini-table
row_off = 14
hdr(ws1, row_off, 1, "Branch Performance Summary", bg=NAVY)
ws1.merge_cells(f"A{row_off}:H{row_off}")
for j, h in enumerate(["Branch","Accounts","Cr Vol","Dr Vol","Net Flow","Avg Balance","Top Account Type","Net Flow Signal"], 1):
    hdr(ws1, row_off+1, j, h, bg=BLUE, wrap=True)
for i, b in enumerate(branches):
    r = row_off + 2 + i
    d = branch_agg[b]
    net = d["cr_v"] - d["dr_v"]
    avg_b = statistics.mean(d["bals"])
    top_at = d["ats"].most_common(1)[0][0]
    bg = LGRAY if i % 2 == 0 else WHITE
    cel(ws1, r, 1, b,               align="left", bg=bg)
    cel(ws1, r, 2, d["n"],          "#,##0", bg=bg)
    cel(ws1, r, 3, d["cr_v"],       "#,##0", bg=bg)
    cel(ws1, r, 4, d["dr_v"],       "#,##0", bg=bg)
    cel(ws1, r, 5, net,             "+#,##0;-#,##0", bold=True,
        fg=GREEN if net>0 else RED, bg=bg)
    cel(ws1, r, 6, avg_b,           "#,##0", bg=bg)
    cel(ws1, r, 7, top_at,          align="left", bg=bg)
    signal = "Positive" if net > 50000 else "Neutral" if net >= 0 else "Outflow"
    sig_fg = GREEN if net > 50000 else TEAL if net >= 0 else RED
    cel(ws1, r, 8, signal, align="center", bold=True, fg=sig_fg, bg=bg)

border_range(ws1, row_off, row_off+1+len(branches), 1, 8)
col_w(ws1, [16, 10, 14, 14, 14, 14, 22, 14])

# ================================================================
#  TAB 2: BRANCH ANALYSIS
# ================================================================
ws2 = wb.create_sheet("Branch Analysis")
ws2.sheet_view.showGridLines = False
title_row(ws2, "Branch-Level Analysis — Volume, Flow, Balance & Currency Exposure", 9)
ws2.freeze_panes = "B3"

for j, h in enumerate(["Branch","Accounts","Cr Count","Dr Count","Cr/Dr Ratio",
                         "Cr Volume","Dr Volume","Net Flow","Avg Balance","Median Balance"], 1):
    hdr(ws2, 2, j, h, bg=BLUE, wrap=True)

sys_avg_bal = avg_bal
for i, b in enumerate(branches):
    r = i + 3
    d = branch_agg[b]
    net = d["cr_v"] - d["dr_v"]
    avg_b = statistics.mean(d["bals"])
    med_b = statistics.median(d["bals"])
    ratio = d["cr"] / (d["cr"] + d["dr"])
    bg = LGRAY if i % 2 == 0 else WHITE
    cel(ws2, r, 1,  b,      align="left",bg=bg, bold=True)
    cel(ws2, r, 2,  d["n"], "#,##0",  bg=bg)
    cel(ws2, r, 3,  d["cr"],"#,##0",  bg=bg)
    cel(ws2, r, 4,  d["dr"],"#,##0",  bg=bg)
    cel(ws2, r, 5,  ratio,  "0.0%",   bg=bg,
        fg=GREEN if ratio > 0.51 else RED if ratio < 0.49 else AMBER)
    cel(ws2, r, 6,  d["cr_v"], "#,##0", bg=bg)
    cel(ws2, r, 7,  d["dr_v"], "#,##0", bg=bg)
    cel(ws2, r, 8,  net,       "+#,##0;-#,##0", bold=True,
        fg=GREEN if net > 0 else RED, bg=bg)
    bal_fg = TEAL if avg_b > sys_avg_bal else "FF000000"
    cel(ws2, r, 9,  avg_b, "#,##0", fg=bal_fg, bg=bg)
    cel(ws2, r, 10, med_b, "#,##0", bg=bg)

border_range(ws2, 2, 2+len(branches), 1, 10)
col_w(ws2, [16, 10, 10, 10, 12, 14, 14, 14, 14, 14])

# Currency exposure per branch
row_off2 = 2 + len(branches) + 2
hdr(ws2, row_off2, 1, "Currency Exposure by Branch (Account Count)", bg=NAVY)
cur_list = sorted(cur_agg)
ws2.merge_cells(f"A{row_off2}:{get_column_letter(1+len(cur_list)+1)}{row_off2}")
for j, c in enumerate(["Branch"] + cur_list + ["Total"], 1):
    hdr(ws2, row_off2+1, j, c, bg=BLUE)

for i, b in enumerate(branches):
    r = row_off2 + 2 + i
    bg = LGRAY if i % 2 == 0 else WHITE
    cel(ws2, r, 1, b, align="left", bg=bg, bold=True)
    for j, c in enumerate(cur_list, 2):
        n = branch_agg[b]["curs"].get(c, 0)
        pct_bg = "FFDBEAFE" if n == max(branch_agg[b]["curs"].values()) else bg
        cel(ws2, r, j, n, "#,##0", bg=pct_bg)
    cel(ws2, r, 2+len(cur_list), branch_agg[b]["n"], "#,##0", bold=True, bg=LGRAY)

border_range(ws2, row_off2, row_off2+1+len(branches), 1, 1+len(cur_list)+1)

# ================================================================
#  TAB 3: ACCOUNT TYPE ANALYSIS
# ================================================================
ws3 = wb.create_sheet("Account Type Analysis")
ws3.sheet_view.showGridLines = False
title_row(ws3, "Account Type Deep-Dive — Balance, Flow & Profitability Signals", 9)

for j, h in enumerate(["Account Type","Count","Share %","Avg Balance","Total Balance",
                         "Cr Count","Dr Count","Cr%","Net Volume","Net Vol / Account"], 1):
    hdr(ws3, 2, j, h, bg=BLUE, wrap=True)

for i, at in enumerate(account_types):
    r = i + 3
    d = at_agg[at]
    avg_b  = statistics.mean(d["bals"])
    tot_b  = sum(d["bals"])
    share  = d["n"] / N
    cr_pct = d["cr"] / (d["cr"] + d["dr"])
    net_v  = d["cr_v"] - d["dr_v"]
    net_pa = net_v / d["n"]
    bg = LGRAY if i % 2 == 0 else WHITE
    cel(ws3, r, 1, at,       align="left", bold=True, bg=bg)
    cel(ws3, r, 2, d["n"],   "#,##0",  bg=bg)
    cel(ws3, r, 3, share,    "0.0%",   bg=bg)
    cel(ws3, r, 4, avg_b,    "#,##0",  bg=bg)
    cel(ws3, r, 5, tot_b,    "#,##0",  bg=bg)
    cel(ws3, r, 6, d["cr"],  "#,##0",  bg=bg)
    cel(ws3, r, 7, d["dr"],  "#,##0",  bg=bg)
    cel(ws3, r, 8, cr_pct,   "0.0%",
        fg=GREEN if cr_pct>0.51 else RED if cr_pct<0.49 else AMBER, bg=bg)
    cel(ws3, r, 9, net_v,    "+#,##0;-#,##0",
        bold=True, fg=GREEN if net_v>0 else RED, bg=bg)
    cel(ws3, r, 10, net_pa,  "+#,##0.0;-#,##0.0",
        fg=GREEN if net_pa>0 else RED, bg=bg)

# Totals
r_tot = 3 + len(account_types)
cel(ws3, r_tot, 1, "TOTAL", align="left", bold=True, bg=LGRAY)
cel(ws3, r_tot, 2, N,       "#,##0", bold=True, bg=LGRAY)
cel(ws3, r_tot, 3, 1.0,     "0.0%",  bold=True, bg=LGRAY)
cel(ws3, r_tot, 4, avg_bal, "#,##0", bold=True, bg=LGRAY)
cel(ws3, r_tot, 5, total_bal,"#,##0",bold=True, bg=LGRAY)
cel(ws3, r_tot, 9, net_flow, "+#,##0;-#,##0", bold=True,
    fg=GREEN if net_flow>0 else RED, bg=LGRAY)

border_range(ws3, 2, r_tot, 1, 10)
col_w(ws3, [22, 10, 10, 14, 16, 10, 10, 10, 14, 16])

# ================================================================
#  TAB 4: CURRENCY EXPOSURE
# ================================================================
ws4 = wb.create_sheet("Currency Exposure")
ws4.sheet_view.showGridLines = False
title_row(ws4, "Multi-Currency Exposure Analysis — Risk & Balance Distribution", 8)

for j, h in enumerate(["Currency","Count","Share %","Txn Volume","Avg Txn","Avg Balance",
                         "Max Balance","Cr Volume","Dr Volume","Net Flow"], 1):
    hdr(ws4, 2, j, h, bg=BLUE, wrap=True)

for i, cur in enumerate(currencies):
    r = i + 3
    d = cur_agg[cur]
    avg_a = statistics.mean(d["amounts"]) if d["amounts"] else 0
    avg_b = statistics.mean(d["balances"]) if d["balances"] else 0
    max_b = max(d["balances"]) if d["balances"] else 0
    tot_v = sum(d["amounts"])
    net_v = d["cr_v"] - d["dr_v"]
    share = d["n"] / N
    bg = LGRAY if i % 2 == 0 else WHITE
    cel(ws4, r, 1, cur,    align="center", bold=True, bg=bg)
    cel(ws4, r, 2, d["n"], "#,##0",  bg=bg)
    cel(ws4, r, 3, share,  "0.0%",   bg=bg)
    cel(ws4, r, 4, tot_v,  "#,##0",  bg=bg)
    cel(ws4, r, 5, avg_a,  "#,##0",  bg=bg)
    cel(ws4, r, 6, avg_b,  "#,##0",  bg=bg)
    cel(ws4, r, 7, max_b,  "#,##0",  bg=bg)
    cel(ws4, r, 8, d["cr_v"], "#,##0", bg=bg)
    cel(ws4, r, 9, d["dr_v"], "#,##0", bg=bg)
    cel(ws4, r, 10, net_v, "+#,##0;-#,##0", bold=True,
        fg=GREEN if net_v>0 else RED, bg=bg)

border_range(ws4, 2, 2+len(currencies), 1, 10)
col_w(ws4, [12, 10, 10, 14, 12, 14, 14, 14, 14, 14])

# ================================================================
#  TAB 5: TRANSACTION DISTRIBUTION
# ================================================================
ws5 = wb.create_sheet("Transaction Distribution")
ws5.sheet_view.showGridLines = False
title_row(ws5, "Transaction Amount Distribution — Decile Analysis & Outlier Detection", 6)

# Decile table
deciles = [amounts_sorted[min(int(N*p/10), N-1)] for p in range(0, 11)]
labels_d = ["Min (P0)","P10","P20","P30","P40","P50 (Median)","P60","P70","P80","P90","Max (P100)"]

for j, h in enumerate(["Percentile","Amount","% of Accounts Below","Interpretation"], 1):
    hdr(ws5, 2, j, h, bg=BLUE, align="left" if j in (1,4) else "center")

interpretations = [
    "Floor: smallest single transaction in portfolio",
    "Low tier: transactions under this are bottom 10%",
    "Low-mid: 20% of transactions below this level",
    "Below median: typical small retail transaction",
    "Approaching median: moderate transaction activity",
    "Midpoint: half of all transactions below this",
    "Above median: moderate-high transaction activity",
    "Upper-mid: top 30% of transaction amounts",
    "High tier: top 20% — larger transactions",
    "Very high: top 10% — significant activity",
    "Ceiling: largest single transaction processed",
]

for i, (label, val, interp) in enumerate(zip(labels_d, deciles, interpretations)):
    r = i + 3
    pct = i * 10
    bg = "FFD1FAE5" if pct >= 90 else LGRAY if pct >= 50 else WHITE
    cel(ws5, r, 1, label, align="left",  bold=(pct in (0,50,100)), bg=bg)
    cel(ws5, r, 2, val,   "#,##0.00",    bold=(pct == 50), bg=bg)
    cel(ws5, r, 3, pct/100, "0%",        bg=bg)
    ws5.cell(r, 4).value = interp
    ws5.cell(r, 4).font  = Font(size=10, color="FF475569")
    ws5.cell(r, 4).alignment = Alignment(horizontal="left", vertical="center")
    ws5.cell(r, 4).fill  = PatternFill("solid", fgColor=bg)

border_range(ws5, 2, 13, 1, 4)

# Bucket distribution
row_b = 16
hdr(ws5, row_b, 1, "Volume Buckets", bg=NAVY)
ws5.merge_cells(f"A{row_b}:E{row_b}")
for j, h in enumerate(["Bucket","Count","% Accounts","Total Volume","Avg Amount"], 1):
    hdr(ws5, row_b+1, j, h, bg=BLUE)

buckets = [(0,500,"$0 - $500"),(500,1000,"$500 - $1,000"),(1000,2000,"$1,000 - $2,000"),
           (2000,3000,"$2,000 - $3,000"),(3000,4000,"$3,000 - $4,000"),(4000,5000,"$4,000 - $5,000")]

for i, (lo, hi, label) in enumerate(buckets):
    subset = [r["amount"] for r in rows if lo < r["amount"] <= hi]
    r_i = row_b + 2 + i
    bg = LGRAY if i % 2 == 0 else WHITE
    bar = "█" * int(len(subset)/N*40)
    cel(ws5, r_i, 1, label, align="left", bg=bg)
    cel(ws5, r_i, 2, len(subset), "#,##0", bg=bg)
    cel(ws5, r_i, 3, len(subset)/N, "0.0%", bg=bg)
    cel(ws5, r_i, 4, sum(subset), "#,##0", bg=bg)
    cel(ws5, r_i, 5, sum(subset)/len(subset) if subset else 0, "#,##0.00", bg=bg)

border_range(ws5, row_b, row_b+1+len(buckets), 1, 5)
col_w(ws5, [22, 10, 14, 16, 14, 50])

# ================================================================
#  TAB 6: HIGH VALUE ACCOUNTS
# ================================================================
ws6 = wb.create_sheet("High Value Accounts")
ws6.sheet_view.showGridLines = False
title_row(ws6, f"High-Value Account Segment — Top {len(hi_val):,} Accounts (Balance > 90,000)", 8)
ws6.freeze_panes = "A3"

for j, h in enumerate(["Rank","Account ID","Customer","Account Type","Branch",
                         "Currency","Transaction Amount","Account Balance","Balance vs Avg"], 1):
    hdr(ws6, 2, j, h, bg=BLUE, wrap=True)

hi_sorted = sorted(hi_val, key=lambda x: x["balance"], reverse=True)
for i, rec in enumerate(hi_sorted):
    r = i + 3
    bg = LGRAY if i % 2 == 0 else WHITE
    vs_avg = (rec["balance"] - avg_bal) / avg_bal
    cel(ws6, r, 1, i+1,            align="center", bg=bg)
    cel(ws6, r, 2, rec["id"],      align="left",   bg=bg)
    cel(ws6, r, 3, rec["customer"],align="left",   bg=bg)
    cel(ws6, r, 4, rec["at"],      align="left",   bg=bg)
    cel(ws6, r, 5, rec["branch"],  align="left",   bg=bg)
    cel(ws6, r, 6, rec["cur"],     align="center", bg=bg)
    cel(ws6, r, 7, rec["amount"],  "#,##0.00",     bg=bg)
    cel(ws6, r, 8, rec["balance"], "#,##0.00", bold=True, fg=NAVY, bg=bg)
    cel(ws6, r, 9, vs_avg,         "+0.0%;-0.0%",
        fg=GREEN, bg="FFD1FAE5")

border_range(ws6, 2, 2+len(hi_val), 1, 9)
col_w(ws6, [6, 12, 24, 20, 16, 10, 18, 16, 14])

# ================================================================
#  TAB 7: VARIANCE & OUTLIER ANALYSIS
# ================================================================
ws7 = wb.create_sheet("Variance Analysis")
ws7.sheet_view.showGridLines = False
title_row(ws7, "Variance Analysis — Deviations from System Average & Outlier Flags", 7)

for j, h in enumerate(["Segment","Dimension","Value","System Avg","Variance","Var %","Signal","Action"], 1):
    hdr(ws7, 2, j, h, bg=BLUE, wrap=True)

variance_rows = []
# Balance variances by branch
for b in branches:
    d = branch_agg[b]
    avg_b = statistics.mean(d["bals"])
    var   = avg_b - avg_bal
    var_p = var / avg_bal
    variance_rows.append({
        "seg":"Branch", "dim":b, "val":avg_b, "avg":avg_bal,
        "var":var, "varp":var_p,
        "material": abs(var_p) > 0.05,
    })

# Balance variances by account type
for at in account_types:
    d = at_agg[at]
    avg_b = statistics.mean(d["bals"])
    var   = avg_b - avg_bal
    var_p = var / avg_bal
    variance_rows.append({
        "seg":"Acct Type", "dim":at, "val":avg_b, "avg":avg_bal,
        "var":var, "varp":var_p,
        "material": abs(var_p) > 0.05,
    })

# Txn volume per branch vs system avg branch vol
avg_branch_vol = total_vol / len(branches)
for b in branches:
    d = branch_agg[b]
    vol  = d["cr_v"] + d["dr_v"]
    var  = vol - avg_branch_vol
    varp = var / avg_branch_vol
    variance_rows.append({
        "seg":"Txn Volume", "dim":b, "val":vol, "avg":avg_branch_vol,
        "var":var, "varp":varp,
        "material": abs(varp) > 0.05,
    })

variance_rows.sort(key=lambda x: abs(x["varp"]), reverse=True)

for i, v in enumerate(variance_rows):
    r = i + 3
    is_fav = v["var"] > 0
    is_mat = v["material"]
    bg = "FFD1FAE5" if (is_fav and is_mat) else "FFFEE2E2" if (not is_fav and is_mat) else (LGRAY if i%2==0 else WHITE)
    fg_var = GREEN if is_fav else RED

    actions = {
        True:  "Monitor positive trend; investigate driver for replication.",
        False: "Review allocation strategy; assess if corrective action needed.",
    }
    signal = ("▲ F" if is_fav else "▼ U") + (" [Material]" if is_mat else " [Minor]")

    cel(ws7, r, 1, v["seg"],  align="left",  bg=bg)
    cel(ws7, r, 2, v["dim"],  align="left",  bg=bg)
    cel(ws7, r, 3, v["val"],  "#,##0",       bg=bg)
    cel(ws7, r, 4, v["avg"],  "#,##0",       bg=bg)
    cel(ws7, r, 5, v["var"],  "+#,##0;-#,##0", bold=is_mat, fg=fg_var, bg=bg)
    cel(ws7, r, 6, v["varp"], "+0.0%;-0.0%",   bold=is_mat, fg=fg_var, bg=bg)
    cel(ws7, r, 7, signal, align="center", bold=is_mat, fg=fg_var, bg=bg)
    ws7.cell(r, 8).value = actions[is_fav]
    ws7.cell(r, 8).font  = Font(size=9, color="FF475569", italic=True)
    ws7.cell(r, 8).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws7.cell(r, 8).fill  = PatternFill("solid", fgColor=bg)
    ws7.row_dimensions[r].height = 20

border_range(ws7, 2, 2+len(variance_rows), 1, 8)
col_w(ws7, [14, 22, 14, 14, 14, 10, 16, 50])

# ================================================================
#  TAB 8: CHARTS — KPI VISUAL OVERVIEW
# ================================================================
ws8 = wb.create_sheet("Charts — KPI Overview")
ws8.sheet_view.showGridLines = False
title_row(ws8, "Banking Portfolio — KPI Visual Overview  |  4 Key Dimensions", 14)

# Helper: write a small label above a chart section
def chart_label(ws, r, c, text):
    cell = ws.cell(r, c, text)
    cell.font = Font(bold=True, size=11, color=NAVY)
    cell.alignment = Alignment(horizontal="left", vertical="center")

# ── DATA TABLE A: Branch Net Flow ──────────────────────────────────────────
# Written in cols A-B starting row 3 (hidden data area)
branches_sorted_net = sorted(branches, key=lambda x: branch_agg[x]["cr_v"]-branch_agg[x]["dr_v"], reverse=True)
ws8.cell(3, 1, "Branch"); ws8.cell(3, 2, "Net Flow")
for i, b in enumerate(branches_sorted_net, 1):
    d = branch_agg[b]
    net = d["cr_v"] - d["dr_v"]
    ws8.cell(3+i, 1, b)
    ws8.cell(3+i, 2, net)

# ── DATA TABLE B: Account Type Count ──────────────────────────────────────
ws8.cell(3, 4, "Account Type"); ws8.cell(3, 5, "Count")
for i, at in enumerate(account_types, 1):
    ws8.cell(3+i, 4, at)
    ws8.cell(3+i, 5, at_agg[at]["n"])

# ── DATA TABLE C: Currency Share ──────────────────────────────────────────
ws8.cell(3, 7, "Currency"); ws8.cell(3, 8, "Accounts")
for i, cur in enumerate(currencies, 1):
    ws8.cell(3+i, 7, cur)
    ws8.cell(3+i, 8, cur_agg[cur]["n"])

# ── DATA TABLE D: Volume Buckets ──────────────────────────────────────────
bucket_data = []
for lo, hi, label in buckets:
    subset = [r["amount"] for r in rows if lo < r["amount"] <= hi]
    bucket_data.append((label, len(subset)))
ws8.cell(3, 10, "Bucket"); ws8.cell(3, 11, "Count")
for i, (label, cnt) in enumerate(bucket_data, 1):
    ws8.cell(3+i, 10, label)
    ws8.cell(3+i, 11, cnt)

# ── DATA TABLE E: Credit vs Debit by Branch ───────────────────────────────
ws8.cell(3, 13, "Branch"); ws8.cell(3, 14, "Credits"); ws8.cell(3, 15, "Debits")
for i, b in enumerate(branches_sorted_net, 1):
    d = branch_agg[b]
    ws8.cell(3+i, 13, b)
    ws8.cell(3+i, 14, d["cr"])
    ws8.cell(3+i, 15, d["dr"])

nB = len(branches_sorted_net)
nAT = len(account_types)
nCUR = len(currencies)
nBK = len(bucket_data)

# ── CHART 1: Branch Net Flow (Bar, clustered) ──────────────────────────────
c1 = BarChart()
c1.type = "bar"
c1.grouping = "clustered"
c1.title = "Branch Net Cash Flow"
c1.y_axis.title = "Net Flow ($)"
c1.x_axis.title = "Branch"
c1.style = 10
c1.width = 18; c1.height = 12

cats1 = Reference(ws8, min_col=1, min_row=4, max_row=3+nB)
data1 = Reference(ws8, min_col=2, min_row=3, max_row=3+nB)
c1.add_data(data1, titles_from_data=True)
c1.set_categories(cats1)
c1.series[0].graphicalProperties.solidFill = "1E3A8A"
c1.series[0].graphicalProperties.line.solidFill = "0F2D5E"
ws8.add_chart(c1, "A20")

# ── CHART 2: Account Type Distribution (Bar) ──────────────────────────────
c2 = BarChart()
c2.type = "col"
c2.grouping = "clustered"
c2.title = "Account Type Distribution"
c2.y_axis.title = "Account Count"
c2.x_axis.title = "Type"
c2.style = 10
c2.width = 16; c2.height = 12

cats2 = Reference(ws8, min_col=4, min_row=4, max_row=3+nAT)
data2 = Reference(ws8, min_col=5, min_row=3, max_row=3+nAT)
c2.add_data(data2, titles_from_data=True)
c2.set_categories(cats2)
c2.series[0].graphicalProperties.solidFill = "0D9488"
c2.series[0].graphicalProperties.line.solidFill = "0F766E"
ws8.add_chart(c2, "J20")

# ── CHART 3: Currency Exposure (Pie) ──────────────────────────────────────
c3 = PieChart()
c3.title = "Currency Exposure (by Account Count)"
c3.style = 10
c3.width = 16; c3.height = 12

pie_colors = ["1E3A8A","0D9488","D97706","DC2626","16A34A"]
cats3 = Reference(ws8, min_col=7, min_row=4, max_row=3+nCUR)
data3 = Reference(ws8, min_col=8, min_row=3, max_row=3+nCUR)
c3.add_data(data3, titles_from_data=True)
c3.set_categories(cats3)
for idx, color in enumerate(pie_colors[:nCUR]):
    pt = DataPoint(idx=idx)
    pt.graphicalProperties.solidFill = color
    c3.series[0].dPt.append(pt)
ws8.add_chart(c3, "A40")

# ── CHART 4: Transaction Volume Buckets (Col) ─────────────────────────────
c4 = BarChart()
c4.type = "col"
c4.grouping = "clustered"
c4.title = "Transaction Amount — Volume Buckets"
c4.y_axis.title = "Number of Transactions"
c4.x_axis.title = "Amount Range"
c4.style = 10
c4.width = 16; c4.height = 12

cats4 = Reference(ws8, min_col=10, min_row=4, max_row=3+nBK)
data4 = Reference(ws8, min_col=11, min_row=3, max_row=3+nBK)
c4.add_data(data4, titles_from_data=True)
c4.set_categories(cats4)
c4.series[0].graphicalProperties.solidFill = "D97706"
c4.series[0].graphicalProperties.line.solidFill = "B45309"
ws8.add_chart(c4, "J40")

# ── CHART 5: Credit vs Debit by Branch (Stacked Col) ─────────────────────
c5 = BarChart()
c5.type = "col"
c5.grouping = "stacked"
c5.title = "Credits vs Debits by Branch"
c5.y_axis.title = "Transaction Count"
c5.x_axis.title = "Branch"
c5.style = 10
c5.width = 34; c5.height = 12

cats5 = Reference(ws8, min_col=13, min_row=4, max_row=3+nB)
data5 = Reference(ws8, min_col=14, min_row=3, max_row=3+nB, max_col=15)
c5.add_data(data5, titles_from_data=True)
c5.set_categories(cats5)
c5.series[0].graphicalProperties.solidFill = "16A34A"
c5.series[0].graphicalProperties.line.solidFill = "14532D"
c5.series[1].graphicalProperties.solidFill = "DC2626"
c5.series[1].graphicalProperties.line.solidFill = "7F1D1D"
ws8.add_chart(c5, "A60")

col_w(ws8, [18,14,2,18,12,2,12,10,2,16,10,2,18,10,10])

# SAVE
out_path = os.path.join(OUT, "banking_analysis_report.xlsx")
wb.save(out_path)
print(f"\n  Excel saved: {out_path}")

# ── PRINT KEY FINDINGS for HTML ──────────────────────────────────────────────
print("\n=== KEY FINDINGS FOR DASHBOARD ===")
print(f"N={N} | TotalVol={total_vol:,.0f} | TotalBal={total_bal:,.0f}")
print(f"NetFlow={net_flow:+,.0f} | CreditRatio={len(credits)/N*100:.1f}%")
print(f"AvgTxn={avg_txn:,.2f} | Median={p50:,.2f} | P90={p90:,.2f}")
print(f"HiVal={len(hi_val)} ({len(hi_val)/N*100:.1f}%)")
print("\nBranch Net Flows (sorted):")
for b in sorted(branches, key=lambda x: branch_agg[x]["cr_v"]-branch_agg[x]["dr_v"], reverse=True):
    d = branch_agg[b]
    print(f"  {b}: {d['cr_v']-d['dr_v']:+,.0f} | AvgBal={statistics.mean(d['bals']):,.0f}")
