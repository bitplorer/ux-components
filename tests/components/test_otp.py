import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.otp import Otp
from ux_compose import App, ValidationError


def _done(app, component):
    component.ok = True


def test_inputs():
    check_inputs(
        Otp,
        length=None,
        done=None,
        again_label=None,
        class_done=None,
        resend_label=lambda x: {"resend_label": x, "on_resend": str},
        class_resend=lambda x: {"classes": {"resend": x}, "on_resend": str},
    )
    form = dict.fromkeys(("label", "submit_label", "resend_label", "class_form", "class_label", "class_input", "class_resend"))
    check_inputs(Otp, _done, length=None, **form)


def _otp(**inputs):
    app = App.boot("otp", strict_caps=False)
    otp = Otp(**inputs)
    app.add(otp)
    return app, otp


def _refused(app, code):
    with pytest.raises(ValidationError) as refused:
        app.dispatch("otp.verify", code=code)
    return refused.value.fields["code"]


def test_on_verify_gets_only_a_code_of_the_right_length_and_digits():
    asked = []
    app, otp = _otp(length=4, on_verify=lambda code: asked.append(code) or True)
    for code in ("", "123", "12345", "1" * 5000):
        assert _refused(app, code) == "Enter all 4 digits."
    for code in ("123\u00b2", "123\u0966", "12a4"):
        assert _refused(app, code) == "Enter only the digits 0 to 9."
    assert asked == [] and not otp.ok
    app.dispatch("otp.verify", code=" 12-34 ")
    assert asked == ["1234"] and otp.ok


@pytest.mark.parametrize("answer", [False, None, "", "no", 1])
def test_only_true_accepts_a_code(answer):
    app, otp = _otp(on_verify=lambda code: answer)
    assert _refused(app, "123456") == "This code is not right."
    assert not otp.ok


def test_no_code_is_accepted_until_the_app_checks_it():
    app, otp = _otp()
    assert "not set up yet" in _refused(app, "123456")
    assert not otp.ok


def test_the_app_refuses_in_its_own_words():
    def on_verify(code):
        raise ValidationError("Too late", fields={"code": "This code is too old."})

    app, _ = _otp(on_verify=on_verify)
    assert _refused(app, "123456") == "This code is too old."


def test_a_new_code_is_sent_by_the_app_and_only_while_one_is_asked_for():
    assert "otp.resend" not in page_of(Otp)
    sent = []
    app, otp = _otp(on_verify=lambda code: True, on_resend=lambda: sent.append("sent"))
    assert "new code is on its way" in str(app.dispatch("otp.resend"))
    app.dispatch("otp.verify", code="123456")
    app.dispatch("otp.resend")
    assert sent == ["sent"]
    app, otp = _otp(on_resend=lambda: "Look at your phone")
    assert "Look at your phone" in str(app.dispatch("otp.resend"))
    app, otp = _otp()
    assert "on its way" not in str(app.dispatch("otp.resend"))


def test_another_code_can_be_entered_afterwards():
    _app, asgi, _ = boot(Otp(on_verify=lambda code: code == "123456"))
    ada, _ = visit(asgi)
    browser_post(asgi, ada, "otp.verify", typed={"code": "123456"})
    page = visit(asgi, ada)[1]
    assert "The code is right" in page and 'name="code"' not in page
    browser_post(asgi, ada, "otp.reset")
    assert 'name="code"' in visit(asgi, ada)[1]
