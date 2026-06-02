# Variance Analysis Methodology — Claude Design Finance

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
