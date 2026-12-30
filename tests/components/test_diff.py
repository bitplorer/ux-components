from tests.component_inputs import check_inputs, page_of
from ux_components.diff import Diff
from ux_compose import App


def test_inputs():
    check_inputs(Diff, value=lambda x: {"value": "after"})
    page = page_of(Diff)
    assert page.count('type="radio"') == 3 and 'role="radiogroup"' in page and page.count('role="group"') == 2


def test_one_version_or_both():
    app = App.boot("diff", strict_caps=False)
    diff = Diff()
    app.add(diff)
    for key, old, new in (("before", True, False), ("after", False, True), ("both", True, True)):
        app.dispatch("diff.choose", key=key)
        page = diff.__render__()
        assert ("The old text" in page, "The new text" in page) == (old, new)
