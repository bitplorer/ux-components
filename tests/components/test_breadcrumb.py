from tests.component_inputs import check_inputs, page_of
from ux_components.breadcrumb import Breadcrumb
from ux_compose import App


def test_inputs():
    check_inputs(Breadcrumb, items=lambda x: {"items": [("/", x), ("/b", "B")]})
    check_inputs(Breadcrumb, items=lambda x: {"items": lambda: [("/", x), ("/b", "B")]})
    page = page_of(Breadcrumb, items=[("/a", "A"), ("/b", "B")])
    assert "<ol" in page
    assert 'href="/a"' in page and "/b" not in page and page.count('aria-current="page"') == 1


def test_a_step_inside_the_page_goes_back_to_it():
    trail, got = [("all", "All files"), ("2027", "2027"), ("may", "May")], []

    def on_open(key):
        got.append(key)
        del trail[[step for step, _ in trail].index(key) + 1 :]
        return "Back in 2027"

    app = App.boot("files", strict_caps=False)
    app.add(Breadcrumb(items=lambda: trail, on_open=on_open))
    page = app.behavior.get("breadcrumb").__render__()
    assert page.count("<button") == 2 and "href" not in page
    for key in ("may", "june", "2027", "2027"):  # this step, none, one above, and that one again
        said = str(app.dispatch("breadcrumb.go", key=key))
    assert got == ["2027"] and "May" not in said and said.count("<button") == 1
    trail.append(("june", "June"))
    said = str(app.dispatch("breadcrumb.go", key="2027"))
    assert "Back in 2027" in said and "breadcrumb-here" in said.split("focus")[-1]


def test_a_link_goes_nowhere_without_on_open():
    app = App.boot("files", strict_caps=False)
    app.add(Breadcrumb)
    assert "focus" not in str(app.dispatch("breadcrumb.go", key="/")[1:])
