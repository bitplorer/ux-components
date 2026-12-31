import re
from dataclasses import dataclass

import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, send_form, visit, without_script
from ux_components.formlayout import Field, FormLayout
from ux_compose import Component, MorphState, ValidationError, action, div
from ux_valio import StringValidator


class Contact(Component):
    id = "contact"
    saved = MorphState("")

    def render(self):
        fields = (
            Field("city", "City"),
            Field("note", "Note", "textarea"),
            Field("size", "Size", choices=(("", "Choose one"), ("s", "Small"), ("l", "Large")), hint="Large is 2 m"),
            Field("news", "News", "checkbox"),
            Field("pin", "Pin", "password"),
        )
        return div(
            f"saved={self.saved}",
            FormLayout(fields, submit=self.save, values={"city": "Oslo", "news": True, "pin": "zz-pin"}),
            id=self.id,
        )

    @action
    def save(self, city: str = "", note: str = "", size: str = "", news: str = "", pin: str = ""):
        if city != "Oslo":
            raise ValidationError("Check the form", fields={"city": "Only Oslo"})
        self.saved = f"{city} {note} {news}"


def test_inputs():
    check_inputs(
        FormLayout,
        fields=lambda x: {"fields": [Field("one", x)]},
        submit=None,
        values=lambda x: {"values": {"name": "Ada"}},
        )


def test_without_an_action_the_button_is_disabled():
    assert " disabled=" in re.search(r"<button[^>]*>", page_of(FormLayout))[0]


def test_a_label_a_hint_and_a_choice_are_escaped():
    page = page_of(FormLayout, fields=[Field("a", "<i>1", hint="<i>2", choices=[("<i>3", "<i>4")])])
    assert "<i>" not in page and all(f"&lt;i&gt;{n}" in page for n in range(1, 5))


@pytest.mark.parametrize("given", [{}, {"type": "textarea"}, {"type": "checkbox"}, {"type": "password"}, {"choices": [("b", "B")]}])
def test_a_hint_belongs_to_its_field(given):
    page = page_of(FormLayout, fields=[Field("a", "A", hint="At most 9", **given)])
    [field] = re.findall(r'<(?:input|select|textarea)[^>]*name="a"[^>]*>', page)
    assert 'aria-describedby="formlayout-hint-a"' in field and re.search(r'id="formlayout-hint-a"[^>]*>At most 9<', page)
    assert "aria-describedby" not in page_of(FormLayout, fields=[Field("a", "A", **given)])


@pytest.mark.parametrize("given", [{}, {"type": "textarea"}, {"type": "checkbox"}, {"type": "password"}, {"choices": [("b", "B")]}])
def test_a_field_is_required_or_disabled(given):
    page = page_of(FormLayout, fields=[Field("a", "A", required=True, **given), Field("b", "B", disabled=True, **given)])
    one, two = re.findall(r'<(?:input|select|textarea)[^>]*name="[ab]"[^>]*>', page)
    assert " required" in one and " disabled" not in one and " disabled" in two and " required" not in two
    assert page.count('<span aria-hidden="true"> *</span>') == 1


def test_a_field_with_choices_shows_the_one_that_is_given():
    page = page_of(FormLayout, fields=[Field("a", "A", choices=[("1", "One"), ("2", "Two")])], values={"a": 2})
    assert re.findall(r"<option[^>]*selected[^>]*>([^<]*)", page) == ["Two"]
    assert 'for="formlayout-field-a"' in page and "<input" not in page

def test_a_field_has_its_label_and_a_box_is_checked_only_when_it_is_true():
    page = page_of(FormLayout, fields=(Field("a", "A", "checkbox"), Field("b", "B", "checkbox")), values={"a": True, "b": False})
    assert page.count(" checked") == 1
    assert 'for="formlayout-field-a"' in page and 'id="formlayout-field-a"' in page


@dataclass
class Sized:
    size: str = StringValidator(in_choice=("s", "l"), message="Choose one.")


@pytest.mark.parametrize("sent", ["xl", ""])
def test_the_form_class_refuses_what_is_no_choice_before_the_action_runs(sent):
    got = []

    class Shirt(Component):
        id = "shirt"

        def render(self):
            fields = (Field("size", "Size", choices=(("", "Choose one"), ("s", "Small"), ("l", "Large"))),)
            return div(FormLayout(fields, submit=self.order), id=self.id)

        @action
        def order(self, form: Sized):
            got.append(form.size)

    _app, asgi, _ = boot(Shirt)
    ada, _ = visit(asgi)
    refused = browser_post(asgi, ada, "shirt.order", typed={"size": sent})
    html = refused.json()["ops"][0]["html"]
    assert refused.status_code == 422 and got == []
    assert re.search(r'<select[^>]*aria-invalid="true"', html) and re.search(r'role="alert"[^>]*>Choose one\.<', html)
    browser_post(asgi, ada, "shirt.order", typed={"size": "l"})
    assert got == ["l"]


@pytest.mark.parametrize("type", ["text", "password", "textarea"])
def test_a_field_can_tell_the_browser_what_it_is_for(type):
    page = page_of(FormLayout, fields=(Field("a", "A", type, "street-address"), Field("b", "B", type)))
    assert page.count(" autocomplete=") == 1 and 'autocomplete="street-address"' in page


def test_a_card_number_does_not_come_back_with_a_refusal():
    class Paying(Component):
        id = "paying"

        def render(self):
            fields = (Field("number", "Card number", "text", "cc-number"), Field("city", "City"))
            return div(FormLayout(fields, submit=self.pay), id=self.id)

        @action
        def pay(self, number: str = "", city: str = ""):
            raise ValidationError("Not paid", fields={"number": "Look at the number"})

    _app, asgi, _ = boot(Paying)
    ada, _ = visit(asgi)
    answer = browser_post(asgi, ada, "paying.pay", typed={"number": "zz-number", "city": "Oslo"}).text
    assert "Look at the number" in answer and "Oslo" in answer and "zz-number" not in answer


@pytest.mark.parametrize("type", ["password", "Password"])
def test_a_password_never_goes_to_the_page(type):
    assert "zz-pin" not in page_of(FormLayout, fields=(Field("pin", "Pin", type),), values={"pin": "zz-pin"})


@pytest.mark.parametrize("script", [True, False])
def test_the_action_of_the_app_gets_the_fields_and_a_refusal_is_at_its_field(script):
    if script:
        _app, asgi, _ = boot(Contact)
        ada, _ = visit(asgi)
        refused = browser_post(asgi, ada, "contact.save", typed={"city": "Rome", "note": "Hi", "size": "l"})
        html = refused.json()["ops"][0]["html"]
        assert browser_post(asgi, ada, "contact.save", typed={"note": "Hi"}).status_code == 200
        page = visit(asgi, ada)[1]
    else:
        client = without_script(Contact)
        refused = send_form(client, client.get("/").text, "contact.save", city="Rome", note="Hi", size="l")
        html = refused.text
        send_form(client, html, "contact.save", city="Oslo", note="Hi")
        page = client.get("/").text
    assert refused.status_code == 422 and "Only Oslo" in html and 'value="Rome"' in html and "zz-pin" not in html
    assert re.findall(r"<option[^>]*selected[^>]*>([^<]*)", html) == ["Large"]
    assert "saved=Oslo Hi" in page
