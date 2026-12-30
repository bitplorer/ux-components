"""A word or two that the wrapping left alone on a docstring line go to the front of the next line, and so on."""
import ast
import sys
from pathlib import Path

for file in map(Path, sys.argv[1:]):
    lines = file.read_text(encoding="utf-8").split("\n")
    docs = [n.body[0].value for n in ast.walk(ast.parse("\n".join(lines))) if isinstance(n, ast.FunctionDef) and ast.get_docstring(n)]
    moved = 0
    for doc in sorted(docs, key=lambda doc: -doc.lineno):
        n, last = doc.lineno, doc.end_lineno - 1  # from the second line, without the one of the closing quotes
        while n < last - 1:
            line, after = lines[n], lines[n + 1]
            if 0 < len(line.split()) <= 2 and after.strip() and not line.rstrip().endswith((".", ":")):
                deep = line[: len(line) - len(line.lstrip())]
                words, row = (line.strip() + " " + after.strip()).split(" "), deep
                while words and len(row) + len(words[0]) <= 120:
                    row += words.pop(0) + " "
                lines[n] = row.rstrip()
                if words:
                    lines[n + 1] = deep + " ".join(words)
                else:
                    del lines[n + 1]
                    last -= 1
                moved += 1
            n += 1
    if moved:
        file.write_text("\n".join(lines), encoding="utf-8", newline="")
        print(file.stem, moved)