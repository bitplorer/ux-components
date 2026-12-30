import re

from tests.component_inputs import check_inputs, page_of
from ux_components.fileupload import FileUpload
from ux_compose import App


def test_inputs():
    check_inputs(
        FileUpload,
        items=lambda x: {"items": lambda: [("one", x)]},
        class_hint=lambda x: {"hint": "At most 5 MB", "class_hint": x},
        empty=lambda x: {"items": (), "empty": x},
        multiple=lambda x: {"multiple": False},
    )


def test_the_files_go_to_the_route_of_the_app_and_not_to_channel():
    page = page_of(FileUpload, to="/files", hint="At most 5 MB")
    form = re.search(r"<form.*?</form>", page, re.S)[0]
    tag = re.search(r"<form[^>]*>", form)[0]
    assert all(part in tag for part in ('action="/files"', 'method="post"', 'enctype="multipart/form-data"'))
    assert "data-channel-action" not in form and " disabled" not in form
    assert 'aria-describedby="fileupload-hint"' in form and 'id="fileupload-hint"' in form


def test_without_a_route_nothing_can_be_sent():
    page = page_of(FileUpload)
    assert " disabled" in re.search(r'<button[^>]*type="submit"[^>]*>', page)[0]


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


def test_without_on_remove_nothing_was_done():
    app = App.boot("files", strict_caps=False)
    app.add(FileUpload)
    assert "nothing was done" in str(app.dispatch("fileupload.remove", key="one"))
