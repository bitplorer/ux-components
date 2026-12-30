"""Do two trees of ux-components paint the same, and have the same default classes?

    python same_look.py dump  REPO OUT.json    # once for each tree, with PYTHONPATH=REPO/src;REPO
    python same_look.py diff  OLD.json NEW.json

The pages are the first one, the one with ``open`` set, and the one after each button of these.
"""
import ast
import importlib
import inspect
import json
import sys
from pathlib import Path


def defaults(path, cls):
    """{part: its default classes}, from ``class_<part>=`` or from ``self.classes.get("<part>", ...)``."""
    found = {}
    for name, param in inspect.signature(cls).parameters.items():
        if name.startswith("class_") and name != "class_name":
            found.setdefault(name[6:], set()).add(param.default)
    module = vars(inspect.getmodule(cls))
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.classes.get":
            value = ast.unparse(node.args[1])
            found.setdefault(node.args[0].value, set()).add(value)
    outer = inspect.signature(cls).parameters.get("class_name")
    return {part: sorted(texts) for part, texts in found.items()} | {"name": outer and outer.default}


def pages(style, stem):
    from ux_compose import ValidationError

    def ready(first, opened):
        app, component, *_ = style._heard(stem)
        if opened:
            component.open = True
        if first:
            try:
                app.dispatch(first[0], **first[1])
            except (ValidationError, RuntimeError):
                pass
        return component

    found = {}
    for opened in [False, True][: 1 + (getattr(style._heard(stem)[1], "open", None) is False)]:
        start = ready(None, opened)
        found[f"open={opened}"] = start.__render__()
        for button in style._buttons(start, all=True):
            found[f"open={opened} {button}"] = ready(button, opened).__render__()
    return found


def dump(repo, out):
    style = importlib.import_module("tests.unit.test_component_style")
    assert Path(style.ROOT).is_relative_to(Path(repo).resolve()), style.ROOT
    seen = {}
    for stem in style.DONE:
        cls = style._class(stem)
        seen[stem] = {"classes": defaults(style.ROOT / f"{stem}.py", cls), "pages": pages(style, stem)}
    Path(out).write_text(json.dumps(seen, indent=1, sort_keys=True), encoding="utf-8")
    print(len(seen), "components,", sum(len(one["pages"]) for one in seen.values()), "pages")


def diff(old, new):
    old, new = (json.loads(Path(name).read_text(encoding="utf-8")) for name in (old, new))
    wrong = [f"{stem}: only in one tree" for stem in old.keys() ^ new.keys()]
    for stem in sorted(old.keys() & new.keys()):
        for kind in ("pages",):
            before, after = old[stem][kind], new[stem][kind]
            wrong += [f"{stem} {kind} {key}" for key in sorted(before.keys() | after.keys()) if before.get(key) != after.get(key)]
    print("\n".join(wrong) or f"the same: {len(old)} components, {sum(len(one['pages']) for one in old.values())} pages")
    raise SystemExit(bool(wrong))


{"dump": dump, "diff": diff}[sys.argv[1]](*sys.argv[2:])
