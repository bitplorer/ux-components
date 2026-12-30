import pytest

from tests.component_inputs import check_inputs, page_of
from ux_components.pagination import Pagination, page_slots
from ux_compose import App


def test_inputs():
    check_inputs(
        Pagination,
        pages=lambda x: {"pages": 7},
        page=lambda x: {"page": 2},
        window=lambda x: {"window": 2},
        class_gap=lambda x: {"pages": 9, "classes": {"gap": x}},
    )


def test_the_body_and_the_number_of_pages_come_from_the_app_at_each_paint():
    rows = list(range(25))
    app = App.boot("pagination", strict_caps=False)
    pager = Pagination(body=lambda page: f"from {rows[page * 10 - 10]}", pages=lambda: -(-len(rows) // 10))
    app.add(pager)
    app.dispatch("pagination.goto", page=3)
    assert "from 20" in pager.__render__()
    del rows[5:]
    assert "from 0" in pager.__render__()  # page 3 is gone


def test_the_pressed_button_keeps_the_focus():
    for page, name in ((1, "previous"), (5, "next")):
        shown = page_of(Pagination, page=page)
        [arrow] = [tag for tag in shown.split("<button") if 'aria-disabled="true"' in tag]
        assert f'id="pagination-{name}"' in arrow and "pagination.goto" not in arrow and " disabled" not in shown
        assert f'id="pagination-page-{page}"' in shown


@pytest.mark.parametrize("page", [0, 6, -1, 10**400])
def test_a_page_that_is_not_there_changes_nothing(page):
    app = App.boot("pagination", strict_caps=False)
    pager = Pagination(page=2)
    app.add(pager)
    app.dispatch("pagination.goto", page=page)
    assert pager.page == 2


@pytest.mark.parametrize(
    ("page", "pages", "window", "shown"),
    [
        (1, 1, 1, "1"),
        (1, 12, 1, "1 2 3 … 12"),
        (6, 12, 1, "1 … 5 6 7 … 12"),
        (4, 12, 1, "1 2 3 4 5 … 12"),
        (9, 12, 1, "1 … 8 9 10 11 12"),
        (12, 12, 1, "1 … 10 11 12"),
        (1, 4, 1, "1 2 3 4"),
        (6, 12, 0, "1 … 6 … 12"),
        (2, 3, 5, "1 2 3"),
    ],
)
def test_the_numbers_around_the_page(page, pages, window, shown):
    assert " ".join(str(at) if at else "…" for at, _ in page_slots(page, pages, window)) == shown
