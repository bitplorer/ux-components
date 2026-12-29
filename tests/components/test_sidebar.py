from tests.component_inputs import check_inputs, page_of
from ux_components.sidebar import Sidebar
from ux_compose import App


def _fold(app, component):
    app.dispatch(f"{component.id}.fold")


def test_inputs():
    check_inputs(
        Sidebar,
        items=lambda x: {"items": [("/one", "1", x)]},
        value=lambda x: {"value": "#two"},
        unfold_label=None,
    )
    assert "Make it wide" in page_of(Sidebar, _fold, unfold_label="Make it wide")


def test_a_folded_link_keeps_its_name():
    page = page_of(Sidebar, _fold, items=[("/shop", "S", "Shop")], value="/shop")
    assert 'title="Shop"' in page and ">Shop<" in page and 'aria-current="page"' in page
    assert 'data-folded="1"' in page and "data-folded=" not in page_of(Sidebar)


def test_the_button_folds_and_unfolds_and_twice_is_the_same_as_once():
    app = App.boot("sidebar", strict_caps=False)
    mine = Sidebar()
    app.add(mine)
    for action, folded in (("fold", True), ("fold", True), ("unfold", False), ("unfold", False)):
        app.dispatch(f"sidebar.{action}")
        page = mine.__render__()
        assert mine.folded == folded
        assert ("sidebar.unfold" in page) == folded and ("sidebar.fold" in page) == (not folded)
