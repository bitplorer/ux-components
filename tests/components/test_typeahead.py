from tests.component_inputs import check_inputs
from ux_components.typeahead import Typeahead
from ux_compose import App


def test_inputs():
    check_inputs(Typeahead, items=lambda x: {"items": (x,)})


def _app(**inputs):
    app = App.boot("one", strict_caps=False)
    app.add(Typeahead(**inputs))
    return app, app.behavior.get("typeahead")


def test_it_suggests_what_has_the_text_in_it():
    app, field = _app(items=("Oak board", "Oak stool", "Wool"))
    app.dispatch("typeahead.search", q=" OAK ")
    page = field.__render__()
    assert "Suggestions: 2" in page and "Oak stool" in page and "Wool" not in page
    assert 'data-channel-on="input delay:300"' in page
    app.dispatch("typeahead.search", q="")
    assert "Suggestions: 3" in field.__render__()


def test_the_function_of_the_app_searches_and_eight_are_shown():
    asked = []
    app, field = _app(items=lambda text: asked.append(text) or [f"{text}{n}" for n in range(20)])
    app.dispatch("typeahead.search", q="z" * 300)
    assert "Suggestions: 8" in field.__render__()
    assert max(map(len, asked)) == 200


def test_only_a_suggestion_can_be_chosen_and_it_goes_into_the_field():
    got = []
    app, field = _app(items=("Oak", "Wool"), on_change=lambda text: got.append(text) or "Good")
    app.dispatch("typeahead.search", q="o")
    app.dispatch("typeahead.choose", key="Clay")
    assert got == []
    assert "Good" in str(app.dispatch("typeahead.choose", key="Oak"))
    app.dispatch("typeahead.choose", key="Oak")
    page = field.__render__()
    assert got == ["Oak"] and 'value="Oak"' in page and "Suggestions: 0" in page


def test_enter_takes_the_first_suggestion_for_the_text_that_was_sent():
    got = []
    app, field = _app(items=("Oak board", "Oak", "Wool"), on_change=got.append)
    assert "ring-1" not in field.__render__()
    app.dispatch("typeahead.take", q=" ")
    app.dispatch("typeahead.take", q="zzz")
    assert got == []
    app.dispatch("typeahead.search", q="wo")
    assert field.__render__().count("ring-1") == 1
    app.dispatch("typeahead.take", q="oak")
    app.dispatch("typeahead.take", q="Oak")  # Enter again: it is chosen already
    assert got == ["Oak"] and 'value="Oak"' in field.__render__()


def test_one_enter_asks_the_app_once():
    asked = []
    app, _ = _app(items=lambda text: asked.append(text) or ["Oak"])
    app.dispatch("typeahead.take", q="oa")
    assert asked.count("oa") == 1
