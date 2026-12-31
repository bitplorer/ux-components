from shown import NAMES, find, late, messages, numbers, orders, remove, taking, theme
from ux_compose import Component, a, bind, button, div, h1, h2, li, ul


class Index(Component):
    id = "index"

    def render(self):
        quiet = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-line bg-surface px-5 text-sm "
            "font-medium text-ink hover:bg-soft"
        )
        return div(
            h1("Orders", className="m-0 text-3xl font-semibold"),
            late,
            numbers,
            div(
                find,
                button("Remove order 1043", type="button", id="remove-open", className=quiet, **bind(remove.ask, id="1043")),
                button("Print labels", type="button", className=quiet,
                       **bind(messages.push, message="The printer is out of paper. Fill it, then print again.", kind="error")),
                className="flex flex-wrap gap-3",
            ),
            taking,
            orders,
            theme,
            h2("All components", className="m-0 text-xl font-semibold"),
            ul(
                *(li(a(name, href=f"/show/{name}", className="inline-flex min-h-11 items-center underline")) for name in NAMES),
                className="m-0 grid list-none grid-cols-2 gap-x-6 p-0 text-sm sm:grid-cols-4",
            ),
            messages,
            remove,
            id=self.id,
            className="mx-auto flex max-w-3xl flex-col gap-8 px-5 py-10 text-ink",
        )
