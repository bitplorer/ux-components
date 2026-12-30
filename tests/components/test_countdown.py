from datetime import UTC, datetime, timedelta

from tests.component_inputs import check_inputs, page_of
from ux_components.countdown import Countdown


def _in(**time):
    return lambda: datetime.now(UTC) + timedelta(**time)


def _numbers(page):
    return [int(part.split("<")[0]) for part in page.split('tracking-tight text-stone-900">')[1:]]


def test_inputs():
    soon = {name: lambda x, name=name: {"until": _in(days=1), name: x} for name in (
        "days_label", "hours_label", "minutes_label", "refresh_label", "class_part", "class_number", "class_button")}
    check_inputs(Countdown, until=lambda x: {"until": _in(days=1)}, **soon)


def test_the_time_that_is_left():
    page = page_of(Countdown, until=_in(days=2, hours=3, minutes=4))
    assert _numbers(page) == [2, 3, 4] and 'role="timer"' in page and "countdown.refresh" in page
    assert _numbers(page_of(Countdown, until=_in(seconds=5))) == [0, 0, 1]
    assert _numbers(page_of(Countdown, until=datetime.now() + timedelta(hours=1))) == [0, 1, 0]


def test_after_the_time_there_is_no_button():
    page = page_of(Countdown, until=_in(seconds=-1))
    assert "No time left" in page and "<button" not in page
