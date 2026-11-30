"""S6 rule/edge/property tests, SPEC §7. Appendix A known answers: test_b_appendix_a.py.

The constructed threshold examples come from the published rules (40%, 20%, 5x),
not the app's output. No locked Appendix A expected values are used.
"""
import re
from dataclasses import replace
from datetime import date, timedelta

import pytest
from hypothesis import given, strategies as st

from src.contracts import CompanyData, Fact
from src.checks.health import health_checks


SETTINGS = {"max_net_debt_to_equity": 0.40, "min_operating_cash_flow_to_debt": 0.20,
            "min_interest_cover": 5.0}


def company():
    items = {}
    for metric, value in {"revenue": 100, "current_assets": 100, "current_liabilities": 100,
                          "total_liabilities": 200, "equity": 100, "cash": 0, "financial_debt": 40,
                          "operating_cash_flow": 20, "operating_income": 5, "interest_expense": 1}.items():
        flow = metric in {"revenue", "operating_cash_flow", "operating_income", "interest_expense"}
        items[metric] = {date(y, 12, 31): Fact(metric, value, "USD", date(y, 1, 1) if flow else None,
                                             date(y, 12, 31), "assumption", None, None, None, None, None,
                                             "SYNTHETIC DATA: SPEC §7 threshold example, not Appendix A.")
                         for y in range(2021, 2026)}
    return CompanyData("TEST", "0000000000", "SYNTHETIC DATA", None, None, "1231", None, None, items)


def change(data, metric, value, year=2025):
    fact = data.fact(metric, date(year, 12, 31))
    return data.with_fact(replace(fact, value=value, kind="missing" if value is None else "assumption",
                                  note="SYNTHETIC DATA: missing" if value is None else "SYNTHETIC DATA: boundary change"))


def run(data, settings=SETTINGS):
    return {r.check_id: r for r in health_checks(data, settings=settings)}


def test_six_checks_and_strict_cover_and_debt_boundaries():
    checks = run(company())
    assert tuple(checks) == ("H1", "H2", "H3", "H4", "H5", "H6")
    assert checks["H1"].status == "fail"   # current assets equal current liabilities
    assert checks["H2"].status == "fail"   # current assets equal long-term liabilities
    assert checks["H3"].status == "fail"   # net debt is exactly 40% of equity
    assert checks["H4"].status == "fail"   # unchanged debt/equity is not falling
    assert checks["H6"].status == "pass"   # exactly 5x passes


def test_h5_includes_exactly_twenty_percent():
    data = change(company(), "financial_debt", 100)
    assert run(data)["H5"].status == "pass"
    assert run(change(data, "operating_cash_flow", 19))["H5"].status == "fail"


def test_h2_subtracts_the_current_portion_from_total_liabilities():
    # Holding total liabilities fixed, more current liabilities means less long-term cover needed.
    assert run(change(company(), "current_liabilities", 101))["H2"].status == "pass"


@given(st.integers(min_value=2, max_value=100))
def test_h4_scales_each_year_with_its_own_equity(factor):
    data = company()
    scaled_old = change(change(data, "financial_debt", 40 * factor, 2021), "equity", 100 * factor, 2021)
    first, second = run(data)["H4"], run(scaled_old)["H4"]
    assert first.threshold == pytest.approx(second.threshold)
    assert first.status == second.status


def test_h3_uses_cash_and_is_not_gross_debt_to_equity():
    assert run(company())["H3"].status == "fail"
    assert run(change(company(), "cash", 1))["H3"].status == "pass"
    assert run(change(company(), "cash", 100))["H3"].status == "pass"


@pytest.mark.parametrize("equity", [0, -1])
def test_h3_nonpositive_equity_fails_without_dividing(equity):
    data = change(change(company(), "equity", equity), "cash", None)
    check = run(data)["H3"]
    assert check.status == "fail" and check.value is None
    assert "negative equity" in check.explanation.lower()
    assert all(f.kind != "missing" for f in check.inputs)


def test_h4_no_debt_in_both_years_passes_even_without_equity():
    data = change(change(company(), "financial_debt", 0), "financial_debt", 0, 2021)
    data = change(change(data, "equity", None), "equity", None, 2021)
    assert run(data)["H4"].status == "pass"


@pytest.mark.parametrize("year", [2021, 2025])
@pytest.mark.parametrize("equity", [0, -1])
def test_h4_nonpositive_equity_fails_under_gregs_approved_q3_rule(year, equity):
    # Greg approved Flo's Q3 proposal on 23 November: replaces insufficient_data.
    check = run(change(company(), "equity", equity, year))["H4"]
    assert check.status == "fail" and check.value is None
    assert "negative equity" in check.explanation.lower()
    assert all(f.kind != "missing" for f in check.inputs)


@pytest.mark.parametrize("year", [2021, 2025])
@pytest.mark.parametrize("equity", [0, -1])
def test_h4_known_nonpositive_equity_fails_before_missing_debt(year, equity):
    data = change(change(company(), "equity", equity, year), "financial_debt", None)
    check = run(data)["H4"]
    assert check.status == "fail" and check.value is None
    assert "negative equity" in check.explanation.lower()
    assert all(f.kind != "missing" for f in check.inputs)


@pytest.mark.parametrize("year", [2021, 2025])
@pytest.mark.parametrize("equity", [0, -1])
def test_h4_known_nonpositive_equity_fails_even_with_zero_debt_in_both_years(year, equity):
    data = change(change(company(), "financial_debt", 0), "financial_debt", 0, 2021)
    assert run(change(data, "equity", equity, year))["H4"].status == "fail"


@pytest.mark.parametrize("year", [2021, 2025])
def test_h4_missing_equity_is_not_classified_as_negative_equity(year):
    assert run(change(company(), "equity", None, year))["H4"].status == "insufficient_data"


def test_h4_compares_four_years_earlier_and_uses_gross_debt():
    data = change(company(), "financial_debt", 100, 2021)
    before = run(data)["H4"]
    assert before.status == "pass"
    assert run(change(data, "cash", 100000))["H4"] == before
    assert {f.period_end.year for f in before.inputs} == {2021, 2025}


def test_h5_zero_debt_passes_without_cash_flow():
    data = change(change(company(), "financial_debt", 0), "operating_cash_flow", None)
    check = run(data)["H5"]
    assert check.status == "pass" and check.value is None
    assert "no debt" in check.explanation.lower()


def test_h6_reported_zero_interest_passes_without_division_or_operating_income():
    data = change(change(company(), "interest_expense", 0), "operating_income", None)
    check = run(data)["H6"]
    assert check.status == "pass" and check.value is None
    assert all(f.kind != "missing" for f in check.inputs)


def test_h6_assumed_zero_debt_does_not_turn_missing_interest_into_zero():
    data = change(change(company(), "interest_expense", None), "financial_debt", 0)
    assert run(data)["H6"].status == "insufficient_data"


def reported_debt(data, value):
    original = data.fact("financial_debt", date(2025, 12, 31))
    return data.with_fact(replace(original, value=value, kind="reported",
                                  tag="SYNTHETIC:FinancialDebt", form="SYNTHETIC",
                                  accession="SYNTHETIC-H6-DEBT",
                                  note="SYNTHETIC DATA: reported debt for Greg's approved H6 rule."))


@pytest.mark.parametrize("operating_income", [None, 5])
def test_h6_reported_zero_debt_passes_with_missing_interest_without_filling_it(operating_income):
    data = reported_debt(change(change(company(), "interest_expense", None),
                                "operating_income", operating_income), 0)
    interest = data.fact("interest_expense", date(2025, 12, 31))
    check = run(data)["H6"]
    assert check.status == "pass" and check.value is None
    assert check.inputs == (data.fact("financial_debt", date(2025, 12, 31)),)
    assert "zero" in check.explanation.lower() and "missing" in check.explanation.lower()
    assert data.fact("interest_expense", date(2025, 12, 31)) is interest
    assert interest.kind == "missing" and interest.value is None


def test_h6_derived_zero_debt_does_not_invoke_the_reported_zero_exception():
    data = change(company(), "interest_expense", None)
    debt = data.fact("financial_debt", date(2025, 12, 31))
    data = data.with_fact(replace(debt, value=0, kind="derived",
                                  note="SYNTHETIC DATA: two components sum to zero, not a reported zero."))
    assert run(data)["H6"].status == "insufficient_data"


@pytest.mark.parametrize("absent_tag", [False, True])
def test_h6_missing_debt_and_interest_never_trigger_the_zero_debt_pass(absent_tag):
    data = change(change(company(), "interest_expense", None), "financial_debt", None)
    if absent_tag:
        items = dict(data.items)
        items["financial_debt"] = {d: f for d, f in items["financial_debt"].items() if d.year != 2025}
        data = replace(data, items=items)
    assert run(data)["H6"].status == "insufficient_data"


def test_h6_reported_nonzero_debt_with_missing_interest_remains_unassessed():
    assert run(reported_debt(change(company(), "interest_expense", None), 1))["H6"].status == "insufficient_data"


def test_h6_wrong_unit_zero_debt_cannot_trigger_a_pass_with_missing_interest():
    data = reported_debt(change(company(), "interest_expense", None), 0)
    debt = data.fact("financial_debt", date(2025, 12, 31))
    assert run(data.with_fact(replace(debt, unit="pure")))["H6"].status == "insufficient_data"


def test_h6_positive_interest_still_uses_coverage_even_when_reported_debt_is_zero():
    data = reported_debt(change(company(), "operating_income", 4), 0)
    assert run(data)["H6"].status == "fail"  # 4 / 1 < 5; zero debt does not erase known expense.
    assert run(change(data, "interest_expense", -1))["H6"].status == "insufficient_data"


def test_h6_does_not_require_debt_when_operating_profit_and_interest_are_known():
    assert run(change(company(), "financial_debt", None))["H6"].status == "pass"


def test_h6_operating_loss_fails_and_negative_interest_is_unassessed():
    assert run(change(company(), "operating_income", -1))["H6"].status == "fail"
    assert run(change(company(), "interest_expense", -1))["H6"].status == "insufficient_data"


@pytest.mark.parametrize("metric,check", [
    ("current_assets", "H1"), ("total_liabilities", "H2"), ("cash", "H3"),
    ("financial_debt", "H4"), ("operating_cash_flow", "H5"), ("interest_expense", "H6"),
])
def test_required_missing_inputs_remain_unassessed(metric, check):
    result = run(change(company(), metric, None))[check]
    assert result.status == "insufficient_data" and result.value is None
    assert any(f.kind == "missing" for f in result.inputs)
    assert result.explanation


def test_h4_does_not_compress_a_missing_oldest_year():
    data = company()
    items = {m: {d: f for d, f in values.items() if d.year != 2021} for m, values in data.items.items()}
    assert run(replace(data, items=items))["H4"].status == "insufficient_data"


def test_wrong_money_units_and_partial_cash_flow_are_unassessed():
    data = company()
    cash = data.fact("cash", date(2025, 12, 31))
    flow = data.fact("operating_cash_flow", date(2025, 12, 31))
    assert run(data.with_fact(replace(cash, unit="pure")))["H3"].status == "insufficient_data"
    assert run(data.with_fact(replace(flow, period_start=date(2025, 4, 1))))["H5"].status == "insufficient_data"


@given(st.integers(min_value=1, max_value=10**8))
def test_common_currency_scaling_keeps_health_results(scale):
    data = company()
    scaled = replace(data, items={m: {d: replace(f, value=f.value * scale) for d, f in values.items()}
                                 for m, values in data.items.items()})
    original, changed = run(data), run(scaled)
    assert [r.status for r in changed.values()] == [r.status for r in original.values()]
    for check in ("H3", "H4", "H5", "H6"):
        assert changed[check].value == pytest.approx(original[check].value)


def test_empty_company_has_no_assessed_health_checks():
    assert all(r.status == "insufficient_data" for r in run(replace(company(), items={})).values())


@pytest.mark.parametrize("latest,old,expected", [
    ((99_999_998, 99_999_999), (99_999_999, 100_000_000), "pass"),
    ((99_999_999, 100_000_000), (99_999_998, 99_999_999), "fail"),
])
def test_h4_preserves_exact_order_when_displayed_ratios_tie(latest, old, expected):
    # The cross-products differ by 1; a displayed float tie must not hide falling debt.
    data = company()
    for year, (debt, equity) in ((2025, latest), (2021, old)):
        data = change(change(data, "financial_debt", debt, year), "equity", equity, year)
    assert run(data)["H4"].status == expected


def test_h2_does_not_round_away_the_current_liability_before_comparing_cover():
    # 10^16 > 10^16 - 1 exactly. The difference rounds back to 10^16 as a float.
    data = change(change(change(company(), "current_assets", 10**16),
                         "total_liabilities", 10**16), "current_liabilities", 1)
    assert run(data)["H2"].status == "pass"


def test_h3_does_not_round_away_cash_before_comparing_with_forty_percent():
    # (10^16 - 1)/(25*10^15) < 2/5: multiply by 5 to get 5*10^16 - 5 < 5*10^16.
    data = change(change(change(company(), "financial_debt", 10**16),
                         "cash", 1), "equity", 25 * 10**15)
    assert run(data)["H3"].status == "pass"


def test_h6_below_five_times_does_not_pass_when_the_displayed_ratio_rounds_up():
    # 15,000,000,000,000,004 < 5 * 3,000,000,000,000,001 by 1; both inputs are exact floats.
    data = change(change(company(), "operating_income", 15_000_000_000_000_004),
                  "interest_expense", 3_000_000_000_000_001)
    assert run(data)["H6"].status == "fail"


def test_h5_preserves_a_configured_minimum_when_the_ratio_rounds_up():
    # At a configurable 75% minimum: 4*9,007,199,254,740,994 is 2 below
    # 3*12,009,599,006,321,326. The exact ratio is below 3/4, despite displaying 0.75.
    data = change(change(company(), "operating_cash_flow", 9_007_199_254_740_994),
                  "financial_debt", 12_009_599_006_321_326)
    settings = dict(SETTINGS, min_operating_cash_flow_to_debt=.75)
    assert run(data, settings)["H5"].status == "fail"


@pytest.mark.parametrize("check, setting, limit, before, after", [
    # The constructed company has net debt at exactly 40% of equity and interest covered exactly 5 times (SPEC §7).
    ("H3", "max_net_debt_to_equity", 0.50, "fail", "pass"),
    ("H6", "min_interest_cover", 6.0, "pass", "fail"),
])
def test_the_debt_limit_and_the_interest_minimum_come_from_the_settings(check, setting, limit, before, after):
    assert run(company())[check].status == before
    changed = run(company(), dict(SETTINGS, **{setting: limit}))[check]
    assert changed.status == after
    assert changed.threshold == pytest.approx(limit)


@pytest.mark.parametrize("days,expected", [
    (349, "insufficient_data"), (350, "pass"), (379, "pass"),
    (380, "pass"), (381, "insufficient_data"),
])
def test_cash_flow_boundaries_use_the_resolvers_elapsed_days(days, expected):
    data = company()
    original = data.fact("operating_cash_flow", date(2025, 12, 31))
    data = data.with_fact(replace(original, period_start=original.period_end - timedelta(days=days)))
    assert run(data)["H5"].status == expected


def test_decimal_long_term_cover_equality_fails_the_strict_rule():
    data = change(change(change(company(), "current_assets", .1),
                         "total_liabilities", .3), "current_liabilities", .2)
    assert run(data)["H2"].status == "fail"  # 0.1 == 0.3 - 0.2


def test_decimal_net_debt_equal_to_forty_percent_fails_the_strict_rule():
    data = change(change(change(company(), "financial_debt", .3), "cash", .2), "equity", .25)
    assert run(data)["H3"].status == "fail"  # (0.3 - 0.2) / 0.25 == 0.4


def test_equal_decimal_debt_ratios_are_not_falling():
    data = change(change(company(), "financial_debt", .3), "equity", .1)
    data = change(change(data, "financial_debt", .9, 2021), "equity", .3, 2021)
    assert run(data)["H4"].status == "fail"  # 0.3/0.1 == 0.9/0.3 == 3


def test_decimal_cash_flow_equal_to_twenty_percent_passes_the_inclusive_rule():
    data = change(change(company(), "operating_cash_flow", .3), "financial_debt", 1.5)
    assert run(data)["H5"].status == "pass"  # 0.3/1.5 == 0.2


def test_decimal_interest_cover_equal_to_five_passes_the_inclusive_rule():
    data = change(change(company(), "operating_income", .25), "interest_expense", .05)
    assert run(data)["H6"].status == "pass"  # 0.25/0.05 == 5


# --- Igor's review of #28/#29 (24 November 2026): figures shown; hand working next to each test ------------------

def test_h2_threshold_is_long_term_liabilities_not_total_liabilities():
    # Total liabilities 200 - current liabilities 100 = 100 long-term; current assets 100 -> 100 > 100 is false.
    result = run(company())["H2"]
    assert result.status == "fail" and result.value == 100 and result.threshold == 100


def test_h3_value_is_net_debt_over_equity():
    # (debt 40 - cash 10) / equity 100 = 0.30 < 0.40 -> pass. Gross debt would give 0.40.
    result = run(change(company(), "cash", 10))["H3"]
    assert result.status == "pass" and result.value == pytest.approx(0.30) and result.threshold == 0.40


def test_h4_values_are_debt_over_equity_now_and_four_years_earlier():
    # 2025: 30 / 100 = 0.30; 2021: 40 / 100 = 0.40 -> falling, pass.
    result = run(change(company(), "financial_debt", 30))["H4"]
    assert result.status == "pass" and result.value == pytest.approx(0.30) and result.threshold == pytest.approx(0.40)


def test_h5_value_is_cash_flow_over_debt_not_inverted():
    # Operating cash flow 20 / debt 40 = 0.50 >= 0.20 -> pass. Inverted would give 2.0.
    result = run(company())["H5"]
    assert result.status == "pass" and result.value == pytest.approx(0.50) and result.threshold == 0.20


def test_h6_value_is_operating_income_over_interest_not_inverted():
    # Operating income 5 / interest 1 = 5.0 >= 5 -> pass. Inverted would give 0.2.
    result = run(company())["H6"]
    assert result.status == "pass" and result.value == 5.0 and result.threshold == 5.0


def test_h6_just_below_five_times_does_not_read_like_a_pass():
    # 4.9999 / 1 = 4.9999 < 5 -> fail; shown as "about 5.00 times", so the sentence must say "below".
    result = run(change(company(), "operating_income", 4.9999))["H6"]
    assert result.status == "fail"
    assert "below the required 5 times" in result.explanation


# --- Flo's S18 read-only review of B's checks (#64, 26 November): cases no test covered -------------------------

def test_h5_negative_operating_cash_flow_fails():
    # Operating cash flow -50 against debt 100: -50% is below the required 20% -> fail
    # (taking the size of the ratio, 50%, would wrongly pass it).
    data = change(change(company(), "financial_debt", 100), "operating_cash_flow", -50)
    assert run(data)["H5"].status == "fail"


@pytest.mark.parametrize("check", ["H3", "H4", "H5"])
def test_negative_financial_debt_is_not_assessed(check):
    # Debt -10 is a figure to check, not "less than no debt": H3, H4 and H5 are not assessed.
    result = run(change(company(), "financial_debt", -10))[check]
    assert result.status == "insufficient_data" and result.value is None


@pytest.mark.parametrize("metric", ["interest_expense", "operating_income"])
def test_h6_a_half_year_figure_is_not_used_as_a_full_year(metric):
    latest = company().fact(metric, date(2025, 12, 31))
    data = company().with_fact(replace(latest, period_start=date(2025, 7, 1)))
    assert run(data)["H6"].status == "insufficient_data"


def test_h3_net_cash_is_described_as_net_cash_with_a_minus_sign():
    # Debt 40 less cash 60 = -20, which is -20% of equity 100: below 40% -> pass, described as net cash.
    result = run(change(company(), "cash", 60))["H3"]
    assert result.status == "pass"
    assert "net cash" in result.explanation and "−20.00%" in result.explanation
    assert not re.search(r"(?<![\w])-\d", result.explanation)


def test_h6_an_operating_loss_does_not_cover_interest():
    # Operating income -5 against interest 1: a loss covers no interest -> fail, and the sentence does not say
    # it "covered" interest "-5.00 times".
    result = run(change(company(), "operating_income", -5))["H6"]
    assert result.status == "fail"
    assert "loss" in result.explanation and "covered" not in result.explanation
    assert not re.search(r"(?<![\w])-\d", result.explanation)


def test_h_sentences_write_negative_amounts_with_a_minus_sign():
    data = change(company(), "equity", -50)
    for result in run(data).values():
        assert not re.search(r"(?<![\w])-\d", result.explanation), result.explanation
    assert "USD −" in run(data)["H3"].explanation
