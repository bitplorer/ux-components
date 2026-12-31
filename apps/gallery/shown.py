"""What the gallery shows: each component as it is without inputs, and the desk of a small shop."""
import importlib
from datetime import date
from decimal import Decimal
from pathlib import Path

import ux_components
from ux_components.alert import Alert
from ux_components.command import Command
from ux_components.dialog import Dialog
from ux_components.fileupload import FileUpload
from ux_components.stats import Stats
from ux_components.switch import Switch
from ux_components.table import Table
from ux_components.themeswitch import ThemeSwitch
from ux_components.toast import Toast
from ux_compose import Component

NO_COMPONENT = {"__init__", "_ports", "catalog", "overlay", "radios", "months"}
# shortcut: the older components have no colors by name. This goes when they go.
OLD = set((Path(__file__).parents[2] / "tests" / "to_convert.txt").read_text(encoding="utf-8").split("\n"))


def _component(name: str) -> Component:
    module = importlib.import_module(f"ux_components.{name}")
    (cls,) = [
        cls for cls in vars(module).values()
        if isinstance(cls, type) and issubclass(cls, Component) and cls.__module__ == module.__name__
    ]
    return cls()


NAMES = sorted(path.stem for path in Path(ux_components.__file__).parent.glob("*.py") if path.stem not in NO_COMPONENT | OLD)
SHOWN = {name: _component(name) for name in NAMES} | {"fileupload": FileUpload(can_upload=lambda: True)}  # nobody signs in here

theme = ThemeSwitch(id="theme")
find = Command(
    id="find", trigger="Commands", title="What do you want to do?", placeholder="Type a command",
    items=(("new", "New order", "Phone or counter"), ("print", "Print labels", "Today"), ("close", "Close the day", "After 18:00")),
    on_run=lambda key: "Done",
)
remove = Dialog(
    id="remove", trigger="", alert=True, title=lambda id: f"Remove order {id}?",
    body="The customer gets no message. You cannot bring it back.", confirm_label="Remove order", close_label="Keep it",
    on_confirm=lambda id: f"Order {id} removed",
)
late = Alert(id="late", title="Two orders are late", body="They were due at 12:00. Call the customers.", dismiss_label="Close")
numbers = Stats(id="numbers", items=(("Orders today", "18"), ("To pack", "5"), ("Taken", "\u20ac 642.30")))
taking = Switch(
    id="taking", label="Take new orders", value=True,
    hint=lambda on: "Customers can order for tomorrow." if on else "The shop shows that you are closed.",
)
orders = Table(
    id="orders", label="Orders", select_label="Select order", selected_label="selected",
    columns=(("no", "Order"), ("who", "Customer"), ("day", "Pick-up", lambda day: f"{day:%a %d %b}"),
             ("sum", "Total", lambda total: f"\u20ac {total:,.2f}")),
    rows=(("1041", ("1041", "Lena Brandt", date(2027, 1, 4), Decimal("38.50"))),
          ("1042", ("1042", "Yusuf Aydin", date(2027, 1, 5), Decimal("12.00"))),
          ("1043", ("1043", "Caf\u00e9 Nord", date(2027, 1, 5), Decimal("214.80"))),
          ("1044", ("1044", "Mira Olsen", date(2027, 1, 7), Decimal("56.20")))),
    on_archive=lambda keys: f"{len(keys)} archived",
)
messages = Toast(id="messages", label="Messages")
DESK = (theme, find, remove, late, numbers, taking, orders, messages)
