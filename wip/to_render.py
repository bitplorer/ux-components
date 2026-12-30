"""The inputs of a component from its ``__init__`` to its ``render``.

    python to_render.py FILE...     # changes a file, or says why a person has to do it

Then: same_pages.py (the HTML byte for byte), the tests, and a look at the diff.
"""
import ast
import re
import sys
from pathlib import Path


class ByHand(Exception):
    pass


def convert(text):
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))

    def at(line, col):  # ast counts bytes in a line
        return starts[line - 1] + len(lines[line - 1].encode()[:col].decode())

    def span(node):
        return at(node.lineno, node.col_offset), at(node.end_lineno, node.end_col_offset)

    def src(node):
        a, b = span(node)
        return text[a:b]

    classes = [c for c in tree.body if isinstance(c, ast.ClassDef)
               and any(isinstance(m, ast.FunctionDef) and m.name == "__init__" for m in c.body)]
    if len(classes) != 1:
        raise ByHand(f"{len(classes)} classes with __init__")
    cls = classes[0]
    methods = {m.name: m for m in cls.body if isinstance(m, ast.FunctionDef)}
    init, render = methods["__init__"], methods.get("render")
    if render is None or len(render.args.args) != 1 or render.args.kwonlyargs or ast.get_docstring(render):
        raise ByHand("render has parameters or a docstring")

    a = init.args
    pairs = list(zip(a.args[1:], [None] * (len(a.args) - 1 - len(a.defaults)) + a.defaults)) + list(zip(a.kwonlyargs, a.kw_defaults))
    states = {s.targets[0].id: s.value for s in cls.body if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name)
              and isinstance(s.value, ast.Call) and getattr(s.value.func, "id", "") in ("MorphState", "RefState")}
    consts = {s.targets[0].id: s.value for s in tree.body if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name)
              and isinstance(s.value, ast.Constant | ast.JoinedStr) and s.targets[0].id.strip("_").isupper()}

    edits, inputs, parts, empty, given, notes = [], [], {}, set(), {arg.arg for arg, _ in pairs}, []
    for arg, default in pairs:
        name = arg.arg
        if name in ("id", "classes", "class_name"):
            continue
        if name.startswith("class_"):
            parts[name] = default
        elif name in states:
            start = states[name]
            if default is None:
                raise ByHand(f"{name}: a start value without a default")
            if start.args and ast.dump(start.args[0]) != ast.dump(default):
                edits.append((*span(start.args[0]), src(default)))
            notes.append(name)
        else:
            inputs.append((arg, default))
    outer = dict((arg.arg, default) for arg, default in pairs).get("class_name")

    # The body may only store.
    doc = ""
    for s in init.body:
        said = ast.unparse(s)
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant):
            doc = src(s)
        elif said == "super().__init__(id=id)" or said == "self.classes = known_parts(classes, Part)":
            pass
        elif (stored := re.fullmatch(r"self\.(\w+) = (\w+)( or \{\})?", said)) and stored[1] == stored[2] and stored[1] in given:
            if stored[3]:
                empty.add(stored[1])
        else:
            raise ByHand(f"__init__ does more: {said}")

    names = {arg.arg for arg, _ in inputs} | {"class_name"}
    bound = {n.id for n in ast.walk(render) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    bound |= {n.arg for n in ast.walk(render) if isinstance(n, ast.arg) and n.arg != "self"}
    called = {n.id for n in ast.walk(render) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - bound
    if hidden := called & names:
        raise ByHand(f"render uses the global {', '.join(sorted(hidden))}, which its input would hide: import it as {min(hidden)}_")
    keep = bound & names  # these stay ``self.<name>``, as render has a variable of this name

    uses = {}
    for node in ast.walk(cls):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.classes.get":
            part, default = node.args
            key = ast.unparse(default)
            uses.setdefault(key, []).append(1)
            if isinstance(default, ast.Name) and default.id in consts:
                look = src(consts[default.id])
                a_, b_ = span(consts[default.id])
                before = text[:a_].rstrip()
                look = "(" + text[a_:b_] + ")" if before.endswith("(") else look
            elif names_in := {n.id for n in ast.walk(default) if isinstance(n, ast.Name) and n.id in consts}:
                look = src(default)
                notes.append(f"look at {', '.join(sorted(names_in))}")
            else:
                look = src(default)
            edits.append((*span(node), look))
    everywhere = {id(n): n for n in ast.walk(cls)}
    inside = {id(n) for n in ast.walk(render)}
    count = {}
    for node in everywhere.values():
        if id(node) in {id(x) for x in ast.walk(init)}:
            continue
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self":
            name = node.attr
            if name in parts:
                count[name] = count.get(name, 0) + 1
                edits.append((*span(node), src(parts[name]) if "\n" not in src(parts[name]) else "(" + src(parts[name]) + ")"))
            elif name == "class_name":
                if id(node) not in inside:
                    raise ByHand("class_name outside render")
                default = src(outer)
                default = f"({default})" if "\n" in default else default
                new = "class_name" if default == '""' else f"class_name or {default}"
                alone = any(isinstance(n, ast.keyword) and n.value is node for n in ast.walk(render))
                edits.append((*span(node), new if alone or default == '""' else f"({new})"))
            elif name in names and id(node) in inside and name not in keep:
                edits.append((*span(node), f"({name} or {{}})" if name in empty else name))
            elif name in empty:
                edits.append((*span(node), f"(self.{name} or {{}})"))
    for name, times in count.items():
        if times > 1:
            notes.append(f"{name} stands at {times} tags now")

    # The signature.
    def param(arg, default):
        note = f": {src(arg.annotation)}" if arg.annotation else ""
        return f"        {arg.arg}{note}" + (f" = {src(default)}" if default is not None else "") + ",\n"

    tail = [p for p in inputs if p[0].arg == "attrs"]
    head = "    def render(\n        self,\n" + "".join(param(*p) for p in inputs if p[0].arg != "attrs")
    for name in given & {*states}:
        doc = doc.replace(f"``{name}``:", f"``{cls.name}({name}=...)``:")
    head += '        class_name: str = "",\n' + "".join(param(*p) for p in tail) + "    ):\n"
    first = render.body[0]
    edits.append((at(render.lineno, 0), at(first.lineno, 0), head + (f"        {doc}\n" if doc else "")))
    blank = at(init.end_lineno + 1, 0)
    while text[blank:].startswith("\n"):
        blank += 1
    edits.append((at(init.lineno, 0), blank, ""))

    # Two edits in one place: the outer one has the text of the inner one, so it has to be done by hand.
    edits = [e for e in edits if not (at(init.lineno, 0) < e[0] < blank)]
    edits.sort()
    for one, two in zip(edits, edits[1:]):
        if two[0] < one[1]:
            raise ByHand(f"edits overlap at {text[two[0]:two[0] + 40]!r}")
    for a_, b_, new in reversed(edits):
        text = text[:a_] + new + text[b_:]
    return clean(text), notes


def clean(text):
    """Drop what nobody uses any more: constants, ``Part``, imports. And ``render`` first, right after the states."""
    while True:
        tree = ast.parse(text)
        lines = text.splitlines(keepends=True)
        loads = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        loads |= {n.value.id for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
        gone = [s for s in tree.body if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name)
                and s.targets[0].id not in loads and (s.targets[0].id == "Part" or s.targets[0].id.strip("_").isupper())]
        if not gone:
            break
        s = gone[0]
        text = "".join(lines[: s.lineno - 1] + lines[s.end_lineno:])
    for s in reversed([s for s in tree.body if isinstance(s, ast.ImportFrom)]):
        used = [n for n in s.names if (n.asname or n.name) in loads]
        if used == s.names:
            continue
        lines = text.splitlines(keepends=True)
        one = f"from {s.module} import " + ", ".join(ast.unparse(n) for n in used) + "\n"
        if len(one) > 121:
            one = f"from {s.module} import (\n" + "".join(f"    {ast.unparse(n)},\n" for n in used) + ")\n"
        text = "".join(lines[: s.lineno - 1] + ([one] if used else []) + lines[s.end_lineno:])
    # render before the helpers
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    for cls in [c for c in tree.body if isinstance(c, ast.ClassDef)]:
        funcs = [m for m in cls.body if isinstance(m, ast.FunctionDef)]
        render = next((m for m in funcs if m.name == "render"), None)
        if render and render.args.args[1:] and funcs[0] is not render:
            def top(m):
                return (m.decorator_list[0].lineno if m.decorator_list else m.lineno) - 1
            a, b, c = top(funcs[0]), top(render), render.end_lineno
            block = lines[b:c]
            lines = lines[:a] + block + ["\n"] + lines[a:b] + lines[c:]
            text = "".join(lines)
            text = re.sub(r"\n{3,}(?=    )", "\n\n", text)
            break
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.rstrip("\n") + "\n"


def wrap(text, old):
    """A long class string becomes several, in brackets. A long line of a docstring becomes two."""
    lines = text.split("\n")
    docs = [n.body[0].value for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef | ast.Module) and ast.get_docstring(n)]
    for n in sorted({n for doc in docs for n in range(doc.lineno - 1, doc.end_lineno)}, reverse=True):
        if len(lines[n]) > 120 and lines[n] not in old:
            cut = lines[n].rindex(" ", 0, 121)
            deep = lines[n][: len(lines[n]) - len(lines[n].lstrip())]
            lines[n:n + 1] = [lines[n][:cut], deep + lines[n][cut + 1:]]
    text = "\n".join(lines)
    while True:
        lines = text.split("\n")
        long = {n for n, line in enumerate(lines, 1) if len(line) > 120 and line not in old}
        texts = [n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                 and long & {*range(n.lineno, n.end_lineno + 1)} and len(n.value) > 40 and "\n" not in n.value]
        texts = [n for n in texts if lines[n.lineno - 1].encode()[n.col_offset:n.col_offset + 1] == b'"'
                 and (n.lineno == n.end_lineno or not lines[n.lineno - 1][: n.col_offset].strip())
                 and "\\" not in "".join(lines[n.lineno - 1:n.end_lineno])]
        if not texts:
            return text
        node = max(texts, key=lambda n: len(n.value))
        before = lines[node.lineno - 1].encode()[: node.col_offset].decode()
        after = lines[node.end_lineno - 1].encode()[node.end_col_offset:].decode()
        bare = before.strip()  # else it stands in brackets already
        deep = " " * (len(before) - len(before.lstrip()) + 4) if bare else before
        rows, row = [], ""
        width = 118 if len(deep) + len(node.value) + 2 > 118 else 40 + len(node.value) // 2  # two rows, or ruff joins it again
        for word in re.findall(r"\S+\s*", node.value):
            if row and len(deep) + len(row) + len(word) + 2 > width:
                rows.append(row)
                row = ""
            row += word
        if not rows:  # the string is short enough, the rest of the line is long
            return text
        rows.append(row)
        new = f"\n{deep}".join(f'"{r}"' for r in rows)
        lines[node.lineno - 1:node.end_lineno] = [f"{before}(\n{deep}{new}\n{deep[4:]}){after}" if bare else before + new + after]
        text = "\n".join(lines)


def main(files):
    done = 0
    if files[0] == "--tidy":  # one short string needs no brackets
        for file in map(Path, files[1:]):
            text = file.read_text(encoding="utf-8")
            file.write_text(re.sub(r'(className=|\bor )\(("[^"\n]*")\)', r"\1\2", text), encoding="utf-8", newline="")
        return
    if files[0] == "--wrap":
        for file in map(Path, files[1:]):
            file.write_text(wrap(file.read_text(encoding="utf-8"), ""), encoding="utf-8", newline="")
        return
    for name in files:
        file = Path(name)
        raw = file.read_bytes().decode()
        text = raw.replace("\r\n", "\n")
        if "def __init__(" not in text:
            continue
        try:
            new, notes = convert(text)
            new = wrap(new, text)
            ast.parse(new)
        except ByHand as why:
            print(f"BY HAND {file.stem}: {why}")
            continue
        long = [n for n, line in enumerate(new.split("\n"), 1) if len(line) > 120 and line not in text]
        if long:
            notes.append(f"too long: {long}")
        file.write_bytes((new.replace("\n", "\r\n") if "\r\n" in raw else new).encode())
        done += 1
        print(f"done {file.stem}" + (f": {'; '.join(notes)}" if notes else ""))
    print(done, "converted")


if __name__ == "__main__":
    main(sys.argv[1:])