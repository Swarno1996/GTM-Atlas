"""Plate II of GTM-Atlas: the survey route. Run: python route.py out.svg

The ten steps of the method drawn as a surveyor's road. Before anything is built the road
climbs through the country where the context lives (the quay where the Atlas lands, the
compass of the business, the well of record, the archive, the village where people are
asked), crosses the ridge where the work is sorted and given a number, and comes down to
the works: the workshop, the bridge and the observatory. From the observatory a red road
runs back to the village: the next flow starts by asking people again.
Deterministic: the same text always draws the same plate.
"""
import math
import sys

from inkkit import (INK, RED, PAPER, Rand, dashed, frame, jitter_line, paper, path_d, rect_pts, stroke, svg, text, curved_text, fmt,
                    text_width)

W, H = 1800, 1060
WATER = "#2f4f5f"
out = [paper(W, H, seed=23)]


def line(pts, w, seed, color=INK, amp=1.0, taper=0.25, opacity=1.0):
    return stroke(jitter_line(pts, amp, seed), w, seed, color=color, taper=taper, opacity=opacity)


def arc(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def bezier(p0, p1, p2, p3, n=60):
    pts = []
    for k in range(n + 1):
        t = k / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


# ---- the road ----------------------------------------------------------------
def road_y(x):
    t = (x - 120) / (W - 240)
    return 650 - 235 * t + 30 * math.sin(2 * math.pi * t * 1.6 + 0.4)


road = [(x, road_y(x)) for x in range(110, W - 100, 12)]


def offset(pts, d):
    res = []
    for i, (x, y) in enumerate(pts):
        xa, ya = pts[max(0, i - 1)]
        xb, yb = pts[min(len(pts) - 1, i + 1)]
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy) or 1
        res.append((x - dy / L * d, y + dx / L * d))
    return res


out.append('<path d="%s" fill="#d9c79c" fill-opacity="0.45"/>' % path_d(offset(road, 7) + offset(road, -7)[::-1], True))
out.append(line(offset(road, 8), 1.8, "roadL", amp=1.2, taper=0.05))
out.append(line(offset(road, -8), 1.8, "roadR", amp=1.2, taper=0.05))

# hedges and field marks beside the road, sparse, so the road reads as country
r = Rand("tufts")
for k in range(70):
    x = r.uni(150, W - 160)
    side = 1 if r() < 0.5 else -1
    y = road_y(x) + side * r.uni(26, 60)
    out.append(line([(x, y), (x + 4, y - 7)], 0.9, f"tf{k}a", amp=0.1, opacity=0.5))
    out.append(line([(x + 6, y), (x + 9, y - 9)], 0.9, f"tf{k}b", amp=0.1, opacity=0.5))

# ---- stations ----------------------------------------------------------------
STEPS = [
    ("Import", "give your AI the Atlas"),
    ("Reference", "how the business sells"),
    ("Database", "a connected, healthy CRM"),
    ("Knowledge", "the processes on paper"),
    ("Interviews", "how people really work"),
    ("Map", "automate, agent, or keep human"),
    ("Outcomes", "a baseline and a target"),
    ("Setup", "the right tool, the guardrails"),
    ("Build", "with the AI, then a pilot"),
    ("Learn", "measure, correct, sync"),
]
xs = [190 + k * 158 for k in range(10)]
pos = [(x, road_y(x)) for x in xs]


def crate(x, y):  # 1 a crate landed on the quay
    s = []
    s.append(line(rect_pts(x - 20, y - 18, 40, 34), 2.2, f"cr{x}", amp=0.6, taper=0))
    s.append(line([(x - 20, y - 18), (x + 20, y + 16)], 1.3, f"crx{x}", amp=0.4))
    s.append(line([(x + 20, y - 18), (x - 20, y + 16)], 1.3, f"cry{x}", amp=0.4))
    for k in range(5):
        s.append(line([(x - 38 + k * 19, y + 22), (x - 38 + k * 19, y + 30)], 1.6, f"crq{x}{k}", amp=0.2, taper=0))
    s.append(line([(x - 44, y + 21), (x + 44, y + 21)], 2.4, f"crd{x}", amp=0.5, taper=0))
    for k in range(4):
        wy = y + 40 + k * 2
        s.append(line([(x - 36 + k * 22, wy), (x - 28 + k * 22, wy - 3), (x - 20 + k * 22, wy)], 1.0, f"crw{k}{x}",
                      color=WATER, amp=0.2, opacity=0.7))
    return s


def compass(x, y):  # 2 the compass of the business
    s = [line(arc(x, y, 24, 0, 2 * math.pi, 40), 1.8, f"cp{x}", amp=0.5, taper=0)]
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4
        L = 34 if k % 2 == 0 else 20
        s.append(line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], 2.4 if k % 2 == 0 else 1.2, f"cpr{x}{k}",
                      color=RED if k == 0 else INK, amp=0.2, taper=0.6))
    s.append(text(x, y - 40, "N", "sc", 15, INK, "middle"))
    return s


def well(x, y):  # 3 the well of record: a stone well, drawn low so the lettering stays clear
    s = [line(arc(x, y - 4, 24, 0, 2 * math.pi, 30), 1.8, f"wl{x}", amp=0.3, taper=0)]
    s.append(line(arc(x, y - 3, 16, 0.25, math.pi - 0.25, 12), 1.2, f"wlw{x}", color=WATER, amp=0.2, taper=0))
    s.append(line([(x - 24, y - 4), (x - 24, y + 18)], 2.2, f"wla{x}", amp=0.2, taper=0))
    s.append(line([(x + 24, y - 4), (x + 24, y + 18)], 2.2, f"wlb{x}", amp=0.2, taper=0))
    s.append(line(arc(x, y + 18, 24, 0, math.pi, 16), 2.0, f"wlc{x}", amp=0.2, taper=0))
    for k in range(3):
        yy = y + 8 + k * 6
        for j in range(4):
            xx = x - 18 + j * 12 + (6 if k % 2 else 0)
            s.append(line([(xx, yy), (xx + 7, yy)], 0.9, f"wls{x}{k}{j}", amp=0.1, opacity=0.6))
    s.append(line([(x - 30, y - 4), (x - 30, y - 30), (x + 30, y - 30), (x + 30, y - 4)], 1.8, f"wlf{x}", amp=0.2, taper=0))
    s.append(line([(x, y - 30), (x, y - 16)], 1.0, f"wlr{x}", amp=0.1))
    s.append(line(rect_pts(x - 5, y - 16, 10, 7), 1.2, f"wlbk{x}", amp=0.1, taper=0))
    return s


def archive(x, y):  # 4 the archive with its columns
    s = [line([(x - 32, y - 22), (x, y - 44), (x + 32, y - 22), (x - 32, y - 22)], 2.0, f"ar{x}", amp=0.4, taper=0)]
    for k in range(5):
        cx = x - 24 + k * 12
        s.append(line([(cx, y - 20), (cx, y + 12)], 2.0, f"arc{x}{k}", amp=0.3, taper=0))
    s.append(line([(x - 34, y + 14), (x + 34, y + 14)], 2.6, f"arb{x}", amp=0.3, taper=0))
    s.append(line([(x - 38, y + 20), (x + 38, y + 20)], 1.6, f"arb2{x}", amp=0.3, taper=0))
    return s


def village(x, y):  # 5 the village where the people are asked
    s = []
    for k, (dx, sc_) in enumerate(((-26, 0.9), (2, 1.1), (30, 0.8))):
        hx, hw, hh = x + dx, 18 * sc_, 18 * sc_
        base = y + 16
        s.append(line([(hx - hw / 2, base), (hx - hw / 2, base - hh), (hx, base - hh - hw * 0.7), (hx + hw / 2, base - hh),
                       (hx + hw / 2, base), (hx - hw / 2, base)], 1.8, f"vh{x}{k}", amp=0.3, taper=0))
        s.append('<rect x="%s" y="%s" width="4" height="6" fill="%s"/>' % (fmt(hx - 2), fmt(base - 7), INK))
    # smoke from one chimney: people at home, ready to talk
    sm = [(x + 6, y - 22), (x + 3, y - 29), (x + 8, y - 35)]
    s.append(line(sm, 1.0, f"vs{x}", amp=1.2, opacity=0.6))
    return s


def table(x, y):  # 6 the surveyor's table on the ridge
    s = [line([(x - 6, y - 14), (x - 22, y + 20)], 1.8, f"tb1{x}", amp=0.2, taper=0),
         line([(x + 6, y - 14), (x + 22, y + 20)], 1.8, f"tb2{x}", amp=0.2, taper=0),
         line([(x, y - 14), (x, y + 22)], 1.8, f"tb3{x}", amp=0.2, taper=0),
         line(rect_pts(x - 16, y - 26, 32, 12), 1.8, f"tb4{x}", amp=0.2, taper=0),
         line([(x + 16, y - 20), (x + 30, y - 24)], 2.2, f"tb5{x}", amp=0.1, taper=0)]
    # sight lines to five marks: the five kinds of work
    for k in range(5):
        a = -math.pi * (0.15 + 0.17 * k)
        x1, y1 = x + 70 * math.cos(a), y - 20 + 50 * math.sin(a)
        for run in [[(x, y - 26), (x1, y1)]]:
            s.append(line(run, 0.7, f"tbs{x}{k}", color=RED, amp=0.1, opacity=0.65))
        s.append(line([(x1, y1 - 4), (x1, y1 + 4)], 1.4, f"tbm{x}{k}", amp=0.1, taper=0))
    return s


def gauge(x, y):  # 7 the milestone with its gauge
    s = [line([(x - 10, y + 20), (x - 10, y - 26), (x + 10, y - 26), (x + 10, y + 20)], 2.2, f"gg{x}", amp=0.3, taper=0),
         line(arc(x, y - 26, 10, math.pi, 2 * math.pi, 12), 2.2, f"gga{x}", amp=0.2, taper=0)]
    for k in range(6):
        yy = y + 14 - k * 7
        s.append(line([(x + 10, yy), (x + 18 + (6 if k % 2 == 0 else 0), yy)], 1.2, f"ggt{x}{k}", amp=0.1, taper=0))
    s.append(line([(x - 34, y - 2), (x - 12, y - 2)], 1.0, f"ggb{x}", amp=0.2, taper=0))
    s.append(text(x - 38, y + 3, "base", "italic", 13, INK, "end", opacity=0.8))
    s.append(line([(x - 34, y - 26), (x - 12, y - 26)], 1.4, f"ggt2{x}", color=RED, amp=0.2, taper=0))
    s.append(text(x - 38, y - 21, "target", "italic", 13, RED, "end"))
    return s


def workshop(x, y):  # 8 the workshop where tools are chosen
    s = [line([(x - 30, y + 18), (x - 30, y - 12), (x, y - 34), (x + 30, y - 12), (x + 30, y + 18), (x - 30, y + 18)],
              2.0, f"ws{x}", amp=0.4, taper=0),
         line(rect_pts(x - 9, y - 2, 18, 20), 1.6, f"wsd{x}", amp=0.2, taper=0),
         line([(x + 14, y - 22), (x + 14, y - 40), (x + 22, y - 40), (x + 22, y - 16)], 1.8, f"wsc{x}", amp=0.2, taper=0)]
    # hammer on the wall
    s.append(line([(x - 24, y - 4), (x - 14, y - 14)], 1.6, f"wsh{x}", amp=0.1, taper=0))
    s.append(line([(x - 18, y - 18), (x - 10, y - 10)], 3.0, f"wsh2{x}", amp=0.1, taper=0))
    return s


def bridge(x, y):  # 9 the bridge being built
    s = [line(arc(x, y + 20, 30, math.pi, 2 * math.pi, 24), 2.4, f"br{x}", amp=0.3, taper=0),
         line([(x - 44, y - 10), (x + 44, y - 10)], 2.6, f"brd{x}", amp=0.4, taper=0),
         line([(x - 30, y - 10), (x - 30, y + 20)], 1.6, f"brp{x}", amp=0.2, taper=0),
         line([(x + 30, y - 10), (x + 30, y + 20)], 1.6, f"brq{x}", amp=0.2, taper=0)]
    for k in range(5):
        xx = x - 24 + k * 12
        s.append(line([(xx, y - 10), (xx, y - 10 + 30 - math.sqrt(max(0, 900 - (xx - x) ** 2)) + 0.0)], 1.0,
                      f"brs{x}{k}", amp=0.1, taper=0, opacity=0.8))
    for k in range(4):
        wy = y + 26 + k * 3
        s.append(line([(x - 22 + k * 12, wy), (x - 16 + k * 12, wy - 3), (x - 10 + k * 12, wy)], 1.0, f"brw{x}{k}",
                      color=WATER, amp=0.1, opacity=0.8))
    # scaffold pole: still being built
    s.append(line([(x + 40, y - 10), (x + 40, y - 32)], 1.4, f"brs1{x}", amp=0.1, taper=0))
    s.append(line([(x + 40, y - 32), (x + 22, y - 22)], 1.0, f"brs2{x}", amp=0.1, taper=0))
    return s


def observatory(x, y):  # 10 the observatory that measures
    s = [line(arc(x, y - 10, 24, math.pi, 2 * math.pi, 24), 2.2, f"ob{x}", amp=0.3, taper=0),
         line([(x - 26, y - 10), (x - 26, y + 18), (x + 26, y + 18), (x + 26, y - 10), (x - 26, y - 10)], 2.0, f"obb{x}",
              amp=0.3, taper=0),
         line([(x + 2, y - 26), (x + 30, y - 50)], 3.2, f"obt{x}", amp=0.1, taper=0)]
    s.append(line([(x - 6, y + 18), (x - 6, y + 4), (x + 6, y + 4), (x + 6, y + 18)], 1.4, f"obd{x}", amp=0.1, taper=0))
    for k in range(3):
        a = -math.pi * 0.25 + k * 0.12
        s.append(line([(x + 36 + 6 * k, y - 56 - 4 * k), (x + 42 + 6 * k, y - 62 - 4 * k)], 1.0, f"obst{x}{k}",
                      color=RED, amp=0.1, opacity=0.8))
    return s


ICONS = [crate, compass, well, archive, village, table, gauge, workshop, bridge, observatory]

for i, ((x, y), (name, sub)) in enumerate(zip(pos, STEPS)):
    above = i % 2 == 0
    # the roundel on the road
    out.append('<circle cx="%s" cy="%s" r="17" fill="%s"/>' % (fmt(x), fmt(y), PAPER))
    out.append(line(arc(x, y, 17, 0, 2 * math.pi, 30), 2.2, f"rd{i}", amp=0.3, taper=0, color=RED if i in (4, 9) else INK))
    out.append(text(x, y + 6, str(i + 1), "sc", 18, INK, "middle"))
    # the icon and the lettering on alternate sides of the road
    iy = y - 86 if above else y + 90
    out.extend(ICONS[i](x, iy))
    ty = iy - 70 if above else iy + 74
    out.append(text(x, ty, name, "sc", 27, INK, "middle", spacing=1.5))
    out.append(text(x, ty + 24, sub, "italic", 18, INK, "middle", opacity=0.88))
    # a short pecked line from roundel to icon
    a, b = (y - 20, iy + 36) if above else (y + 20, iy - 46)
    for run in [[(x, a), (x, a + (b - a) * 0.45)]]:
        out.append(line(run, 0.9, f"tick{i}", amp=0.1, opacity=0.6))

# ---- the return road: the next flow starts with people again ---------------------
x10, y10 = pos[9]
x5, y5 = pos[4]
ret = bezier((x10 + 18, y10 + 8), (x10 + 80, y10 + 15), (x10 + 105, y10 + 80), (x10 + 105, y10 + 200), 20) + \
    bezier((x10 + 105, y10 + 200), (x10 + 105, 900), (x5 + 300, 960), (x5, 930))[1:] + \
    bezier((x5, 930), (x5 - 6, 860), (x5 + 6, 760), (x5, y5 + 24), 30)[1:]
for k, run in enumerate(dashed(ret, 16, 11)):
    out.append(line(run, 2.0, f"ret{k}", color=RED, amp=0.3, taper=0.3))
ah = ret[-1]
out.append(line([(ah[0] - 9, ah[1] + 15), ah, (ah[0] + 9, ah[1] + 15)], 2.0, "retarrow", color=RED, amp=0.2, taper=0))
out.append(curved_text(bezier((x5 + 140, 985), (x5 + 360, 1000), (x10 - 300, 990), (x10 - 60, 960), 40),
                       "the next flow starts with people again", "italic", 22, RED, spacing=2))


# ---- the three countries, headed like a survey sheet ----------------------------
def region(i0, i1, name, sub):
    x0, x1 = pos[i0][0] - 40, pos[i1][0] + 40
    xm = (x0 + x1) / 2
    out.append(text(xm, 150, name, "sc", 26, INK, "middle", spacing=4))
    out.append(text(xm, 178, sub, "italic", 19, INK, "middle", opacity=0.85))
    out.append(line([(x0, 214), (x0, 200), (x1, 200), (x1, 214)], 1.4, f"rg{i0}", amp=0.4, taper=0))
    out.append(line([(xm, 200), (xm, 190)], 1.4, f"rgm{i0}", amp=0.1, taper=0))


region(0, 4, "The country of context", "what the AI must know before it builds")
region(5, 6, "The ridge", "what is worth building")
region(7, 9, "The works", "what people will use")

# ---- cartouche -------------------------------------------------------------
cx0, cy0, cw, ch = 84, 862, 560, 140
out.append('<path d="%s" fill="%s" fill-opacity="0.94"/>' % (path_d(rect_pts(cx0, cy0, cw, ch), True), PAPER))
out.append(stroke(jitter_line(rect_pts(cx0, cy0, cw, ch), 1, "cart"), 2.6, "cart", taper=0))
out.append(stroke(jitter_line(rect_pts(cx0 + 9, cy0 + 9, cw - 18, ch - 18), 0.7, "cart2"), 1.0, "cart2", taper=0))
out.append(text(cx0 + cw / 2, cy0 + 56, "THE SURVEY ROUTE", "sc", 40, INK, "middle", spacing=5))
out.append(stroke(jitter_line([(cx0 + 170, cy0 + 74), (cx0 + cw - 170, cy0 + 74)], 1, "cdiv"), 1.4, "cdiv", color=RED))
out.append(text(cx0 + cw / 2, cy0 + 102, "ten stations from an idea to a flow people use", "italic", 20, INK, "middle"))
out.append(text(cx0 + cw / 2, cy0 + 126, "each station adds one page to your context pack", "italic", 17, INK, "middle",
                opacity=0.85))

out.append(frame(W, H, 34, "routeframe"))
out.append(text(W - 70, H - 62, "Plate II, drawn for Claude, 2026", "italic", 19, INK, "end", opacity=0.75))

open(sys.argv[1], "w").write(svg(W, H, "\n".join(out)))
