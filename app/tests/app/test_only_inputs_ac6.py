"""AC6: the only inputs are the company (ticker), the share price and the demo switch. Owner: D (added by A).

Runs the real `main.py` through Streamlit's AppTest with demo mode on and the network blocked, opens Coca-Cola at a
typed price of USD 97.59 and lists every input widget on the page. The expected set comes from AC6 in
`docs/acceptance.md` (SPEC §1, §3, §8.7), not from the app: the company, the price, the demo switch and the button
that shows the scorecard. The Sources tab's "Kind of figure" filter only chooses which rows are listed; it changes no
figure, assumption or check result, so it is allowed too. Anything else (a number field, a slider, a checkbox, a
text area) would let a user change a figure or an assumption, which AC6 forbids.
"""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parents[2] / "main.py")

ALLOWED = {
    ("selectbox", "company"),  # the company or ticker
    ("text_input", "price"),  # the share price
    ("toggle", "demo"),  # the demo switch
    ("button", "show"),  # Show scorecard
    ("multiselect", "sources_kinds"),  # a display filter on the Sources tab
}
INPUT_KINDS = ("text_input", "number_input", "text_area", "selectbox", "multiselect", "radio", "slider",
               "select_slider", "checkbox", "toggle", "date_input", "time_input", "color_picker", "button")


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
