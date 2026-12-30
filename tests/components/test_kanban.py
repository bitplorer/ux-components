from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_intent, browser_post, page_controls, post, visit
from ux_components.kanban import Kanban
from ux_compose import App


def test_inputs():
    check_inputs(
        Kanban,
        items=lambda x: {"items": [("a", "one", x)]},
        columns=lambda x: {"columns": [("one", x)]},
    )


def _board():
    """An app that keeps the board, for everybody."""
    cards, got = {"a": "one", "b": "two"}, []

    def on_move(key, to):
        got.append((key, to))
        cards[key] = to
        return f"{key} is in {to}"

    return Kanban(items=lambda: [(key, column, f"Card {key}") for key, column in cards.items()], on_move=on_move), got


def test_a_move_is_on_the_page_of_every_visitor():
    board, got = _board()
    _app, asgi, _ = boot(board)
    ada, _ = visit(asgi)
    assert "a is in three" in browser_post(asgi, ada, "kanban.move", {"key": "a", "to": "three"}).text
    page = visit(asgi)[1]
    assert got == [("a", "three")]
    assert page.index('id="kanban-title-three"') < page.index("Card a")


def test_the_second_press_calls_nothing():
    board, got = _board()
    _app, asgi, _ = boot(board)
    ada, page = visit(asgi)
    intent = browser_intent(page, "kanban.move", {"key": "a", "to": "two"})
    first, second = post(asgi, ada, intent), post(asgi, ada, intent)
    assert first.json()["ok"] and second.json()["ok"] and "Card a" in second.text  # painted again
    assert got == [("a", "two")]


def test_an_unknown_card_or_column_does_nothing():
    board, got = _board()
    app = App.boot("kanban", strict_caps=False)
    app.add(board)
    for given in ({"key": "zz", "to": "one"}, {"key": "a", "to": "zz"}, {"key": "a", "to": "one"}):
        assert "#kanban" in str(app.dispatch("kanban.move", **given))
    assert got == []


def test_without_on_move_it_says_that_nothing_was_done():
    app = App.boot("kanban", strict_caps=False)
    app.add(Kanban)
    assert "nothing was done" in str(app.dispatch("kanban.move", key="a", to="two"))


def test_a_button_is_named_by_its_card_and_a_column_by_its_heading():
    page = page_of(Kanban)
    assert 'aria-labelledby="kanban-move-a-two kanban-item-a"' in page
    assert 'aria-labelledby="kanban-title-one"' in page
    assert "Empty" in page
    assert page.count("aria-disabled=") == 3 and len(page_controls(page)) == 6  # each card is in one of three
