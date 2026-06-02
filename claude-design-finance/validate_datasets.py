#!/usr/bin/env python3
"""
Claude Design Finance — Dataset Validator
Checks structure, financial balance, variance calculations, and data quality.
"""
import os, csv, sys
from openpyxl import load_workbook

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PASS = "\033[92m[PASS]\033[0m"
FAIL = "\033[91m[FAIL]\033[0m"
WARN = "\033[93m[WARN]\033[0m"
INFO = "\033[94m[INFO]\033[0m"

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
    print(f"\n{'='*60}")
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
        assets = [ws.cell(8, j).value for j in range(2, 6)]
        total_le = [ws.cell(15, j).value for j in range(2, 6)]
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
print(f"\n{'='*60}")
print(f"  VALIDATION COMPLETE")
print(f"{'='*60}")
print(f"  Errors:   {errors}")
print(f"  Warnings: {warnings}")
if errors == 0:
    print(f"  {PASS} All datasets are valid and production-ready.")
else:
    print(f"  {FAIL} {errors} error(s) found. Review output above.")
sys.exit(0 if errors == 0 else 1)
