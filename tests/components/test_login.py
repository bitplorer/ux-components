import pytest

from ux_behavior import AuthorityError

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, next_cookie, visit
from ux_components.login import Login
from ux_compose import App, ValidationError, current_user, p

ADA = {"email": "ada@example.com", "password": "analytical 1"}
SHORT = "Use 8 or more characters, with at least one number."


def _new_account(app, component):
    component.joining = True


def _asked(app, component):
    app.dispatch("login.ask", email="ada@example.com")


def test_inputs():
    signed_in = dict.fromkeys(("signed_in", "sign_out_label", "after"))
    check_inputs(Login, signup_title=None, name_label=None, signup_label=None, sent=None, **signed_in)
    check_inputs(
        Login, _new_account, on_signup=lambda name, email, password: None, submit_label=None, sent=None, **signed_in
    )
    form = dict.fromkeys(("name_label", "email_label", "password_label", "reveal_label", "submit_label", "signup_label"))
    check_inputs(Login, _asked, on_signup_email=lambda email: None, **form, **signed_in)


def _app(**inputs):
    app = App.boot("login", strict_caps=False)
    login = Login(**inputs)
    app.add(login)
    return app, login


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(f"login.{action}", **typed)
    return refused.value


def test_only_a_checked_form_gets_as_far_as_the_app():
    got = []
    app, login = _app(on_login=lambda *given: got.append(given), on_signup=lambda *given: got.append(given))
    assert _refused(app, "login", email="bad", password="").fields == {
        "email": "Enter an e-mail address like name@example.com.", "password": "Enter your password."}
    assert set(_refused(app, "login", email="ada@example.com" + "m" * 1000, password="x").fields) == {"email"}
    assert set(_refused(app, "signup", name=" ", email="ada@example.com", password="analytical").fields) == {"name", "password"}
    assert _refused(app, "signup", name="Ada", email="ada@example.com", password="short 1").fields == {"password": SHORT}
    for name in ("", "   ", "\t\t", "A" * 201):
        assert set(_refused(app, "signup", name=name, **ADA).fields) == {"name"}
    assert set(_refused(app, "signup", name="Ada", email="ada@example.com", password=" " * 9).fields) == {"password"}
    assert got == []
    assert "did not work" in str(_refused(app, "login", email=" Ada@Example.com", password=ADA["password"]))
    assert "No account was made" in str(_refused(app, "signup", name=" O ", **ADA))
    assert got == [("ada@example.com", "analytical 1"), ("O", "ada@example.com", "analytical 1")]
    assert "analytical 1" not in repr(vars(login))


@pytest.mark.parametrize("action", ["login", "signup", "ask"])
@pytest.mark.parametrize("email", [
    "ada@example.com" + "m" * 1000,
    " ada@example.com" + "m" * 1000,  # without the space it is still too long
    "ada@example.com" + "m" * 239 + " " + "m" * 1000,  # cut at 254 or 255 it would look right
    "ada@example.com" + "m" * 239 + "\u00a0" + "m" * 1000,
], ids=["long", "leading-space", "space-at-255", "nbsp-at-255"])
def test_a_too_long_address_is_refused_and_not_cut(action, email):
    got = []
    ways = {"ask": {"on_signup_email": got.append}, "signup": {"on_signup": lambda *given: got.append(given)}}
    app, login = _app(on_login=lambda *given: got.append(given), **ways.get(action, {}))
    typed = {"email": email} if action == "ask" else {**ADA, "email": email}
    assert set(_refused(app, action, **typed, **({"name": "Ada"} if action == "signup" else {})).fields) == {"email"}
    assert got == [] and not login.asked


def test_an_address_alone_signs_nobody_in_and_the_page_says_the_same_for_each():
    got = []

    def on_signup_email(email):
        got.append(email)
        return 7 if email.startswith("ada") else None  # as if it were the id of a user

    _app, asgi, _ = boot(Login(on_signup_email=on_signup_email))
    pages = []
    for email in ("Ada@example.com", "ben@example.com"):
        visitor, _ = visit(asgi)
        browser_post(asgi, visitor, "login.show")
        page = visit(asgi, visitor)[1]
        assert 'name="email"' in page and 'name="name"' not in page and 'type="password"' not in page
        assert browser_post(asgi, visitor, "login.ask", typed={"email": "bad"}).json()["ok"] is False
        answer = browser_post(asgi, visitor, "login.ask", typed={"email": email})
        assert "set-cookie" not in answer.headers and "login-sent" in answer.text and email not in answer.text
        pages.append(visit(asgi, visitor)[1])
        assert "Look in your mail" in pages[-1] and "Sign out" not in pages[-1] and "<input" not in pages[-1]
    assert got == ["ada@example.com", "ben@example.com"]


def test_an_address_that_the_app_refuses_can_be_typed_again():
    def refuse(email):
        raise ValidationError("Too many today", fields={"email": "Too many today"})

    app, login = _app(joining=True, on_signup_email=refuse)
    assert "Too many today" in str(_refused(app, "ask", email="ada@example.com"))
    assert not login.asked and 'name="email"' in login.__render__()


def test_a_link_is_sent_once_until_the_visitor_goes_back_to_the_form():
    got = []
    app, login = _app(on_signup_email=got.append)
    app.dispatch("login.ask", email="ada@example.com")
    app.dispatch("login.ask", email="ada@example.com")
    assert len(got) == 1
    app.dispatch("login.show", signup=True)
    assert 'name="email"' in login.__render__()
    assert "not set up yet" in str(_refused(_app()[0], "ask", email="ada@example.com"))


def _password_characters():
    """Every character ``str.strip`` treats as space, and two that only look like it."""
    return [chr(i) for i in range(0x110000) if chr(i).isspace()] + ["\u200b", "\ufeff"]


def test_a_password_arrives_as_it_was_typed():
    got = []
    app, _ = _app(on_login=lambda email, password: got.append(password), on_signup=lambda name, email, password: got.append(password))
    for secret in (typed for char in _password_characters() for typed in (char * 8, char + "password12", "password12" + char)):
        _refused(app, "login", email="ada@example.com", password=secret)
        assert got.pop() == secret, repr(secret)
        if "password12" in secret:
            _refused(app, "signup", name="Ada", email="ada@example.com", password=secret)
            assert got.pop() == secret, repr(secret)


def test_nobody_signs_in_until_the_app_checks_the_password():
    app, _ = _app()
    assert "not set up yet" in str(_refused(app, "login", **ADA))
    assert "not set up yet" in str(_refused(app, "signup", name="Ada", **ADA))


def test_the_actions_need_their_caps():
    got = []
    app = App.boot("login", strict_caps=True)
    app.add(Login(on_login=lambda *given: got.append(given), on_signup_email=got.append))
    for action, typed in (("login", ADA), ("signup", {"name": "Ada", **ADA}), ("ask", {"email": "ada@example.com"}), ("logout", {})):
        with pytest.raises(AuthorityError):
            app.dispatch(f"login.{action}", **typed)
    assert got == []


@pytest.mark.parametrize("answer", [True, False, ""])
def test_an_answer_that_is_no_id_signs_nobody_in(answer):
    _app, asgi, _ = boot(Login(on_login=lambda email, password: answer))
    ada, _ = visit(asgi)
    assert browser_post(asgi, ada, "login.login", typed=ADA).json()["ok"] is False
    assert "Sign out" not in visit(asgi, ada)[1]


def test_a_new_account_is_signed_in_and_sees_its_own_text():
    users = {}

    def on_signup(name, email, password):
        users[7] = name
        return 7

    _app, asgi, _ = boot(Login(on_login=lambda email, password: None, on_signup=on_signup, after="/desk",
                               signed_in=lambda: p(f"Hello {users[current_user()]}"), sign_out_label="Leave"))
    ada, page = visit(asgi)
    assert 'autocomplete="current-password"' in page and 'name="name"' not in page
    browser_post(asgi, ada, "login.show")
    page = visit(asgi, ada)[1]
    assert 'autocomplete="new-password"' in page and 'name="name"' in page
    assert page.count("data-ux-keep-value") == 3
    for name in ("name", "email", "password"):
        assert f'for="login-field-{name}"' in page and f'id="login-field-{name}"' in page
    done = browser_post(asgi, ada, "login.signup", typed={"name": "Ada", **ADA})
    assert "/desk" in str(done.json()["ops"])
    page = visit(asgi, next_cookie(ada, done))[1]
    assert "Hello Ada" in page and "Leave" in page and 'type="password"' not in page
