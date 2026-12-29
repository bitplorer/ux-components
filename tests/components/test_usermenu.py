from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_intent, browser_post, next_cookie, post, visit
from ux_components.usermenu import UserMenu
from ux_compose import Component, action, bind, button, current_user, div, sign_in


def _open(app, component):
    app.dispatch(f"{component.id}.toggle")


def test_inputs():
    check_inputs(UserMenu, _open, items=lambda x: {"items": [("/one", x)]}, class_email=lambda x: {"class_email": x, "email": "a"})
    page = page_of(UserMenu, _open, name=lambda: "Ada", email=lambda: "ada@example.test", items=[("/me", "Profile")])
    assert "Ada" in page and "ada@example.test" in page and 'href="/me"' in page


ran = []
menu = UserMenu(name=lambda: f"user {current_user()}", on_sign_out=lambda: ran.append(current_user()))


class Desk(Component):
    id = "desk"

    def render(self):
        return div(button("Enter", type="button", **bind(self.enter)), menu, id=self.id)

    @action
    def enter(self):
        return sign_in(7)


def test_the_button_signs_out_of_the_whole_app():
    app, asgi, _ = boot(Desk)
    app.add(menu)
    cookie, page = visit(asgi)
    assert "user None" in page
    cookie = next_cookie(cookie, browser_post(asgi, cookie, "desk.enter"))
    assert "user 7" in visit(asgi, cookie)[1]
    assert browser_post(asgi, cookie, "usermenu.toggle").status_code == 200
    old_page = browser_intent(visit(asgi, cookie)[1], "usermenu.sign_out")
    browser_post(asgi, cookie, "usermenu.toggle")
    assert "look again" in post(asgi, cookie, old_page).text and ran == []
    browser_post(asgi, cookie, "usermenu.toggle")
    out = browser_post(asgi, cookie, "usermenu.sign_out")
    assert out.json()["ops"] == [{"op": "reload"}] and ran == [7]
    assert "user None" in visit(asgi, next_cookie(cookie, out))[1]
