# Industry and US-market benchmarks

The app reads `app/data/benchmarks_us_2026.csv`: 36 cells in all, six metrics for the industries of
KO, AAPL, NVDA, MCD and AMZN (30 cells) plus one whole-market cell per metric (6 cells). It never downloads data or
opens Excel at runtime. Ratios are decimals, multiples are unscaled, and both use unit `pure`.

## Sources and CSV schema

Source: Aswath Damodaran, NYU Stern, **US industry datasets, January 2026**.
The six metric workbooks show **5 January 2026** as their update date; the extract
was retrieved on **22 November 2026**. The [data catalogue](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/data.html)
contains the originals. Original workbooks are not app or test dependencies; the full
company-level lookup workbook is not committed.

Each CSV row is keyed by `(ticker, metric)`; a blank ticker denotes the selected market group.
All 19 columns are required:

| Fields | Meaning |
|---|---|
| `ticker`, `industry`, `metric`, `value`, `unit`, `num_firms` | Company/group, metric, unrounded value and group size; blank `value` means missing |
| `as_of`, `retrieved_at` | Source date and timezone-aware retrieval timestamp |
| `source_file`, `source_sheet`, `source_row`, `source_column`, `source_url`, `source_sha256` | Original workbook, sheet, one-based Excel row, exact column header, URL and checksum |
| `lookup_sheet`, `lookup_row`, `lookup_exchange_ticker`, `lookup_country`, `lookup_sha256` | Company-industry match provenance; blank for market rows |

The CSV holds all 36 cell references and original workbook checksums. `settings.yaml`
records the source choices and reasons; these describe the fixed extract, not user overrides.

## Selected columns and market groups

All metric cells come from the workbook's `Industry Averages` sheet.

| Metric | Original workbook | Selected column | Definition / consumer |
|---|---|---|---|
| `unlevered_beta` | [betas.xls](https://pages.stern.nyu.edu/~adamodar/pc/datasets/betas.xls) | Unlevered beta | Ordinary unlevered beta for cost of equity, not the cash-corrected column |
| `roe` | [roe.xls](https://pages.stern.nyu.edu/~adamodar/pc/datasets/roe.xls) | ROE (unadjusted) | P4; stated net income/book equity, without capitalising R&D |
| `operating_margin` | [margin.xls](https://pages.stern.nyu.edu/~adamodar/pc/datasets/margin.xls) | Pre-tax Unadjusted Operating Margin | P5; stated operating income/revenue before tax, including stock compensation |
| `pe` | [pedata.xls](https://pages.stern.nyu.edu/~adamodar/pc/datasets/pedata.xls) | Aggregate Mkt Cap/ Trailing Net Income (only money making firms) (H) | V3/V4; total market value ÷ total profit of the profitable firms, trailing twelve months, not forward earnings; since 29 November 2026 (#94), was Current PE (D) (see below) |
| `pb` | [pbvdata.xls](https://pages.stern.nyu.edu/~adamodar/pc/datasets/pbvdata.xls) | PBV | V5; market equity/stated book equity |
| `dividend_yield` | [divfund.xls](https://pages.stern.nyu.edu/~adamodar/pc/datasets/divfund.xls) | Dividend Yield | D2; dividends/market equity, not dividend payout/earnings |

**V4 uses `Total Market (without financials)`, `pedata.xls` column H, row 104:**
28.859634284925868, 4,822 firms (was D104, 60.258294591721196). **D2 uses `Total Market`, `divfund.xls!F103`:**
0.011040267773068387, 5,994 firms, including non-payers. The other market metrics
also use `Total Market`; market group selection is metric-specific. Only the market P/E (V4) and the
market dividend yield (D2) are used by a check (SPEC §9.1). The market beta, ROE, operating margin and P/B rows
are kept for reference only: **they are not a fallback** for a missing industry figure (SPEC §8.6).

Column D (Current PE) is an equal-weight average over profitable firms, so firms with tiny profits pull it up; column
H, now used, sums market value and profit over the profitable firms. Industry ROE and margins
are used as published by Damodaran. Company P4 uses average opening/closing equity, so its comparison
with the source's book-equity definition is approximate. Retain source definitions and
dates in the display. **ROE limitation:** Computers/Peripherals is about **−0.17%**
(`roe.xls`, row 29; decimal −0.0017413160406024974), and Restaurant/Dining is about
**0.10%** (row 77; decimal 0.0010275118300474612). These are weak industry hurdles:
beating them alone is not strong evidence of profitability. Preserve the source values;
do not floor negative ROE at zero or substitute an R&D-adjusted or forecast figure.

## Five company-industry mappings

Source: [indname.xls](https://pages.stern.nyu.edu/~adamodar/pc/datasets/indname.xls),
sheet `By company name`; match `Exchange:Ticker` exactly and require `Country = United States`.
Read the `Industry Group` column, not `Primary Sector` or a hand-written SIC fallback.

| Ticker | Source ticker | Industry Group | Excel row | Industry firms |
|---|---|---|---:|---:|
| KO | NYSE:KO | Beverage (Soft) | 42201 | 27 |
| AAPL | NasdaqGS:AAPL | Computers/Peripherals | 2722 | 36 |
| NVDA | NasdaqGS:NVDA | Semiconductor | 29696 | 66 |
| MCD | NYSE:MCD | Restaurant/Dining | 26031 | 64 |
| AMZN | NasdaqGS:AMZN | Retail (General) | 2034 | 23 |

The lookup header has no explicit edition date: its recorded retrieval time and checksum
identify the source; no update date is invented.

Flo's [23 November 2026 review](https://github.com/BossToGo/filing-scorecard/pull/27#pullrequestreview-6018965630)
records matching all five mappings and four benchmark cells: `betas.xls!F20`,
`margin.xls!F30`, `divfund.xls!F103` and `pedata.xls!D104`. The required second-member
source reread is complete. This records Flo's evidence, not Greg's own reading or formal merge approval.

## Loader API and missing data

```python
from src.benchmarks.loader import BenchmarkDataError, load_benchmarks
benchmarks = load_benchmarks("KO")
industry_roe = benchmarks.fact("roe")          # Fact; decimal ratio
market_pe = benchmarks.market_fact("pe")       # Fact; multiple
industry_inputs = {fact.metric: fact for fact in benchmarks.industry_facts}
# Display industry, route, num_firms and lookup_source; Fact.note holds source details.
```

Unknown tickers have `industry=None`, `route="missing"` and missing industry Facts;
market Facts remain available. An absent CSV makes both unavailable and adds a warning,
without fabricating provenance. A blank source cell returns `kind="missing"`, `value=None`
while retaining its source details. Reported zeros and negative ROE stay numeric.

Duplicate rows, invalid metadata, wrong units/edition/column, inconsistent mappings or
unreadable/corrupt files raise `BenchmarkDataError`. The interface should show its restore
instruction. An unknown metric raises `KeyError`. The loader has no network or `.env` access.

From `app/`, preview with `.venv/bin/python -c 'from src.benchmarks.loader import load_benchmarks; print(load_benchmarks("KO"))'`;
run `.venv/bin/python -m pytest -q tests/unit/test_benchmarks_b.py` for loader checks.

## P/E column: D kept, G checked (decided 24 November 2026)

Flo proposed column G (aggregate P/E: summed market equity ÷ summed net income, `Variables & FAQ!B9:C9`).
Greg checked G in the original `pedata.xls` on 23 November; the workbook does not state G's earnings period.
Column D ("Current PE") was kept for V3 and V4 because its period is documented (`Variables & FAQ!B6`: latest
fiscal-year EPS) and matches the company P/E, which uses the latest fiscal year's net income (SPEC §7 V4).
Decided by Igor (A) with Greg (B) on 24 November 2026, PR #27.

## P/E column: H since 29 November 2026 (issue #94)

Igor's look at v0.2: D gives 60.26 for the US market and 37.11 to 80.95 for the five industries, so V3 and V4 passed
for all five companies at almost any price, and no finance reader takes 60 as the market P/E. V3 and V4 now use column
H, "Aggregate Mkt Cap/ Trailing Net Income (only money making firms)": total market value ÷ total profit of the profitable firms, which is how Damodaran computes sector ratios
(his definitions page: the sector P/E "is not a simple average of the PE ratios of individual firms"). It counts only
profitable firms, as our checks give no P/E for a loss, and its period is in its name: the trailing twelve months.
Our company P/E uses the latest fiscal year's net income, which is close but not the same period. Column G (all firms,
38.63 for the market) was not chosen: losses shrink total profit and inflate the ratio. The values are the cells of
`pedata.xls`, column H, in the rows recorded in the file (read in Greg's review of #95 on 30 November, where Claude Code downloaded the workbook; the workbook's SHA-256 is the
`e9b839c0…e04f` recorded in the benchmark file, and column D of the same rows equals the earlier values), checked
against pedata.html to two decimals: market 28.86; Beverage (Soft) 26.25, Computers/Peripherals 34.33, Restaurant/Dining
32.79, Retail (General) 33.49, Semiconductor 48.81.
