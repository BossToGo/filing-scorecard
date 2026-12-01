"""AC6: the only inputs are the company (ticker), the share price and the demo switch. Owner: D (added by A).

Runs the real `main.py` through Streamlit's AppTest with demo mode on and the network blocked, opens Coca-Cola at a
typed price of USD 97.59 and lists every input widget on the page. The expected set comes from AC6 in
`docs/acceptance.md` (SPEC §1, §3, §8.7), not from the app: the company, the price, the demo switch and the button
that shows the scorecard, plus the Ticker field when "Other ticker" is chosen. The Sources tab's "Kind of figure"
filter and the overview's Chart or Table switch only choose how the same figures are shown; they change no figure,
assumption or check result, so they are allowed too. Anything else (a number field, a slider, a checkbox, a
text area, an editable table) would let a user change a figure or an assumption, which AC6 forbids.
"""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parents[2] / "main.py")

ALLOWED = {
    ("selectbox", "company"),  # the company: one of the demo companies, or "Other ticker"
    ("text_input", "ticker"),  # the ticker, shown only when "Other ticker" is chosen
    ("text_input", "price"),  # the share price
    ("toggle", "demo"),  # the demo switch
    ("button", "show"),  # Show scorecard
    ("multiselect", "sources_kinds"),  # a display filter on the Sources tab
    ("segmented_control", "overview_view"),  # the overview's Chart or Table view of the same figures
}
INPUT_KINDS = ("text_input", "number_input", "text_area", "selectbox", "multiselect", "radio", "slider",
               "select_slider", "checkbox", "toggle", "date_input", "time_input", "color_picker", "button",
               "segmented_control", "pills", "data_editor", "chat_input", "file_uploader", "feedback")


def open_coca_cola() -> AppTest:
    app = AppTest.from_file(MAIN).run(timeout=30)
    app.toggle(key="demo").set_value(True)
    app.selectbox(key="company").set_value("KO")
    app.text_input(key="price").set_value("97.59")
    app.button(key="show").click()
    return app.run(timeout=60)


def inputs_on(app: AppTest) -> set[tuple[str, str]]:
    return {(kind, widget.key) for kind in INPUT_KINDS for widget in getattr(app, kind)}


def test_ac6_the_only_inputs_are_company_price_and_demo_switch():
    app = open_coca_cola()
    assert not app.exception
    assert inputs_on(app) <= ALLOWED, f"inputs AC6 does not allow: {sorted(inputs_on(app) - ALLOWED)}"
    assert {("selectbox", "company"), ("text_input", "price"), ("toggle", "demo")} <= inputs_on(app)


def test_ac6_typing_another_ticker_adds_only_the_ticker_field():
    app = AppTest.from_file(MAIN).run(timeout=30)
    app.toggle(key="demo").set_value(True)
    app.selectbox(key="company").set_value(app.selectbox(key="company").options[-1])  # "Other ticker", the last option
    app.run(timeout=30)
    assert not app.exception
    assert ("text_input", "ticker") in inputs_on(app)
    assert inputs_on(app) <= ALLOWED, f"inputs AC6 does not allow: {sorted(inputs_on(app) - ALLOWED)}"

