from tests.component_inputs import check_inputs, page_of
from ux_components.multiselect import MultiSelect
from tests.visitor_flow import boot, browser_intent, browser_post, post, visit
from ux_compose import App


def _open(app, component):
    app.dispatch(f"{component.id}.show")


def test_inputs():
    check_inputs(
        MultiSelect,
        _open,
        items=lambda x: {"items": [("one", x)]},
        value=lambda x: {"value": ["two"]},
        disabled=lambda x: {"disabled": ["two"]},
        inline=lambda x: {"inline": True},
        none_label=lambda x: {"value": ["one", "two", "three"], "none_label": x},
    )
    page = page_of(MultiSelect, _open)
    assert 'for="multiselect-trigger"' in page and 'id="multiselect-trigger"' in page
    assert 'role="listbox"' in page and page.count('role="option"') == 3


def test_on_change_gets_all_chosen_keys_in_the_order_of_the_items():
    got = []
    app = App.boot("multiselect", strict_caps=False)
    app.add(MultiSelect(value=["three"], on_change=lambda keys: got.append(keys) or "Kept"))
    assert "Kept" in str(app.dispatch("multiselect.choose", key="one"))
    app.dispatch("multiselect.choose", key="three", on=False)
    app.dispatch("multiselect.choose_all")
    app.dispatch("multiselect.choose_all", on=False)
    assert got == [("one", "three"), ("one",), ("one", "two", "three"), ()]


def test_the_same_button_in_two_requests_counts_once():
    got = []
    _app, asgi, _ = boot(MultiSelect(on_change=got.append))
    ann, _html = visit(asgi)
    browser_post(asgi, ann, "multiselect.show")
    press = browser_intent(visit(asgi, ann)[1], "multiselect.choose_all")
    post(asgi, ann, press)
    assert "#multiselect" in post(asgi, ann, press).text  # the old page is painted again
    assert got == [("one", "two", "three")]


def test_all_choices_inline_need_no_button():
    page = page_of(MultiSelect, inline=True, label="Extras")
    assert "multiselect-trigger" not in page and "data-channel-popover" not in page
    assert page.count('role="option"') == 3 and 'aria-labelledby="multiselect-label"' in page


def test_all_and_none_leave_a_disabled_choice_as_it_is():
    app = App.boot("multiselect", strict_caps=False)
    box = MultiSelect(value=["one"], disabled=["one", "two"], inline=True)
    app.add(box)
    assert "Select all" in box.__render__()
    app.dispatch("multiselect.choose_all")
    assert box.value == ("one", "three") and "Clear all" in box.__render__()
    app.dispatch("multiselect.choose_all", on=False)
    app.dispatch("multiselect.choose", key="one", on=False)
    assert box.value == ("one",)


def test_a_refused_press_does_not_reach_the_app():
    got = []
    app = App.boot("multiselect", strict_caps=False)
    app.add(MultiSelect(value=["three", "gone", "one"], disabled=["two"], on_change=got.append))
    app.dispatch("multiselect.choose", key="two")
    app.dispatch("multiselect.choose", key="unknown")
    assert got == []


def test_without_a_choice_that_can_change_there_is_no_button_for_all():
    assert "choose_all" not in page_of(MultiSelect, inline=True, disabled=["one", "two", "three"])
