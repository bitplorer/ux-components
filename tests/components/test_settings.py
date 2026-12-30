from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.settings import Settings
from ux_compose import App


def _change(app, component):
    app.dispatch(f"{component.id}.choose", setting="motion", key="off")


def test_inputs():
    given = {"start": lambda x: {"start": [("size", "large")]}}
    motion = ("motion", "Motion", (("on", "On"), ("off", "Off")))
    check_inputs(Settings, _change, items=lambda x: {"items": [("size", x, (("normal", "Normal"),)), motion]}, **given)
    check_inputs(Settings, _change, items=lambda x: {"items": [("size", "Size", (("normal", x),)), motion]}, **given)
    page = page_of(Settings)
    assert page.count('role="radiogroup"') == page.count(" checked") == 2 and "settings.reset" not in page
    assert 'aria-disabled="true"' in page.split('id="settings-reset"')[0].rsplit("<button")[-1]  # still there


def test_each_setting_is_kept_and_the_reset_goes_back():
    got = []
    app = App.boot("settings", strict_caps=False)
    settings = Settings(
        start=[("size", "large")],
        on_change=lambda setting, key: got.append((setting, key)),
        on_reset=lambda: got.append("reset"),
    )
    app.add(settings)
    app.dispatch("settings.reset")  # nothing to do
    _change(app, settings)
    app.dispatch("settings.choose", setting="motion", key="large")  # of the other setting
    app.dispatch("settings.choose", setting="zz", key="on")
    assert (settings.chosen("size"), settings.chosen("motion")) == ("large", "off")
    app.dispatch("settings.reset")
    app.dispatch("settings.reset")
    assert (settings.chosen("size"), settings.chosen("motion")) == ("large", "on")
    assert got == [("motion", "off"), "reset"]
    _change(app, settings)
    app.dispatch("settings.choose", setting="motion", key="on")  # back by hand: nothing to reset
    app.dispatch("settings.reset")
    assert got.count("reset") == 1 and "settings.reset" not in settings.__render__()


def test_two_settings_in_two_requests():
    _app, asgi, _ = boot(Settings())
    ann, _html = visit(asgi)
    browser_post(asgi, ann, "settings.choose", {"setting": "size"}, {"key": "large"})
    browser_post(asgi, ann, "settings.choose", {"setting": "motion"}, {"key": "off"})
    checked = [tag.split(">")[0] for tag in visit(asgi, ann)[1].split("<input") if " checked" in tag.split(">")[0]]
    assert ['value="large"' in checked[0], 'value="off"' in checked[1]] == [True, True]
