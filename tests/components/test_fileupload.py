import re

from tests.component_inputs import check_inputs, page_of
from ux_components.fileupload import FileUpload
from ux_compose import App


def test_inputs():
    check_inputs(
        FileUpload,
        items=lambda x: {"items": lambda: [("one", x)]},
        max_items=lambda x: {"max_items": 1},
        full=lambda x: {"max_items": 1, "full": x},
        empty=lambda x: {"items": (), "empty": x},
        multiple=lambda x: {"multiple": False},
        on_remove_all=lambda keys: None,
    )


def test_the_files_go_to_the_route_of_the_app_and_not_to_channel():
    page = page_of(FileUpload, to="/files", hint="At most 5 MB")
    form = re.search(r"<form.*?</form>", page, re.S)[0]
    tag = re.search(r"<form[^>]*>", form)[0]
    assert all(part in tag for part in ('action="/files"', 'method="post"', 'enctype="multipart/form-data"'))
    assert "data-channel-action" not in form and " disabled=" not in form
    assert 'aria-describedby="fileupload-hint"' in form and 'id="fileupload-hint"' in form


def test_the_field_goes_when_there_are_as_many_files_as_may_be():
    files = [("a", "Linen.pdf"), ("b", "Oak.pdf")]
    page = page_of(FileUpload, to="/files", items=files, max_items=2)
    assert 'type="file"' not in page and "No more files" in page and "Linen.pdf" in page
    assert 'type="file"' in page_of(FileUpload, to="/files", items=files[:1], max_items=2)


def test_the_last_place_takes_one_file():
    files = [("a", "Linen.pdf"), ("b", "Oak.pdf")]
    assert " multiple=" in page_of(FileUpload, items=files, max_items=4)
    assert " multiple=" not in page_of(FileUpload, items=files, max_items=3)


def test_a_file_with_an_address_is_a_link():
    page = page_of(FileUpload, items=[("a", "Linen.pdf", "/files/a"), ("b", "Oak.pdf")])
    assert re.search(r'<a [^>]*href="/files/a"[^>]*>Linen.pdf</a>', page) and page.count("<a ") == 1


def test_without_a_route_nothing_can_be_sent():
    page = page_of(FileUpload)
    assert " disabled=" in re.search(r'<button[^>]*type="submit"[^>]*>', page)[0]


def test_on_remove_gets_only_a_key_that_is_there_now():
    files, got = {"a": "Linen.pdf"}, []

    def on_remove(key):
        got.append(files.pop(key))
        return "Removed"

    app = App.boot("files", strict_caps=False)
    app.add(FileUpload(items=lambda: tuple(files.items()), on_remove=on_remove))
    said = [str(app.dispatch("fileupload.remove", key=key)) for key in ("b", "a", "a")]
    assert ["Removed" in page for page in said] == [False, True, False]
    assert ["Linen.pdf" in page for page in said] == [True, False, False]
    assert got == ["Linen.pdf"]


def test_remove_all_takes_the_files_that_the_visitor_saw():
    files, got = {"a": "Linen.pdf", "b": "Oak.pdf"}, []

    def on_remove_all(keys):
        got.append(keys)
        files.clear()
        return "All removed"

    app = App.boot("files", strict_caps=False)
    upload = FileUpload(items=lambda: tuple(files.items()), on_remove_all=on_remove_all)
    app.add(upload)
    page = upload.__render__()
    assert "Files: 2" in page and "Remove all" in page
    old = upload._shown()
    files["c"] = "Ash.pdf"
    assert "look again" in str(app.dispatch("fileupload.remove_all", shown=old)) and got == []
    said = str(app.dispatch("fileupload.remove_all", shown=upload._shown()))
    assert got == [("a", "b", "c")] and "All removed" in said and "fileupload-file" in said.split("focus")[-1]
    assert "Remove all" not in said and "Nothing here yet" in said
    app.dispatch("fileupload.remove_all", shown=upload._shown())
    assert len(got) == 1
    assert "Remove all" not in page_of(FileUpload)


def test_without_on_remove_nothing_was_done():
    app = App.boot("files", strict_caps=False)
    app.add(FileUpload)
    assert "nothing was done" in str(app.dispatch("fileupload.remove", key="one"))
