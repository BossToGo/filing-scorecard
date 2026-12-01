# Filing Scorecard

[![tests](https://github.com/BossToGo/filing-scorecard/actions/workflows/tests.yml/badge.svg)](https://github.com/BossToGo/filing-scorecard/actions/workflows/tests.yml)

A one-page first look at a US company, built only from the reports it files with the SEC: its annual reports
(Form 10-K), and its latest quarterly report (Form 10-Q) for the last twelve months and the latest balance sheet. It
is made for a retail bank to show its customers next to the order screen, when they are about to buy a US stock. You
pick a company and type the share price, and you get 24 pass/fail checks in four areas (past performance,
financial health, dividend, valuation). Every figure can be traced to its source.

**Information, not advice.** The app gives no recommendation. It uses no analyst forecasts, no live prices and no AI:
every number comes from tested Python code. The scores are not a rating of the share. When a figure cannot be read,
or fails the data-quality rules, the checks that need it say "not assessed" with the reason: a figure is never set to
zero and never guessed.

**Hand-in documents:** the [business plan (PDF)](docs/business-plan/business-plan.pdf) and the
[slides (PDF)](docs/slides/filing-scorecard.pdf).

![Filing Scorecard: Coca-Cola in demo mode at a typed share price of USD 97.59](docs/images/scorecard-coca-cola.png)

*Coca-Cola in demo mode, share price USD 97.59 typed in (release v0.2.1).*

## Quick start (demo mode, no keys needed)

With Git and Python 3.11 to 3.14 installed (Mac shown; the Windows commands are under Install below):

```bash
git clone https://github.com/BossToGo/filing-scorecard.git
cd filing-scorecard/app
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run main.py
```

Open http://localhost:8501, pick **KO** (Coca-Cola), type **97.59** and press **Show scorecard**.

The version presented on 2 December 2026 is the tag **v0.2.1**: run `git checkout v0.2.1` after cloning to get exactly
that version (`main` may have later documentation and test changes).

## Install (once)

**You need:**

- **Python 3.11 to 3.14** (3.14 or 3.11 recommended: the tests run on those two; newer versions are not tested). If
  you don't have it, install it from https://www.python.org/downloads/ and open a new terminal afterwards. On a
  Mac, the `python3` that comes with macOS is too old (3.9); if you installed Python or Anaconda, `python3` may
  already be a newer one. Check the version it prints.
- **Git:** on Windows, from https://git-scm.com/downloads. On a Mac, the first `git` command offers to install
  Apple's command-line developer tools: accept, wait for the installation, and run the command again.

The app uses its own environment in `app/.venv` and never changes your Anaconda or system Python.

On Windows, clone into a short folder, e.g. `C:\Users\<you>\filing-scorecard`, to avoid the 260-character path
limit.

**Windows (PowerShell):**

```powershell
git clone https://github.com/BossToGo/filing-scorecard.git
cd filing-scorecard\app
py -0p                     # lists your Pythons; pick one from 3.11 to 3.14
py -3.14 -m venv .venv     # replace 3.14 with the version you picked
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env     # optional: only needed for live SEC data
```

If PowerShell says `py` (or `python`) is not recognised, your Python probably comes from Anaconda: use its full path
in the `venv` line, as shown under "Python too old, but you have Anaconda?" below.

**Mac (Terminal):**

```bash
git clone https://github.com/BossToGo/filing-scorecard.git
cd filing-scorecard/app
python3 --version          # must be 3.11 to 3.14; if it is older, use python3.14 (or your version) below
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env       # optional: only needed for live SEC data
```

If pip ends with "A new release of pip is available", you can ignore it: the install worked.

**Python too old, but you have Anaconda?** Use Anaconda's Python by its full path in the `venv` line, for example
`/opt/anaconda3/bin/python -m venv .venv` (Mac) or `& "$env:USERPROFILE\anaconda3\python.exe" -m venv .venv`
(Windows), then continue with the next line. It must also be 3.11 to 3.14.

For live SEC data, open `app/.env` in an editor and put **your own** name and e-mail in `SEC_USER_AGENT` (the SEC
requires it). Never commit `.env` and never paste it into a chat. Demo mode and the tests need nothing in it.
Optional: a free FRED key (https://fredaccount.stlouisfed.org, "API Keys") in `FRED_API_KEY`, in the same file,
gives today's five-year average of the 10-year Treasury yield; without it, the app uses the saved, dated rate.

## Run

From the `app` folder:

**Windows (PowerShell):**

```powershell
.venv\Scripts\python -m streamlit run main.py
```

**Mac (Terminal):**

```bash
.venv/bin/python -m streamlit run main.py
```

The app opens in your browser at http://localhost:8501 (open that address yourself if it doesn't). Pick a company,
type the current share price in USD, and press **Show scorecard**.

- The first time, Streamlit may ask for an e-mail address in the terminal: leave it empty and press Enter.
- If the port is busy, add `--server.port 8502` to the command and open http://localhost:8502.
- To stop the app, press Ctrl+C in the terminal. To start it again later, open a terminal in `filing-scorecard/app`
  and run the same command; there is no need to install again.

## What you see

1. **Input bar:** one of the five demo companies (Coca-Cola KO, Apple AAPL, Nvidia NVDA, McDonald's MCD, Amazon
   AMZN) or another ticker; the share price in USD, the only figure you type; the demo-mode switch.
2. **Header:** company, industry, fiscal year end, date of the latest 10-K, retrieval date, and the warnings "not
   fully checked" or "Latest annual report is old" when they apply.
3. **Overview:** key figures for the latest fiscal year with the change on the year before, a radar of the four
   areas, and charts over five years with a table view.
4. **Score chart:** six marks per area ("4 passed of 5 assessed, 1 not assessed"), with the failed checks listed
   next to it.
5. **One tab per area:** each check opens to its rule in plain words, the formula, the input figures with their
   fiscal years, and a link to the filing. The Valuation tab shows the estimate per share against the typed
   price, and how the estimate was built from the free cash flow of the last twelve months; one sentence says
   when that differs by more than 25% from the average of the last three fiscal years.
6. **Sources tab:** every figure with its SEC tag, form, accession number, filing date, retrieval time and kind
   (reported, derived, assumption, missing).

Without a share price, the valuation area and the dividend-yield check show "not assessed". Strengths and
points to watch, and an Excel export, were planned but not built in this version (`docs/plan.md`, S12 and S13).
They are in the business plan's next steps (`docs/business-plan/sections/E-next-steps.md`).

## Demo mode

Demo mode is on by default. It reads saved SEC data for the five demo companies (`app/evidence/demo/`, downloaded
on 2026-11-18), so it needs no network and no `.env`. It uses the saved risk-free rate, labelled as an assumption.
Switch it off to fetch a company's filings live from the SEC, or to look up another ticker (this needs
`SEC_USER_AGENT`). Each download is saved in `app/.cache/sec/` (not in Git) and reused afterwards; delete a company's
files there to download its latest filings again.

## Data used and their terms

- **SEC EDGAR** (`company_tickers.json`, `submissions`, `companyfacts`; 10-K and 10-K/A for the fiscal years, 10-Q
  and 10-Q/A only for the last twelve months and the latest balance sheet): public data under the SEC's
  fair-access rules. The app declares a User-Agent and stays at 5 requests per second (the limit is 10).
- **FRED**, series DGS10 (10-year Treasury yield): the risk-free rate is the average of the last five years. The
  key is optional and personal, and use is personal and non-commercial only: a bank would need FRED's written
  consent. *This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St.
  Louis.*
- **US Treasury**, Daily Treasury Par Yield Curve Rates (public domain): the saved fallback rate, because FRED's
  terms forbid storing FRED data.
- **Aswath Damodaran**, NYU Stern, US industry datasets, January 2026 edition: industry benchmarks and unlevered
  beta. Their use was allowed by the instructor. Each value in `app/data/benchmarks_us_2026.csv` names its source
  file, sheet, row and column. His implied equity risk premium, 4.41% on 1 November 2026, published on his
  website, is recorded with its date and links in `app/settings.yaml`.

Full citations and links: `app/README.md`, "Data sources".

**Saved or synthetic data:** the demo snapshot of the five companies; the benchmark table; the dated fallback rate
(`app/settings.yaml`). The tests also use **Synthetic Co.**, an invented company (SPEC Appendix A), marked
"SYNTHETIC DATA" wherever it appears.

## Assumptions

All values are in `app/settings.yaml`, each with its reason. The method is in `SPEC.md` §5 to §8.

| Assumption | Value |
|---|---|
| Currency | USD only; companies reporting in another currency are not supported |
| Units | Amounts stored in USD and shown in USD m (or bn); ratios stored as decimals and shown as % |
| Fiscal year | FY0 is the latest fiscal year in the latest 10-K; checks use FY-4 to FY0; a year lasts 350 to 380 days, so 53-week years count |
| Risk-free rate | Five-year average of daily DGS10 values; without FRED, 3.93% (Treasury, 2021-11-24 to 2026-11-20) |
| Equity risk premium | 4.41%, Damodaran's implied premium of 1 November 2026 (`equity_risk_premium`, with its date and links), refreshed before each release |
| Beta | Industry unlevered beta, re-levered with the company's latest debt and market value, limited to 0.8 to 2.0 |
| Tax rate | 21% US federal rate, used only to re-lever the beta |
| Industry and market benchmarks | Damodaran's US industry datasets, January 2026 edition. For price to earnings (V3, V4): his aggregate P/E of the profitable firms, total market value ÷ total profit over the trailing twelve months (US market without financials 28.86, Beverage (Soft) 26.25), not the plain average of the firms' own P/Es; our company P/E uses the latest fiscal year's net income |
| Starting free cash flow | Operating cash flow − capital expenditure over the last twelve months (to the latest 10-Q; the latest fiscal year when the 10-K is the latest report). A missing figure gives "insufficient data", never the annual figure. One sentence on screen when it is more than 25% above or below the average free cash flow of the last three fiscal years (`fcf_difference_warning`, `fcf_base_years`) |
| Growth | Starts at the revenue growth FY-4 to FY0, limited to −10% to +30%; its gap to long-run growth halves every 2 years over 10 years |
| Long-run growth | Equal to the risk-free rate (`SPEC.md` §8.3; no separate setting) |
| Equity value | Discounted cash flows and terminal value, minus minority interests, ÷ shares, both from the latest balance sheet (the year-end figure if the latest 10-Q has none); valuation date the end of the twelve months |

## Limitations

- **Not supported:** banks, insurers and real estate investment trusts (SEC industry codes 6000 to 6799), and
  companies that do not file 10-K reports in USD under US accounting rules. The app says "not supported" and why.
- **Other tickers are outside the MVP.** They can be looked up and are marked "not fully checked". The industry
  averages cover only the five demo companies, so for any other company seven checks are "not assessed": P4, P5,
  V3 and V5 (no industry average), and V1, V2 and V6 (no estimate, because there is no industry beta). Other known
  problems: debt filed under unusual tags, and years restated after a spin-off.
- **Changed fiscal year end:** a company that changed its fiscal year end keeps its older years (flagged
  `FY_CHANGE` on the sources page), so one year-on-year step can be longer than twelve months. The four-year
  revenue growth can then be slightly overstated. None of the five demo companies is affected.
- **Gaps in the filings:** Apple's SEC data has no interest expense after fiscal 2023, and Amazon pays no
  dividend, so the checks that need these figures say why they are not assessed.
- **Benchmarks:** fixed at Damodaran's January 2026 edition. His industry return on equity is close to zero for
  Computers/Peripherals (−0.17%) and Restaurant/Dining (0.10%), so the return-on-equity check sets almost no bar
  there.
- **The typed price moves the estimate:** it sets the market value of equity used to re-lever the beta.
- **Not modelled:** net borrowing, cash beyond the interest it earns, stock-based pay, preferred dividends, minority
  interests that are not tagged as such, and state taxes.
- **Dated data:** the demo snapshot, the benchmarks and the fallback rate are not refreshed automatically.
- **Amazon gets no estimate:** its free cash flow over the last twelve months is negative.
- **Quarterly reports are not audited:** the last twelve months and the latest balance sheet come from them.
- **Two share counts:** the price-ratio checks (V3 to V5) and the dividend yield (D2) use the share count on the
  cover of the last annual report; the estimate uses the latest one, from the last quarterly report. For Coca-Cola
  they barely differ (4,300.7 million against 4,301.9 million), but after a share split these checks would be off
  until the next annual report.
- **Break-it on the new valuation formulas:** only the earlier review's findings were planted again, each with a new
  test; the full round was not repeated.

## How it was checked

- **Automated tests** (pytest and Hypothesis): more than 1,600 pass on `main`. They run on every pull request on
  Linux and Windows with Python 3.11 and 3.14, with the network blocked. Run them with
  `.venv\Scripts\python -m pytest` (Windows) or `.venv/bin/python -m pytest` (Mac) from `app`.
- **Expected values worked out by hand**, never taken from the app: the owners signed off their rows of the
  synthetic company of SPEC Appendix A, each resting on a member's own hand working (for B's twelve rows, Greg's
  own working for P4 and P5 and Simon's for the other ten, compared by Greg; `docs/acceptance.md`).
- **Hand reconciliation:** each member confirmed six figures of one demo company on the printed 10-K (for
  Coca-Cola and Apple the figures were first extracted with an AI assistant, then confirmed on the page). All 30
  match the app, from the same filing (`app/tests/reconciliation/`).
- **Break-it rounds and reviews:** deliberate errors planted in the formulas; for each one that no test caught, a
  test was added or the reason written down (`docs/testing.md`). A teammate approves every pull request, and
  read-only reviewer agents reviewed the larger slices.

## AI use

The team built the app with AI coding assistants: Claude Code, used by all five members, and OpenAI Codex, also used
by Greg (B) and Igor (A). For the texts, Emma (E) used Claude in the chat app to correct, translate and propose
wording; Flo (C) used ChatGPT to find sources, re-check the benchmark workbooks and word review comments, Simon
(D) used it for his business-plan section, and Igor (A) drafted the commercial's creative brief with it. We wrote the specification first, planned each slice, wrote the tests first and had reviewer agents check the work. The app itself contains no
AI. One mistake that was caught: the assistant's first debt rule counted a missing current portion of debt as zero
(McDonald's FY2023: USD 37,501 m instead of 39,345 m). A reviewer agent found it, and the rule was rewritten and
tested against McDonald's balance sheets. All entries are in [`AI-USAGE.md`](AI-USAGE.md).

## Credits

**Team** (`docs/team.md`):

- A, Igor Willms: repository and CI, SEC data layer and demo snapshot, FRED risk-free rate, last-twelve-months
  figures from the 10-Qs, overview and its charts, release checks.
- B, Gregorio Bini: industry benchmarks from Damodaran's January 2026 datasets (each value traced to its cell and the
  file's checksum), past-performance (P1–P6) and financial-health (H1–H6) checks with exact comparisons at the
  thresholds, Apple's hand reconciliation, B's break-it round, the read-only review of C's code, the P/E benchmark
  check against the source workbook, the business plan section "Users, market and alternatives" and section B of the
  question bank.
- C, Florian Spitzer: dividend and valuation checks, valuation engine.
- D, Simon Armengaud: Streamlit user interface, visual theme, interactive scorecard, area scoring logic, data-quality
  gates and error handling, valuation interface, source traceability, demo-mode integration, interface and
  end-to-end testing, McDonald's financial reconciliation and Windows fresh-clone validation.
- E, Emma Riggi: plain-language texts, README, business plan, slides, `AI-USAGE.md`.

**Method:** the pass/fail checks per area and parts of the valuation (ten years of growth slowing towards the
long-run rate, the beta limits, no estimate without positive free cash flow) are adapted from the publicly documented
Simply Wall St Company Analysis Model, https://github.com/SimplyWallSt/Company-Analysis-Model (its model document is
licensed CC BY-NC-SA 4.0). The cost of equity follows the build-up of the course's session 5 (risk-free rate + beta ×
equity risk premium), with Damodaran's implied premium in place of the course's 5%. The thresholds, the texts, the
screen and the code are the team's own.

**Data:** SEC EDGAR; FRED, Federal Reserve Bank of St. Louis; US Department of the Treasury; Aswath Damodaran, NYU
Stern.

## Repository

`app/` is the application (developer notes in `app/README.md`). `SPEC.md` is the specification. `docs/` holds the
product, architecture, plan, acceptance and testing documents, the business plan (`docs/business-plan/`) and the
question bank (`docs/qa-bank.md`). `AI-USAGE.md` is the AI disclosure.
