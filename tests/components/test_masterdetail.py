from tests.component_inputs import check_inputs, page_of
from ux_components.masterdetail import MasterDetail
from ux_compose import App


def test_inputs():
    check_inputs(
        MasterDetail,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": "two"},
        empty=lambda x: {"items": [], "empty": x},
    )


def test_the_details_are_made_for_the_choice_and_only_for_one_that_is_in_the_list():
    asked = []
    rows = [("a", "Ada"), ("b", "Bo")]
    app = App.boot("masterdetail", strict_caps=False)
    mine = MasterDetail(items=lambda: rows, body=lambda key: asked.append(key) or f"About {key}")
    app.add(mine)
    app.dispatch("masterdetail.choose", key="b")
    assert "About b" in mine.__render__()
    rows.pop()  # gone in the meantime
    asked.clear()
    assert "About a" in mine.__render__() and set(asked) == {"a"}
    rows.clear()
    asked.clear()
    assert "Nothing here yet" in mine.__render__() and asked == []


def test_a_page_without_a_choice_shows_the_first():
    assert "About one" in page_of(MasterDetail, body=lambda key: f"About {key}")


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("masterdetail", strict_caps=False)
    mine = MasterDetail(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(mine)
    assert "Now two" in str(app.dispatch("masterdetail.choose", key="two"))
    for old_page in ("two", "unknown"):  # nothing to do: it paints, and the app hears nothing
        assert 'id="masterdetail"' in str(app.dispatch("masterdetail.choose", key=old_page))
    assert mine.value == "two" and got == ["two"]
    assert mine.__render__().count('aria-current="true"') == 1
