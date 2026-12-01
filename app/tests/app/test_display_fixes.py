"""Display fixes from Igor's review on #47 (slice S10d). Owner: D.

Coca-Cola in demo mode with a typed price of USD 65.40, through main.py. Expected texts written by hand by Simon
(26 November 2026) in the wording the checks use; the figures in them come from Coca-Cola's FY2025 10-K, read on
the filing and recorded in docs/acceptance.md ("Source readings for Coca-Cola's demo figures"): short-term assets
31,044 and liabilities 21,281 (balance sheet, page 63), 4,300,723,069 shares on the cover (18 February 2026) and
net income 13,107, so price to earnings 65.40 × 4,300,723,069 ÷ 13,107 m = 21.46. The names are the ones A's
overview already shows.
"""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parents[2] / "main.py")
_APP = {}


def ko() -> AppTest:
    if "KO" not in _APP:
        app = AppTest.from_file(MAIN).run(timeout=30)
        app.selectbox(key="company").set_value("KO")
        app.text_input(key="price").set_value("65.40")
        app.button(key="show").click()
        _APP["KO"] = app.run(timeout=60)
    return _APP["KO"]


def row(check_id: str) -> str:
    from ui.scorecard import _plain_name, load_texts

    name = _plain_name(check_id, load_texts())
    return next(e.label for e in ko().expander if f"**{name}.**" in e.label)


def open_table(check_id: str):
    from ui.scorecard import _plain_name, load_texts

    name = _plain_name(check_id, load_texts())
    return next(e for e in ko().expander if f"**{name}.**" in e.label).table[0].value


# --- 1. the check's own sentence in the closed row -----------------------------------------------------------------

def test_closed_rows_show_the_check_s_own_sentence_not_two_numbers():
    expected = {
        "P1": "Passed. Net income was positive in 5 of the last 5 fiscal years (2021 to 2025); at least 4 are required.",
        "H1": "Passed. On 31 December 2025, short-term assets were USD 31,044 million, above short-term liabilities of "
              "USD 21,281 million. Assets must be higher to pass.",
        "D1": "Passed. Dividends paid in the fiscal year ended 31 December 2025: USD 8,779 million.",
        "V3": "Passed. Price to earnings 21.46 (share price USD 65.40 × 4,300,723,069 shares = USD 281,267.3 million, "
              "÷ net income USD 13,107 million, fiscal year ended 31 December 2025) against 26.25 for the industry.",
        # 26.25: Damodaran's aggregate P/E for Beverage (Soft), column H of pedata.html (was 37.11, column D;
        # rule 14.6, issue #94, Igor's decision of 29 November 2026, pending Simon's agreement)
    }
    for check_id, sentence in expected.items():
        assert row(check_id).endswith(sentence), check_id
        assert " against USD " not in row("H1")


# --- 2. plain names in the open checks' tables ---------------------------------------------------------------------

def test_figures_have_the_overview_s_names():
    figures = set(open_table("P3")["Figure"]) | set(open_table("H1")["Figure"]) | set(open_table("D6")["Figure"])
    figures |= set(open_table("V3")["Figure"]) | set(open_table("H4")["Figure"]) | set(open_table("P5")["Figure"])
    for code in ("net_income", "revenue", "cash", "financial_debt", "total_assets"):
        assert code not in figures, code
    assert {"Net income", "Revenue"} <= figures


# --- 3. a share count is a date, not a fiscal year -------------------------------------------------------------------

def test_the_share_count_reads_as_of_its_date():
    table = open_table("V3")
    # Emma's name since S8b-screen (#80); only the lookup changed, the expected period did not (Simon, rule 14.6)
    shares = table[table["Figure"] == "Shares outstanding"]
    assert list(shares["Period"]) == ["as of 18 February 2026"]
    net_income = table[table["Figure"] == "Net income"]
    assert list(net_income["Period"]) == ["fiscal year ended 31 December 2025"]
