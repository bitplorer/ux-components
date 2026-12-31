import asyncio
import json
import re

import pytest
from starlette.testclient import TestClient

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import ORIGIN, Forms, boot, browser_post, next_cookie, page_controls, visit, without_script
from ux_components.fileupload import FileUpload
from ux_compose import App, Component, ValidationError, action, bind, button, div, sign_in


def anybody():
    return True


def test_inputs():
    names = ("label", "hint", "submit_label", "progress_label", "cancel_label", "remove_label")  # seen only with the field
    check_inputs(
        FileUpload,
        items=lambda x: {"items": lambda: [("one", x)]},
        types=lambda x: {"types": (".txt",), "can_change": anybody},
        max_bytes=None,
        max_files=lambda x: {"max_files": 1, "can_change": anybody},
        max_items=lambda x: {"max_items": 1, "can_change": anybody},
        full=lambda x: {"max_items": 1, "full": x, "can_change": anybody},
        empty=lambda x: {"items": (), "empty": x},
        can_change=lambda x: {"can_change": anybody},
        remove_all_label=lambda x: {"remove_all_label": x, "can_change": anybody},
        on_remove_all=lambda keys: None,
        **{name: lambda x, name=name: {name: x, "can_change": anybody} for name in names},
    )


class Shop:
    """An app that keeps names, and one visitor of it."""

    def __init__(self, *kept, **inputs):
        self.kept = dict.fromkeys(kept, "")
        self.upload = FileUpload(
            items=lambda: tuple((name, name) for name in self.kept),
            **{"on_upload": self.keep, "types": (".txt",), "max_bytes": 10, "max_files": 2, "can_change": anybody} | inputs,
        )

    def keep(self, files):
        if any(file.filename == "bad.txt" for file in files):
            raise ValidationError("Not sent", fields={"files": "Not a text."})
        self.kept |= {file.filename: file.file.read() for file in files}
        return "Saved"

    def open(self):
        _, asgi, _ = boot(self.upload)
        cookie, self.page = visit(asgi)
        self.client = TestClient(asgi, raise_server_exceptions=False)
        self.head = {**ORIGIN, "X-Channel": "1", "Cookie": cookie}
        return self

    def send(self, *names, data=b"A"):
        control = next(c for c in page_controls(self.page) if c["action"] == "fileupload.upload")
        intent = json.dumps({
            "action": control["action"], "args": control["sealed"], "cap": control["cap"], "form": {},
            "files": [{"name": name, "size": len(data)} for name in names],
        }).encode()
        body = len(intent).to_bytes(4) + intent + data * len(names)
        head = {**self.head, "Content-Type": "application/ux-channel+upload"}
        return self.client.post("/ux-channel/upload", headers=head, content=body)


def test_the_files_arrive_and_the_page_shows_them():
    shop = Shop().open()
    said = shop.send("a.txt", "b.txt")
    assert said.json()["ok"] and shop.kept == {"a.txt": b"A", "b.txt": b"A"}
    assert "Files: 2" in said.text and "Saved" in said.text


@pytest.mark.parametrize("names, data", [(["a.exe"], b"A"), (["a.txt"], b"A" * 11), (["a.txt"] * 3, b"A"), (["bad.txt"], b"A"), ([], b"")])
def test_a_wrong_file_is_refused_at_the_field(names, data):
    shop = Shop().open()
    refused = shop.send(*names, data=data)
    assert refused.status_code == 422 and list(refused.json()["error"]["fields"]) == ["files"] and shop.kept == {}


def test_the_field_says_what_the_server_takes():
    page = Shop(hint="At most 5 MB").open().page
    field = re.search(r'<input[^>]*type="file"[^>]*>', page)[0]
    assert 'accept=".txt"' in field and " multiple=" in field and 'aria-describedby="fileupload-hint fileupload-wrong"' in field
    assert 'data-channel-error="files"' in re.search(r'<p[^>]*id="fileupload-wrong"[^>]*>', page)[0]
    assert "data-channel-upload-progress" in page and "data-channel-upload-cancel" in page
    assert " multiple=" not in re.search(r'<input[^>]*type="file"[^>]*>', Shop(max_files=1).open().page)[0]


@pytest.mark.parametrize("name, said", [("a.txt", None), ("bad.txt", "Not a text."), ("a.exe", "only .txt")])
def test_it_works_without_the_script(name, said):
    shop = Shop()
    client = without_script(shop.upload)
    form = Forms(client.get("/").text).of("fileupload.upload")
    fields = {key: value for key, value in form["fields"].items() if key != "files"}
    answer = client.post(form["to"], data=fields, files=[("files", (name, b"AAA"))])
    if said is None:
        assert answer.status_code == 303 and shop.kept == {"a.txt": b"AAA"}
    else:
        assert answer.status_code == 422 and said in answer.text and shop.kept == {}
        assert re.search(r'<input[^>]*aria-invalid="true"', answer.text)


def test_no_more_files_than_there_is_place_for():
    shop = Shop("a", "b", max_items=3).open()
    assert " multiple=" not in re.search(r'<input[^>]*type="file"[^>]*>', shop.page)[0]  # one place is left
    refused = shop.send("c.txt", "d.txt")
    assert "1 more can be added" in refused.text and len(shop.kept) == 2
    said = shop.send("c.txt")
    assert "No more files" in said.text and 'type=\\"file' not in said.text and "fileupload-full" in said.text.split("focus")[-1]
    assert "0 more can be added" in shop.send("d.txt").text and len(shop.kept) == 3  # the button of an old page


def test_a_file_with_an_address_is_a_link():
    page = page_of(FileUpload, items=[("a", "Linen.pdf", "/files/a"), ("b", "Oak.pdf")])
    assert re.search(r'<a [^>]*href="/files/a"[^>]*>Linen.pdf</a>', page) and page.count("<a ") == 1


upload = FileUpload()


class Desk(Component):
    id = "desk"

    def render(self):
        return div(button("Enter", type="button", **bind(self.enter)), upload, id=self.id)

    @action
    def enter(self):
        return sign_in("ada")


def test_only_who_is_signed_in_can_change_if_the_app_says_nothing():
    app, asgi, _ = boot(Desk)
    app.add(upload)
    cookie, page = visit(asgi)
    assert "Sign in to change the files" in page and "<form" not in page and "fileupload.upload" not in page
    cookie = next_cookie(cookie, browser_post(asgi, cookie, "desk.enter"))
    page = visit(asgi, cookie)[1]
    assert "Sign in to change the files" not in page and "fileupload.upload" in page

def _reads_the_file(asgi, cookie, cap, sealed):
    """The status of an upload, and if the server asked for the bytes of its file."""
    intent = json.dumps({
        "action": "fileupload.upload", "args": sealed, "cap": cap, "form": {}, "files": [{"name": "a.txt", "size": 1}],
    }).encode()
    parts = [
        {"type": "http.request", "body": len(intent).to_bytes(4) + intent, "more_body": True},
        {"type": "http.request", "body": b"A", "more_body": False},
    ]
    left, sent = list(parts), []

    async def receive():
        return left.pop(0) if left else {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    head = {**ORIGIN, "host": "testserver", "x-channel": "1", "cookie": cookie, "content-type": "application/ux-channel+upload"}
    scope = {
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "POST", "scheme": "http",
        "path": "/ux-channel/upload", "raw_path": b"/ux-channel/upload", "root_path": "", "query_string": b"",
        "headers": [(name.encode(), value.encode()) for name, value in head.items()],
        "client": ("127.0.0.1", 1), "server": ("testserver", 80),
    }
    asyncio.run(asgi(scope, receive, send))
    return sent[0]["status"], not left


def test_the_files_of_a_guest_are_refused_before_they_are_read():
    app, asgi, _ = boot(Desk)
    app.add(upload)
    guest, _ = visit(asgi)
    ada, _ = visit(asgi)
    ada = next_cookie(ada, browser_post(asgi, ada, "desk.enter"))
    button_of_ada = next(c for c in page_controls(visit(asgi, ada)[1]) if c["action"] == "fileupload.upload")
    for cap in (None, "", button_of_ada["cap"]):
        status, read = _reads_the_file(asgi, guest, cap, button_of_ada["sealed"])
        assert status in (401, 403) and not read
    assert _reads_the_file(asgi, ada, button_of_ada["cap"], button_of_ada["sealed"])[1]  # hers is read


def test_who_may_not_change_the_files_sees_them_without_a_button():
    page = page_of(FileUpload, items=[("a", "Linen.pdf")], on_remove_all=lambda keys: None)
    assert "Linen.pdf" in page and "<button" not in page


def test_the_server_asks_again_who_may_change_the_files():
    may, gone = [True], []
    shop = Shop("a", can_change=lambda: may[0], on_remove=gone.append, on_remove_all=gone.append).open()
    app = App.boot("files", strict_caps=False)
    app.add(shop.upload)
    for no in (False, "no", None):
        may[0] = no
        assert shop.send("b.txt").status_code == 422 and [*shop.kept] == ["a"]
        for name, given in (("remove", {"key": "a"}), ("remove_all", {"shown": shop.upload._shown()})):
            with pytest.raises(ValidationError):
                app.dispatch(f"fileupload.{name}", **given)
    assert gone == []
    may[0] = True
    app.dispatch("fileupload.remove", key="a")
    assert shop.send("b.txt").json()["ok"] and gone == ["a"]


def test_without_on_upload_nothing_was_saved():
    refused = Shop(on_upload=None).open().send("a.txt")
    assert refused.status_code == 422 and "nothing was saved" in refused.text


def test_after_remove_the_focus_is_on_what_is_next_to_it():
    shop = Shop("a", "b", "c", on_remove=lambda key: shop.kept.pop(key))
    app = App.boot("files", strict_caps=False)
    app.add(shop.upload)
    for key, then in (("b", "remove-c"), ("c", "remove-a"), ("a", "file")):
        assert f"'target': 'fileupload-{then}'" in str(app.dispatch("fileupload.remove", key=key))


def test_on_remove_gets_only_a_key_that_is_there_now():
    files, got = {"a": "Linen.pdf"}, []

    def on_remove(key):
        got.append(files.pop(key))
        return "Removed"

    app = App.boot("files", strict_caps=False)
    app.add(FileUpload(can_change=anybody, items=lambda: tuple(files.items()), on_remove=on_remove))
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
    upload = FileUpload(can_change=anybody, items=lambda: tuple(files.items()), on_remove_all=on_remove_all)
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
    app.add(FileUpload(can_change=anybody))
    assert "nothing was done" in str(app.dispatch("fileupload.remove", key="one"))
