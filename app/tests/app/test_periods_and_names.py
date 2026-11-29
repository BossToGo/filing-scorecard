"""Periods, latest figures and plain names on the screen (slice S8b-screen, Flo's finding in docs/plan.md). Owner: D.

Flo's finding: the check tables called twelve-month and quarter-end figures "fiscal year ended ...". The period is now
read from the Fact and the company's fiscal-year ends, never from the figure's name. The company and its figures are
built here by hand with round dates (Simon, 29 November 2026), so every expected text can be checked by eye:
fiscal years ended 31 December 2024 and 2025, a 10-K cover date of 18 February 2026, a latest 10-Q to 30 September
2026. The plain names are copied from Emma's `figures:` in `app/ui/texts.yaml` (#80).
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.contracts import CompanyData, Fact


def fact(metric, end, start=None, kind="reported", form="10-K", accession="0000000000-26-000001", filed=None,
         value=100.0, unit="USD", note=""):
    return Fact(metric, value, unit, start, end, kind, None if kind == "derived" else "Tag", form, accession, filed,
                None, note)


FY2024 = fact("revenue", date(2024, 12, 31), start=date(2024, 1, 1))
FY2025 = fact("revenue", date(2025, 12, 31), start=date(2025, 1, 1))
EQUITY_FY2025 = fact("equity", date(2025, 12, 31))
SHARES_COVER = fact("shares", date(2026, 2, 18), unit="shares")
TWELVE_MONTHS = fact("revenue", date(2026, 9, 30), start=date(2025, 10, 1), kind="derived", form=None, accession=None,
                     filed=date(2026, 10, 25), note="last twelve months = fiscal year + year to date - prior year to date")
DEBT_10Q = fact("financial_debt", date(2026, 9, 30), form="10-Q", accession="0000000000-26-000009",
                filed=date(2026, 10, 25))
RISK_FREE = fact("risk_free_rate", date(2026, 11, 20), start=date(2021, 11, 24), kind="assumption", form=None,
                 accession=None, value=0.0393, unit="pure",
                 note="average of the daily 10-year yields, 24 November 2021 to 20 November 2026")
BENCHMARK = fact("roe", date(2026, 1, 5), form="Damodaran", accession="Damodaran:roe", value=0.3, unit="pure")


def company() -> CompanyData:
    return CompanyData(
        ticker="HAND", cik="0000000001", name="Hand-built Co.", sic=None, sic_description=None, fiscal_year_end="1231",
        latest_10k_filed=None, retrieved=None,
        items={"revenue": {FY2024.period_end: FY2024, FY2025.period_end: FY2025},
               "equity": {EQUITY_FY2025.period_end: EQUITY_FY2025},
               "shares": {SHARES_COVER.period_end: SHARES_COVER}},
        recent={"revenue": TWELVE_MONTHS, "financial_debt": DEBT_10Q},
    )


# --- 1. periods in the check tables ---------------------------------------------------------------------------------

@pytest.mark.parametrize("figure, expected", [
    (FY2025, "fiscal year ended 31 December 2025"),           # an annual flow
    (EQUITY_FY2025, "fiscal year ended 31 December 2025"),    # a balance at a fiscal-year end
    (SHARES_COVER, "as of 18 February 2026"),                 # the 10-K cover date, not a fiscal-year end
    (TWELVE_MONTHS, "twelve months to 30 September 2026"),    # a flow to the latest 10-Q
    (DEBT_10Q, "as of 30 September 2026"),                    # a balance at the latest 10-Q
    (RISK_FREE, "as of 20 November 2026"),                    # an average with a start, still a dated figure
    (BENCHMARK, "as of 5 January 2026"),
])
def test_the_period_comes_from_the_fact_and_the_fiscal_year_ends(figure, expected):
    from ui.scorecard import _period

    assert _period(figure, company()) == expected


def test_a_figure_named_shares_at_a_fiscal_year_end_reads_fiscal_year_ended():
    """The name no longer decides: a share count at 31 December 2025 is at a fiscal-year end."""
    from ui.scorecard import _period

    assert _period(fact("shares", date(2025, 12, 31), unit="shares"), company()) == "fiscal year ended 31 December 2025"


def check_page():
    from src.contracts import CheckResult
    from tests.app.test_periods_and_names import DEBT_10Q, TWELVE_MONTHS, company
    from ui.scorecard import load_texts, render_check

    result = CheckResult("P5", "pass", 0.1, 0.0, (TWELVE_MONTHS, DEBT_10Q), "A hand-built check.")
    render_check(company(), result, load_texts())


def test_a_check_table_shows_twelve_months_and_as_of():
    table = AppTest.from_function(check_page).run(timeout=30).expander[0].table[0].value
    assert list(table["Period"]) == ["twelve months to 30 September 2026", "as of 30 September 2026"]


# --- 2. the ten-year table says which date it discounts to ---------------------------------------------------------

def test_the_ten_year_table_names_the_date_it_discounts_to():
    from tests.app.test_valuation_screen import run, valuation_tab

    forecast = next(t.value for t in valuation_tab(run()).table if "Year" in t.value.columns)
    # the synthetic company's valuation date: the end of its fiscal year 2025
    assert "Discounted to 31 December 2025" in forecast.columns
    assert not any("latest year" in c for c in forecast.columns)


# --- 3. the sources page lists the latest figures in their own group -----------------------------------------------

def sources_page():
    from tests.app.test_periods_and_names import company
    from ui.sources import render_sources

    render_sources(company(), {})


def test_the_sources_page_has_a_group_for_the_latest_figures():
    app = AppTest.from_function(sources_page).run(timeout=30)
    assert "**Latest figures (from the 10-Qs)**" in [str(m.value) for m in app.markdown]
    assert "**Fiscal years**" in [str(m.value) for m in app.markdown]
    latest, annual = (d.value for d in app.dataframe)  # the fiscal years stay the page's last table
    assert "2025-10-01 to 2026-09-30" not in list(annual["Period"])  # the latest figures are not mixed in
    rows = latest.set_index("Metric")
    assert rows.loc["revenue", ["Period", "Kind", "Form", "Accession", "Filed"]].tolist() == [
        "2025-10-01 to 2026-09-30", "derived", "", "", "2026-10-25"]
    assert rows.loc["revenue", "Note"] == "last twelve months = fiscal year + year to date - prior year to date"
    assert rows.loc["financial_debt", ["Period", "Kind", "Form", "Accession", "Filed"]].tolist() == [
        "at 2026-09-30", "reported", "10-Q", "0000000000-26-000009", "2026-10-25"]


def no_latest_page():
    import dataclasses

    from tests.app.test_periods_and_names import company
    from ui.sources import render_sources

    render_sources(dataclasses.replace(company(), recent={}), {})


def test_without_latest_figures_there_is_no_such_group():
    app = AppTest.from_function(no_latest_page).run(timeout=30)
    assert not any("Latest figures" in str(m.value) for m in app.markdown)
    assert len(app.dataframe) == 1


# --- 4. Emma's plain names in the check tables ------------------------------------------------------------------------

@pytest.mark.parametrize("metric, name", [
    ("shares", "Shares outstanding"),
    ("dividends_paid", "Total dividends paid"),
    ("equity", "Equity (shareholders' part)"),
    ("capital_expenditure", "Capital expenditure (spending on buildings and equipment)"),
    ("revenue", "Revenue"),                 # A's overview name stays first
    ("not_a_known_figure", "not_a_known_figure"),  # an unknown figure keeps its code name
])
def test_figure_names(metric, name):
    from ui.scorecard import figure_name

    assert figure_name(metric) == name


MAIN = str(Path(__file__).resolve().parents[2] / "main.py")


def shown(ticker: str) -> AppTest:
    app = AppTest.from_file(MAIN).run(timeout=30)
    app.selectbox(key="company").set_value(ticker)
    app.button(key="show").click()
    return app.run(timeout=60)


def test_amazons_d1_table_names_total_dividends_paid():
    from ui.scorecard import _plain_name, load_texts

    name = _plain_name("D1", load_texts())
    d1 = next(e for e in shown("AMZN").expander if f"**{name}.**" in e.label)
    figures = list(d1.table[0].value["Figure"])
    assert figures == ["Total dividends paid"]


def test_no_check_table_shows_emmas_ten_code_names():
    from ui.scorecard import load_texts

    codes = set(load_texts()["figures"])
    figures = {f for e in shown("KO").expander for t in e.table for f in t.value.get("Figure", [])}
    assert {"Shares outstanding", "Equity (shareholders' part)"} <= figures
    assert not codes & figures
