from datetime import date
from decimal import Decimal

from ux_components.command import Command
from ux_components.dialog import Dialog
from ux_components.switch import Switch
from ux_components.table import Table
from ux_components.toast import Toast

BUTTON = "inline-flex min-h-11 cursor-pointer items-center rounded-full px-5 text-sm font-medium transition-colors duration-quick"

find = Command(
    id="find", trigger="Commands", title="What do you want to do?", placeholder="Type a command",
    items=(("new", "New order", "Phone or counter"), ("print", "Print labels", "Today"), ("close", "Close the day", "After 18:00"),
           ("mail", "Write to a customer", "By order number")),
    on_run=lambda key: "Done",
)
remove = Dialog(
    id="remove", trigger="", alert=True, title=lambda id: f"Remove order {id}?",
    body="The customer gets no message. You cannot bring it back.", confirm_label="Remove order", close_label="Keep it",
    on_confirm=lambda id: f"Order {id} removed",
)
taking = Switch(
    id="taking", label="Take new orders", value=True,
    hint=lambda on: "Customers can order for tomorrow." if on else "The shop shows that you are closed.",
)
orders = Table(
    id="orders", label="Orders", select_label="Select order", selected_label="selected",
    columns=(("no", "Order"), ("who", "Customer"), ("day", "Pick-up", lambda day: f"{day:%a %d %b}"),
             ("sum", "Total", lambda total: f"{total:,.2f} \u20ac")),
    rows=(("1041", ("1041", "Lena Brandt", date(2027, 1, 4), Decimal("38.50"))),
          ("1042", ("1042", "Yusuf Aydin", date(2027, 1, 5), Decimal("12.00"))),
          ("1043", ("1043", "Caf\u00e9 Nord", date(2027, 1, 5), Decimal("214.80"))),
          ("1044", ("1044", "Mira Olsen", date(2027, 1, 7), Decimal("56.20")))),
    on_archive=lambda keys: f"{len(keys)} archived",
)
messages = Toast(id="messages", label="Messages")
