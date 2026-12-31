"""The kit Login signs the visitor in and out for the whole app."""
from __future__ import annotations

from tests.visitor_flow import boot, browser_post, next_cookie, send_form, visit, without_script
from ux_components.login import Login

GOOD = {"email": "ada@example.test", "password": "correct horse 1"}


class Gate(Login):
    id = "login"

    def __init__(self):
        super().__init__(on_login=lambda email, password: 7 if password == GOOD["password"] else None)


def test_login_signs_in_and_out_for_the_whole_app():
    _app, asgi, _inst = boot(Gate)
    cookie, page = visit(asgi)
    assert "Sign out" not in page
    r = browser_post(asgi, cookie, "login.login", typed=GOOD)
    assert r.json()["ops"] == [{"op": "reload"}]
    signed_in = next_cookie(cookie, r)
    assert signed_in != cookie
    assert "Sign out" in visit(asgi, signed_in)[1]
    r = browser_post(asgi, signed_in, "login.logout")
    assert r.json()["ops"] == [{"op": "reload"}]
    signed_out = next_cookie(signed_in, r)
    assert signed_out not in (cookie, signed_in)
    for old in (signed_out, signed_in):  # a kept copy of the cookie is worth nothing
        assert "Sign out" not in visit(asgi, old)[1]


def test_a_wrong_password_does_not_sign_in():
    _app, asgi, _inst = boot(Gate)
    cookie, _ = visit(asgi)
    r = browser_post(asgi, cookie, "login.login", typed={**GOOD, "password": "wrong horse 1"})
    assert "set-cookie" not in r.headers
    assert "That did not work." in r.text


def test_login_works_without_the_script():
    client = without_script(Gate)
    page = client.get("/?from=mail").text
    wrong = send_form(client, page, "login.login", **{**GOOD, "password": "wrong horse 1"})
    assert wrong.status_code == 422 and "That did not work." in wrong.text
    assert "set-cookie" not in wrong.headers and "wrong horse 1" not in wrong.text
    right = send_form(client, wrong.text, "login.login", **GOOD)
    assert (right.status_code, right.headers["location"]) == (303, "/?from=mail")
    page = client.get("/").text
    assert "Sign out" in page
    assert send_form(client, page, "login.logout").status_code == 303
    assert "Sign out" not in client.get("/").text
