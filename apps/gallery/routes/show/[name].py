from shown import SHOWN
from ux_compose import Component, a, bind, button, div


class Name(Component):
    id = "show"

    def render(self, name: str = ""):
        what = SHOWN.get(name) or a("All components", href="/", className="underline")
        look = "min-h-11 cursor-pointer rounded-full border border-line bg-surface px-5 text-sm font-medium hover:bg-soft"
        # MotionBox has no buttons of its own.
        changes = [
            button(text, type="button", className=look, **bind(SHOWN[name].show, key=key))
            for key, text in (("two", "Two"), ("one", "One"))
            if name == "motionbox"
        ]
        return div(
            div(*changes, className="mb-4 flex gap-2") if changes else "", what, id=self.id, className="p-6 text-ink"
        )
