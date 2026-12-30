"""Take ``class_<part>`` and ``classes`` out of the component tests: a part has no input any more."""
import ast
import re
import sys
from pathlib import Path

for file in sorted(Path(sys.argv[1], "tests", "components").glob("test_*.py")):
    raw = file.read_bytes().decode()
    text = raw.replace("\r\n", "\n")
    lines = text.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    at = lambda line, col: starts[line - 1] + len(lines[line - 1].encode()[:col].decode())
    gone = []
    for node in ast.walk(ast.parse(text)):
        for part in getattr(node, "keywords", []):
            if (part.arg or "").startswith("class_") and part.arg != "class_name":
                gone.append(part)
        for part in getattr(node, "elts", []):
            if isinstance(part, ast.Constant) and str(part.value).startswith("class_") and part.value != "class_name":
                gone.append(part)
    for part in sorted(gone, key=lambda part: at(part.lineno, part.col_offset), reverse=True):
        a, b = at(part.lineno, part.col_offset), at(part.end_lineno, part.end_col_offset)
        after = re.match(r",[ \n]*", text[b:])
        if after:
            text = text[:a] + text[b + after.end():]
        else:
            text = text[:a].rstrip().removesuffix(",") + text[b:]
    if gone:
        ast.parse(text)
        file.write_bytes((text.replace("\n", "\r\n") if "\r\n" in raw else text).encode())
        print(file.stem, len(gone))