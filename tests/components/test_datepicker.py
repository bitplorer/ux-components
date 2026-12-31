import re
from datetime import date

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.datepicker import DatePicker
from ux_compose import App, ValidationError

AUGUST = date(2026, 8, 26)


def _open(app, component):
    app.dispatch(f"{component.id}.show")


def test_inputs():
    check_inputs(
        DatePicker,
        _open,
        value=lambda x: {"value": AUGUST.isoformat()},
        months=lambda x: {"months": [x] * 12},
        weekdays=lambda x: {"weekdays": [x] * 7},
        available=lambda x: {"available": lambda day: False},
        shortcuts=lambda x: {"shortcuts": [(x, AUGUST)]},
        )


def test_the_button_is_named_by_the_label_and_the_day():
    page = page_of(DatePicker, value=AUGUST.isoformat())
    assert "26 August 2026</button>" in page and "<table" not in page
    assert 'for="datepicker-trigger"' in page and 'aria-labelledby="datepicker-label datepicker-trigger"' in page
    page = page_of(DatePicker, _open, value=AUGUST.isoformat())
    assert 'role="dialog"' in page and page.count('aria-pressed="') == 31


def test_a_choice_closes_the_calendar_and_is_told_once():
    got = []
    app = App.boot("datepicker", strict_caps=False)
    picker = DatePicker(value=AUGUST.isoformat(), on_change=lambda day: got.append(day) or "Kept")
    app.add(picker)
    _open(app, picker)
    app.dispatch("datepicker.show_month", month="2026-09")
    assert picker.open and "September 2026" in picker.__render__()
    assert "Kept" in str(app.dispatch("datepicker.choose", day="2026-09-03"))
    app.dispatch("datepicker.choose", day="2026-09-03")
    app.dispatch("datepicker.choose", day="2026-02-30")
    assert got == [date(2026, 9, 3)] and not picker.open
    assert "3 September 2026</button>" in picker.__render__()


def test_a_day_that_is_not_available_cannot_be_chosen_from_the_page_or_by_hand():
    got = []
    app = App.boot("datepicker", strict_caps=False)
    picker = DatePicker(
        value=AUGUST.isoformat(),
        available=lambda day: day.weekday() < 5,
        shortcuts=lambda: [("Saturday", date(2026, 8, 29)), ("Monday", date(2026, 8, 31))],
        on_change=got.append,
    )
    app.add(picker)
    _open(app, picker)
    page = picker.__render__()
    [saturday] = re.findall(r'<button[^>]*id="datepicker-2026-08-29"[^>]*>', page)
    [friday] = re.findall(r'<button[^>]*id="datepicker-2026-08-28"[^>]*>', page)
    assert " disabled=" in saturday and "datepicker.choose" not in saturday
    assert " disabled=" not in friday and "datepicker.choose" in friday
    [first, second] = [re.search(rf"<button[^>]*>{name}<", page)[0] for name in ("Saturday", "Monday")]
    assert " disabled=" in first and "datepicker.choose" not in first and "datepicker.choose" in second
    assert "cannot be chosen" in str(app.dispatch("datepicker.choose", day="2026-08-29"))
    assert got == [] and picker.open and picker.value == "2026-08-26"
    app.dispatch("datepicker.choose", day="2026-08-31")
    assert got == [date(2026, 8, 31)]


def test_a_day_that_the_app_refuses_is_not_kept():
    asked = []

    def full(day):
        asked.append(day)
        raise ValidationError("This day is full.")

    _app, asgi, _ = boot(DatePicker(value=AUGUST.isoformat(), on_change=full))
    ann, _html = visit(asgi)
    browser_post(asgi, ann, "datepicker.show")
    for _ in range(2):
        assert "This day is full." in browser_post(asgi, ann, "datepicker.choose", {"day": "2026-08-03"}).text
    assert len(asked) == 2
    [chosen] = [tag for tag in visit(asgi, ann)[1].split("<button") if 'aria-pressed="true"' in tag]
    assert ">26</button>" in chosen


def test_only_true_makes_a_day_available():
    """Any other answer, such as an error text of the app, counts as no."""
    app = App.boot("datepicker", strict_caps=False)
    picker = DatePicker(value=AUGUST.isoformat(), available=lambda day: "not on a Sunday")
    app.add(picker)
    _open(app, picker)
    [friday] = re.findall(r'<button[^>]*id="datepicker-2026-08-28"[^>]*>', picker.__render__())
    assert " disabled=" in friday and "datepicker.choose" not in friday
    assert "cannot be chosen" in str(app.dispatch("datepicker.choose", day="2026-08-28"))
