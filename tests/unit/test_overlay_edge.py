"""OverlayEdge is the shared overlay primitive. Widgets adopt it."""
from __future__ import annotations

from ux_components.overlay import EDGE_SLIDE, HANDLE_SWIPE, OverlayEdge, overlay


def test_ids_are_stable_and_kind_sets_edge():
    modal = overlay("dialog", kind="modal")
    sheet = overlay("sheet", kind="sheet")
    action = overlay("actionsheet", kind="action")
    assert modal.panel_id == "dialog-panel"
    assert modal.dismiss_id == "dialog-dismiss"
    assert modal.edge == "center"
    assert sheet.edge == "right"
    assert action.edge == "bottom"


def test_swipe_lives_on_dismiss_not_a_root_token():
    sheet = OverlayEdge(kind="sheet", edge="right", root_id="sheet")
    grammar = sheet.swipe_on_dismiss()
    assert "swipe" in grammar
    assert "click" in grammar
    assert not grammar.startswith("swipe.")


def test_handle_grammar_adds_vertical_on_bottom():
    action = overlay("actionsheet", kind="action")
    handle = action.swipe_on_handle()
    assert "swipe.vertical" in handle
    assert "threshold:48" in handle
    assert handle.startswith("click")
    assert action.swipe_on_dismiss() == "click swipe.down"


def test_shipped_slide_distances():
    assert EDGE_SLIDE["right"] == {"x": 28.0}
    assert EDGE_SLIDE["left"] == {"x": -28.0}
    assert EDGE_SLIDE["bottom"] == {"x": 0.0, "y": 32.0}
    assert EDGE_SLIDE["top"] == {"x": 0.0, "y": -32.0}
    assert "swipe.vertical" in HANDLE_SWIPE["bottom"]


def test_a_panel_comes_from_its_edge_and_nothing_moves_with_reduced_motion():
    middle, side = str(overlay("dialog").open_plan()), str(overlay("sheet").open_plan())
    assert "#dialog-panel" in middle and "#sheet-panel" in side and "28" in side and "28" not in middle
    assert all('"reduced":"skip"' in str(plan) for plan in (middle, side, overlay("dialog").close_plan()))


def test_dialog_sheet_actionsheet_take_chrome_from_primitive():
    from ux_components.actionsheet import ActionSheet
    from ux_components.dialog import Dialog
    from ux_components.sheet import Sheet

    dialog = Dialog()
    sheet = Sheet()
    action = ActionSheet()
    assert dialog._chrome() == overlay(dialog.id, kind="dialog")
    assert sheet._chrome() == overlay(sheet.id, kind="sheet")
    assert action._chrome() == overlay(action.id, kind="actionsheet")
    assert dialog._chrome().swipe_on_dismiss() == "click swipe.down"
    assert sheet._chrome().swipe_on_dismiss() == "click swipe.right"
    assert action._chrome().swipe_on_handle() == (
        "click swipe.down swipe.vertical threshold:48"
    )
