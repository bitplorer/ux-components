import re, sys
css = open(sys.argv[1], encoding="utf-8").read()
C = {n: (a, b) for n, a, b in re.findall(r"^\s+--color-([a-z-]+): light-dark\((#\w+), (#\w+)\)", css, re.M)}
def rgb(h): h = h[1:]; h = h if len(h) == 6 else "".join(c * 2 for c in h); return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
def lum(c): r, g, b = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]; return .2126*r + .7152*g + .0722*b
def ratio(a, b): a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)
def mix(a, b, p): return [x * p + y * (1 - p) for x, y in zip(a, b)]  # srgb, near enough to oklab at 10%
bad = 0
def show(what, need, f):
    global bad
    got = [ratio(*f(i)) for i in (0, 1)]
    bad += min(got) < need
    print(f"{what:28} {got[0]:6.2f} {got[1]:6.2f}  needs {need}{'  FAIL' if min(got) < need else ''}")
c = lambda n, i: rgb(C[n][i])
for t in ("ink", "muted", "danger", "success", "warning", "info"):
    for bg in ("surface", "soft"): show(f"{t} on {bg}", 4.5, lambda i: (c(t, i), c(bg, i)))
for t in ("danger", "success", "info", "warning"): show(f"{t} on {t}/10", 4.5, lambda i: (c(t, i), mix(c(t, i), c("surface", i), .1)))
for t in ("accent", "danger"): show(f"on-{t} on {t}", 4.5, lambda i: (c("on-" + t, i), c(t, i)))
for t in ("edge", "accent", "ink"):
    for bg in ("surface", "soft"): show(f"{t} beside {bg}", 3, lambda i: (c(t, i), c(bg, i)))
show("accent beside edge (switch)", 1, lambda i: (c("accent", i), c("edge", i)))
sys.exit(bad)
