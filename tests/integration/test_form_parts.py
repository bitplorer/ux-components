"""Button, Input, Textarea, Label and Checkbox: what a screen reader and a posted form get from them."""
from __future__ import annotations

import re
from urllib.parse import quote

import pytest

from tests.chrome import Chrome, wait_for
from tests.visitor_flow import send_form, without_script
from ux_components.button import Button
from ux_components.checkbox import Checkbox
from ux_components.input import Input
from ux_components.label import Label
from ux_components.textarea import Textarea
from ux_compose import Component, ValidationError, action, bind, div, post_form, select


class Signup(Component):
    id = "signup"

    def render(self):
        return div(
            post_form(
                Input("Email", name="email", type="email", autocomplete="email", hint="We never share it"),
                Textarea("About you", name="about"),
                Checkbox("I agree", name="agree"),
                Button("Join", type="submit", **bind(self.join)),
            ),
            id=self.id,
        )

    @action(caps=())
    def join(self, email: str = "", about: str = "", agree: str = ""):
        raise ValidationError(f"agree was {agree}", fields={"email": "Taken", "about": "Too short", "agree": "Please agree"})


def _one(html, pattern):
    (found,) = re.findall(pattern, html)
    return found


def test_a_refused_form_names_each_field_and_keeps_what_was_typed():
    http = without_script(Signup)
    answer = send_form(http, http.get("/").text, "signup.join", email="a@b.test", about="x <y>", agree="on")
    html = answer.text
    assert answer.status_code == 422 and "agree was on" in html
    # The hint stays, the refusal comes after it.
    hints = {"email": "field-email-hint "}
    for name in ("email", "about", "agree"):
        tag = _one(html, rf'<(?:input|textarea)[^>]*name="{name}"[^>]*>')
        assert 'aria-invalid="true"' in tag and f'aria-describedby="{hints.get(name, "")}signup.join-{name}-refused"' in tag
    assert 'value="a@b.test"' in _one(html, r'<input[^>]*name="email"[^>]*>')
    assert "checked" in _one(html, r'<input[^>]*name="agree"[^>]*>')
    assert "x &lt;y&gt;</textarea>" in html


@pytest.mark.parametrize("part, tag", [(Input, "input"), (Textarea, "textarea"), (Checkbox, "input")])
def test_label_hint_and_error_belong_to_the_field(part, tag):
    html = part("City", name="city", hint="Where you live", error="Unknown").__render__()
    assert 'for="field-city"' in _one(html, r"<label[^>]*>")
    field = _one(html, rf"<{tag}[^>]*>")
    assert 'id="field-city"' in field and 'aria-invalid="true"' in field
    assert 'aria-describedby="field-city-hint field-city-error"' in field
    plain = part("City", name="city", id="second").__render__()
    assert 'for="second"' in plain and 'id="second"' in plain
    assert "aria-describedby" not in plain and 'aria-invalid="' not in plain and "<p" not in plain


def test_what_the_page_gives_is_text():
    bad = '"><script>x</script>'
    for node in (Button(bad), Label(bad, html_for=bad), Input(bad, name="a", value=bad, hint=bad, error=bad),
                 Textarea(bad, name="a", value="</textarea>" + bad), Checkbox(bad, name="a", value=bad)):
        assert "<script" not in node.__render__()


def test_the_button_sends_no_form_by_accident_and_knows_its_kinds():
    assert 'type="button"' in Button("Open").__render__()
    looks = {Button("x", kind=kind).__render__() for kind in Button.KINDS}
    assert len(looks) == len(Button.KINDS)
    with pytest.raises(ValueError, match="'big': use one of primary, secondary, ghost, danger"):
        Button("x", kind="big").__render__()


def test_a_box_that_is_not_checked_has_no_checked_attribute():
    assert "checked" not in Checkbox("News", name="news", checked=False).__render__()
    assert "checked" in Checkbox("News", name="news", checked=True).__render__()


def test_chrome_gives_each_control_its_name_and_description():
    page = div(
        Input("Email", name="email", hint="We never share it", error="Taken"),
        Textarea("About you", name="about", hint="A few lines"),
        Checkbox("I agree", name="agree", hint="Needed"),
        Label("Country", html_for="country"),
        select(id="country"),
        Button("Join"),
    )
    chrome = Chrome()
    try:
        chrome.call("Page.navigate", {"url": "data:text/html," + quote(f"<title>parts</title>{page}")}, chrome.session)
        wait_for(chrome, "document.title === 'parts' && document.readyState === 'complete'")
        nodes = chrome.call("Accessibility.getFullAXTree", {}, chrome.session)["result"]["nodes"]
    finally:
        chrome.close()
    seen = {
        (n["role"]["value"], n["name"]["value"]): n.get("description", {}).get("value", "")
        for n in nodes
        if not n.get("ignored") and "name" in n
    }
    assert seen["textbox", "Email"] == "We never share it Taken"
    assert seen["textbox", "About you"] == "A few lines"
    assert seen["checkbox", "I agree"] == "Needed"
    assert ("combobox", "Country") in seen
    assert ("button", "Join") in seen
