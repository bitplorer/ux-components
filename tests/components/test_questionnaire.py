import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, page_controls, visit
from ux_behavior import AuthorityError
from ux_components.questionnaire import Questionnaire
from ux_compose import App, ValidationError


def test_inputs():
    check_inputs(
        Questionnaire,
        items=lambda x: {"items": [("one", x, [("a", "A")])]},
        sent=None,
        class_sent=None,
    )
    assert "zz-answer" in page_of(Questionnaire, items=[("one", "One", [("a", "zz-answer")])])
    app, mine = _asked(sent="<i>Bye</i>", class_sent="zz-sent", on_submit=lambda answers: None)
    app.dispatch("questionnaire.submit", shown="{}")
    assert "&lt;i&gt;Bye" in mine.__render__() and "zz-sent" in mine.__render__()


def _asked(**inputs):
    app = App.boot("questionnaire", strict_caps=False)
    mine = Questionnaire(**inputs)
    app.add(mine)
    return app, mine


def test_each_question_is_a_group_of_its_own():
    page = page_of(Questionnaire)
    assert page.count("<fieldset") == page.count("<legend") == page.count("<form") == 2
    assert 'id="questionnaire-first-a"' in page and 'id="questionnaire-second-a"' in page


def test_a_visitor_answers_and_sends_once(tmp_path, monkeypatch):
    monkeypatch.setenv("UXCOMPOSE_STATE_STORE", str(tmp_path / "state.sqlite"))
    got = []
    _app, asgi, _ = boot(Questionnaire(on_submit=lambda answers: got.append(answers) or "Got it"))
    ada, _ = visit(asgi)
    # The first radio of a question is checked: page_controls gives what a click on it sends.
    for question in ("first", "second"):
        assert browser_post(asgi, ada, "questionnaire.choose", {"question": question}).json()["ok"]
    assert visit(asgi, ada)[1].count(" checked") == 2 and " checked" not in visit(asgi)[1]
    assert "Got it" in browser_post(asgi, ada, "questionnaire.submit").text
    assert got == [{"first": "a", "second": "a"}]
    page = visit(asgi, ada)[1]
    assert "Thank you" in page and page_controls(page) == []


def test_an_old_page_sends_only_the_answers_that_it_showed():
    got = []
    app, mine = _asked(on_submit=got.append)
    app.dispatch("questionnaire.choose", question="first", key="b")
    assert "This has changed" in str(app.dispatch("questionnaire.submit", shown="{}")) and got == []
    app.dispatch("questionnaire.submit", shown="{'first': 'b'}")
    app.dispatch("questionnaire.choose", question="first", key="a")
    app.dispatch("questionnaire.submit", shown="{'first': 'a'}")
    assert got == [{"first": "b"}] and dict(mine.answers) == {"first": "b"}


@pytest.mark.parametrize("given", [{"question": "zz", "key": "a"}, {"question": "first", "key": "zz"}])
def test_an_unknown_answer_is_not_kept(given):
    app, mine = _asked()
    assert "#questionnaire" in str(app.dispatch("questionnaire.choose", **given)) and mine.answers == ()


def test_if_the_app_refuses_the_answers_stay():
    def on_submit(answers):
        raise ValidationError("Answer all questions")

    app, mine = _asked(on_submit=on_submit)
    app.dispatch("questionnaire.choose", question="first", key="b")
    with pytest.raises(ValidationError, match="Answer all"):
        app.dispatch("questionnaire.submit", shown="{'first': 'b'}")
    assert not mine.done and dict(mine.answers) == {"first": "b"}


def test_without_on_submit_nothing_looks_sent():
    app, mine = _asked()
    assert "nothing was done" in str(app.dispatch("questionnaire.submit", shown="{}")) and not mine.done


def test_submit_needs_its_right():
    app = App.boot("questionnaire", strict_caps=True)
    app.add(Questionnaire)
    with pytest.raises(AuthorityError):
        app.dispatch("questionnaire.submit")
