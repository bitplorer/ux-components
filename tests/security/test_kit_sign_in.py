"""The kit Login signs the visitor in and out for the whole app."""
from __future__ import annotations

import logging

import pytest

from ux_compose import ValidationError
from tests.visitor_flow import boot, browser_post, next_cookie, reading, send_form, visit, without_script
from ux_components.login import Login
from ux_components.otp import Otp
from ux_components.otpgate import OtpGate

GOOD = {"email": "ada@example.test", "password": "correct horse 1"}


class Gate(Login):
    id = "login"

    def authenticate(self, *, email, password, name, signup):
        if password != GOOD["password"]:
            return self.Reject("Wrong address or password.")
        return self.Accept(7)


def test_login_signs_in_and_out_for_the_whole_app():
    _app, asgi, _inst = boot(Gate)
    cookie, page = visit(asgi)
    assert "Sign out" not in page
    r = browser_post(asgi, cookie, "login.submit", typed=GOOD)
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
    r = browser_post(asgi, cookie, "login.submit", typed={**GOOD, "password": "wrong horse 1"})
    assert "set-cookie" not in r.headers
    assert "Wrong address or password." in r.text


@pytest.mark.parametrize("card, code", [(Otp, "123456"), (OtpGate, "2468")])
def test_no_code_is_accepted_until_on_verify_is_written(card, code, caplog):
    app, asgi, inst = boot(card)
    cookie, _ = visit(asgi)
    refused = browser_post(asgi, cookie, f"{card.id}.verify", typed={"code": code})
    assert refused.status_code == 422 and "not set up yet" in refused.text
    with reading(app, cookie):
        assert not inst.ok
    assert "on_verify() is not written" in caplog.text


@pytest.mark.parametrize("card, code", [(Otp, "123456"), (OtpGate, "2468")])
def test_only_none_accepts_a_code(card, code):
    answers = [None, False]
    mine = type("Mine", (card,), {"id": card.id, "on_verify": lambda self, code: answers.pop(0)})
    app, asgi, inst = boot(mine)
    cookie, _ = visit(asgi)
    for good in (True, False):  # a refused code also takes back an earlier good one
        page = visit(asgi, cookie)[1]
        if not good and f"{card.id}.verify" not in page:
            with app.trust(), reading(app, cookie), pytest.raises(ValidationError):
                app.dispatch(f"{card.id}.verify", code=code)
        else:
            r = browser_post(asgi, cookie, f"{card.id}.verify", typed={"code": code})
            assert r.status_code == (200 if good else 422), r.text
        with reading(app, cookie):
            assert bool(inst.ok) is good


@pytest.mark.parametrize("card, code", [(Otp, "12345\u00b2"), (Otp, "12345\u0966"), (OtpGate, "246\u00b2")])
def test_on_verify_gets_only_the_digits_0_to_9(card, code):
    asked = []
    mine = type("Mine", (card,), {"id": card.id, "on_verify": lambda self, code: asked.append(code)})
    _app, asgi, _inst = boot(mine)
    cookie, _ = visit(asgi)
    r = browser_post(asgi, cookie, f"{card.id}.verify", typed={"code": code})
    assert r.status_code == 422 and "Enter all" in r.text and asked == []


def test_nobody_signs_in_until_authenticate_is_written(caplog):
    _app, asgi, _inst = boot(Login)
    cookie, _ = visit(asgi)
    with caplog.at_level(logging.WARNING, "ux_compose"):
        r = browser_post(asgi, cookie, "login.submit", typed=GOOD)
    assert "set-cookie" not in r.headers and "not set up yet" in r.text
    assert "authenticate() is not written" in caplog.text


def test_login_works_without_the_script():
    client = without_script(Gate)
    page = client.get("/?from=mail").text
    wrong = send_form(client, page, "login.submit", **{**GOOD, "password": "wrong horse 1"})
    assert wrong.status_code == 422 and "Wrong address or password." in wrong.text
    assert "set-cookie" not in wrong.headers and "wrong horse 1" not in wrong.text
    right = send_form(client, wrong.text, "login.submit", **GOOD)
    assert (right.status_code, right.headers["location"]) == (303, "/?from=mail")
    page = client.get("/").text
    assert "Sign out" in page
    assert send_form(client, page, "login.logout").status_code == 303
    assert "Sign out" not in client.get("/").text
