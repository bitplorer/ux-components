import re

import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, send_form, visit, without_script
from ux_components.formlayout import FormLayout
from ux_compose import Component, MorphState, ValidationError, action, div


class Contact(Component):
    id = "contact"
    saved = MorphState("")

    def render(self):
        fields = (("city", "City", "text"), ("note", "Note", "textarea"), ("news", "News", "checkbox"), ("pin", "Pin", "password"))
        return div(
            f"saved={self.saved}",
            FormLayout(fields, submit=self.save, values={"city": "Oslo", "news": True, "pin": "zz-pin"}),
            id=self.id,
        )

    @action
    def save(self, city: str = "", note: str = "", news: str = "", pin: str = ""):
        if city != "Oslo":
            raise ValidationError("Check the form", fields={"city": "Only Oslo"})
        self.saved = f"{city} {note} {news}"


def test_inputs():
    check_inputs(
        FormLayout,
        fields=lambda x: {"fields": [("one", x, "text")]},
        submit=None,
        values=lambda x: {"values": {"name": "Ada"}},
        class_check=lambda x: {"fields": [("one", "One", "checkbox")], "class_check": x},
        class_box=lambda x: {"fields": [("one", "One", "checkbox")], "class_box": x},
    )


def test_without_an_action_the_button_is_disabled():
    assert " disabled" in re.search(r"<button[^>]*>", page_of(FormLayout))[0]


def test_a_field_has_its_label_and_a_box_is_checked_only_when_it_is_true():
    page = page_of(FormLayout, fields=(("a", "A", "checkbox"), ("b", "B", "checkbox")), values={"a": True, "b": False})
    assert page.count(" checked") == 1
    assert 'for="formlayout-field-a"' in page and 'id="formlayout-field-a"' in page


@pytest.mark.parametrize("type", ["text", "password", "textarea"])
def test_a_field_can_tell_the_browser_what_it_is_for(type):
    page = page_of(FormLayout, fields=(("a", "A", type, "street-address"), ("b", "B", type)))
    assert page.count(" autocomplete=") == 1 and 'autocomplete="street-address"' in page


def test_a_card_number_does_not_come_back_with_a_refusal():
    class Paying(Component):
        id = "paying"

        def render(self):
            fields = (("number", "Card number", "text", "cc-number"), ("city", "City", "text"))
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
    assert "zz-pin" not in page_of(FormLayout, fields=(("pin", "Pin", type),), values={"pin": "zz-pin"})


@pytest.mark.parametrize("script", [True, False])
def test_the_action_of_the_app_gets_the_fields_and_a_refusal_is_at_its_field(script):
    if script:
        _app, asgi, _ = boot(Contact)
        ada, _ = visit(asgi)
        refused = browser_post(asgi, ada, "contact.save", typed={"city": "Rome", "note": "Hi"})
        html = refused.json()["ops"][0]["html"]
        assert browser_post(asgi, ada, "contact.save", typed={"note": "Hi"}).status_code == 200
        page = visit(asgi, ada)[1]
    else:
        client = without_script(Contact)
        refused = send_form(client, client.get("/").text, "contact.save", city="Rome", note="Hi")
        html = refused.text
        send_form(client, html, "contact.save", city="Oslo", note="Hi")
        page = client.get("/").text
    assert refused.status_code == 422 and "Only Oslo" in html and 'value="Rome"' in html and "zz-pin" not in html
    assert "saved=Oslo Hi" in page
