from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import browser_post, boot, send_form, visit, without_script
from ux_components.searchbar import SearchBar


def test_inputs():
    check_inputs(
        SearchBar, items=lambda x: {"items": lambda text: [x]}, empty=lambda x: {"items": (), "empty": x}
    )
    assert "searchbar.clear" not in page_of(SearchBar, clear_label="", items=lambda text: ["One"])


def test_a_search_shows_what_it_finds_to_this_visitor_only():
    _app, asgi, _ = boot(SearchBar(items=("Linen shirt", "Oak board")))
    ada, _ = visit(asgi)
    assert browser_post(asgi, ada, "searchbar.search", typed={"q": " LINEN "}).status_code == 200
    page = visit(asgi, ada)[1]
    assert "Linen shirt" in page and "Oak board" not in page and "Results: 1" in page
    assert "Oak board" in visit(asgi)[1]


def test_clear_shows_everything_again_and_stays_for_the_focus():
    _app, asgi, _ = boot(SearchBar(items=("Linen shirt", "Oak board")))
    ada, page = visit(asgi)
    assert 'aria-disabled="true"' in page and "searchbar.clear" not in page
    browser_post(asgi, ada, "searchbar.search", typed={"q": "linen"})
    assert 'aria-disabled="true"' not in visit(asgi, ada)[1]
    browser_post(asgi, ada, "searchbar.clear")
    page = visit(asgi, ada)[1]
    assert "Oak board" in page and "linen" not in page and 'aria-disabled="true"' in page


def test_a_function_gets_the_text_cut_and_runs_without_the_script():
    asked = []
    client = without_script(SearchBar(items=lambda text: asked.append(text) or ["<b>Hit</b>"]))
    send_form(client, client.get("/").text, "searchbar.search", q="z" * 5000)
    page = client.get("/").text
    assert asked[0] == "" and asked[-1] == "z" * 200
    assert "&lt;b&gt;Hit" in page and "<b>Hit" not in page


def test_nothing_found_says_so():
    assert "Nothing found" in page_of(SearchBar, items=())
