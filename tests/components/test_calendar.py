from datetime import date

import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.calendar import Calendar
from ux_components.months import day_of
from ux_compose import App, ValidationError

AUGUST = date(2026, 8, 26)


def _calendar(**inputs):
    app = App.boot("calendar", strict_caps=False)
    calendar = Calendar(**inputs)
    app.add(calendar)
    return app, calendar


def test_inputs():
    check_inputs(
        Calendar,
        value=lambda x: {"value": date(2020, 1, 1)},
        months=lambda x: {"months": [x] * 12},
        weekdays=lambda x: {"weekdays": [x] * 7},
    )


def test_a_month_is_a_table_and_the_chosen_day_is_pressed():
    page = page_of(Calendar, value=AUGUST)
    assert "August 2026" in page and 'aria-labelledby="calendar-month"' in page
    assert page.count('scope="col"') == 7 and page.count('aria-pressed="') == 31
    [chosen] = [tag for tag in page.split("<button") if 'aria-pressed="true"' in tag]
    assert 'aria-label="26 August 2026"' in chosen
    first_week = page.split("<tbody")[1].split("</tr>")[0]
    assert first_week.count("<button") == 2  # the first of August 2026 is a Saturday


def test_without_a_day_it_shows_this_month():
    today = date.today()
    assert f"-{today.isoformat()[:7]}-01" in page_of(Calendar)


def test_a_choice_in_another_month():
    got = []
    app, calendar = _calendar(value=AUGUST, on_change=lambda day: got.append(day) or "Kept")
    app.dispatch("calendar.show_month", month="2026-09")
    assert "September 2026" in calendar.__render__() and calendar.value == "2026-08-26"
    assert "Kept" in str(app.dispatch("calendar.choose", day="2026-09-03"))
    assert got == [date(2026, 9, 3)] and calendar.value == "2026-09-03"


@pytest.mark.parametrize("sent", ["", "zz", "2026-02-30", "2026-08-26T00:00", "0000-01-01", "10000-01-01", "2" * 5000])
def test_what_is_no_day_changes_nothing(sent):
    got = []
    app, calendar = _calendar(value=AUGUST, on_change=got.append)
    before = calendar.__render__()
    app.dispatch("calendar.choose", day=sent)
    app.dispatch("calendar.show_month", month=sent)
    assert calendar.__render__() == before and got == []


@pytest.mark.parametrize(("month", "arrow"), [("0001-01", "previous"), ("9999-12", "next")])
def test_the_first_and_the_last_month_have_an_end(month, arrow):
    app, calendar = _calendar()
    app.dispatch("calendar.show_month", month=month)
    [button] = [tag for tag in calendar.__render__().split("<button") if f'id="calendar-{arrow}"' in tag]
    assert "disabled" in button.split(">")[0]


def test_another_way_to_write_a_day_is_kept_as_one():
    app, calendar = _calendar()
    app.dispatch("calendar.choose", day="20260826")
    assert calendar.value == "2026-08-26"
    assert day_of("2026-W35-3") == AUGUST


def test_each_visitor_has_a_day_of_their_own():
    _app, asgi, _ = boot(Calendar(value=AUGUST))
    ann, _html = visit(asgi)
    assert browser_post(asgi, ann, "calendar.choose", {"day": "2026-08-03"}).status_code == 200
    pressed = 'aria-pressed="true"'
    assert ">3</button>" in visit(asgi, ann)[1].split(pressed)[1].split("<button")[0]
    assert ">26</button>" in visit(asgi)[1].split(pressed)[1].split("<button")[0]


def test_a_day_that_the_app_refuses_is_not_kept():
    asked = []

    def full(day):
        asked.append(day)
        raise ValidationError("This day is full.")

    _app, asgi, _ = boot(Calendar(value=AUGUST, on_change=full))
    ann, _html = visit(asgi)
    for _ in range(2):
        assert "This day is full." in browser_post(asgi, ann, "calendar.choose", {"day": "2026-08-03"}).text
    assert len(asked) == 2
    [chosen] = [tag for tag in visit(asgi, ann)[1].split("<button") if 'aria-pressed="true"' in tag]
    assert ">26</button>" in chosen
