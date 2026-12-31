from shown import SHOWN
from ux_compose import Component, a, div


class Name(Component):
    id = "show"

    def render(self, name: str = ""):
        what = SHOWN.get(name) or a("All components", href="/", className="underline")
        return div(what, id=self.id, className="p-6 text-ink")
