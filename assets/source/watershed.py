"""Plate I of GTM-Atlas: the revenue watershed. Run: python watershed.py out.svg

A GTM motion drawn as a river system. Signals fall as rain on the fells, run together at the
ICP confluence, pass the free checks at the toll-free weir, drop down the enrichment waterfall
(one ledge per provider, nothing spent above the falls), clear the guard lock and berth in the
harbour of record. Sequences sail out, replies come back on the red current.
Deterministic: the same text always draws the same plate.
"""
import math
import sys

from inkkit import (INK, RED, PAPER, Rand, frame, jitter_line, paper, path_d, rect_pts, stroke, svg, text, curved_text, fmt)

W, H = 1800, 1100
WATER = "#2f4f5f"
out = [paper(W, H, seed=11)]


def line(pts, w, seed, color=INK, amp=1.2, taper=0.25, opacity=1.0):
    return stroke(jitter_line(pts, amp, seed), w, seed, color=color, taper=taper, opacity=opacity)


def label(x, y, title, sub=None, anchor="middle", size=25):
    out.append(text(x, y, title, "sc", size, INK, anchor, spacing=1.5))
    if sub:
        out.append(text(x, y + 25, sub, "italic", 19, INK, anchor, opacity=0.85))


# ---- the sea and its coast ------------------------------------------------
coast = [(1255, 60), (1235, 190), (1270, 300), (1225, 400), (1300, 470), (1350, 560), (1290, 650), (1235, 720),
         (1205, 800), (1250, 900), (1230, 1040)]
sea_poly = coast + [(W - 60, 1040), (W - 60, 60)]
out.append('<path d="%s" fill="#c9cdb8" fill-opacity="0.35"/>' % path_d(sea_poly, True))
out.append(line(coast, 3.0, "coast", amp=3, taper=0))
r = Rand("waves")
QUIET = [(1320, 150, 1600, 220), (1320, 280, 1570, 330), (1360, 385, 1660, 450), (1350, 945, 1600, 1000), (1690, 1000, 1760, 1050)]
for k in range(150):
    x, y = r.uni(1330, W - 110), r.uni(90, 1020)
    if (1440 < x < 1720 and 360 < y < 900 and r() < 0.55) or (y > 980) or any(a <= x <= c and b <= y <= d for a, b, c, d in QUIET):
        continue
    out.append(line([(x, y), (x + 10, y - 3), (x + 20, y), (x + 30, y - 3)], 1.0, f"w{k}", color=WATER, amp=0.4, opacity=0.55))

# ---- the fells and the rain of signals ------------------------------------
fells = [(190, 300, 120, "Hiring Fells", "GTM-12 job boards", 125), (430, 260, 140, "Champion Ridge", "GTM-09 job changes", 400),
         (690, 300, 120, "Rivals' Height", "GTM-01 competitors", 790)]
for i, (cx, cy, rad, name, sub, lx_) in enumerate(fells):
    pts = [(cx - rad + 2 * rad * t / 30, cy - math.sin(math.pi * t / 30) * rad * 0.55) for t in range(31)]
    out.append(line(pts, 2.6, f"fell{i}", amp=2.5))
    hr = Rand(f"hatch{i}")
    for k in range(16):
        t = 0.2 + 0.6 * k / 15
        x = cx - rad + 2 * rad * t
        y = cy - math.sin(math.pi * t) * rad * 0.55
        out.append(line([(x, y + 6), (x - 12, y + 26 + hr.uni(0, 10))], 1.0, f"h{i}{k}", amp=0.3, opacity=0.7))
    rr = Rand(f"rain{i}")
    for k in range(22):
        x, y = cx + rr.uni(-rad * 0.8, rad * 0.8), cy - rad * 0.55 - rr.uni(30, 110)
        out.append(line([(x, y), (x - 7, y + 18)], 1.1, f"r{i}{k}", color=WATER, amp=0.2, opacity=0.8))
    label(lx_, cy + 62, name, sub, size=24)

out.append(text(430, 92, "signals fall as rain", "italic", 22, WATER, "middle"))

# ---- streams to the confluence --------------------------------------------
conf = (470, 520)
streams = [[(235, 300), (260, 410), (380, 490), conf], [(520, 290), (505, 380), (480, 460), conf], [(640, 300), (600, 420), (520, 490), conf]]
for i, s in enumerate(streams):
    out.append(line(s, 3.2, f"stream{i}", color=WATER, amp=4))
out.append('<circle cx="%s" cy="%s" r="16" fill="%s" fill-opacity="0.25"/>' % (conf[0], conf[1], WATER))
label(400, 580, "ICP Confluence", "GTM-02 fit plus decaying signals", "end", 24)

# ---- the river down to the falls -------------------------------------------
river1 = [conf, (560, 560), (650, 575), (735, 560)]
out.append(line(river1, 7, "river1", color=WATER, amp=3, taper=0.05))
# toll-free weir
wx = 640
for dx in (-9, 9):
    out.append(line([(wx + dx, 538), (wx + dx, 600)], 5, f"weir{dx}", amp=0.5, taper=0))
out.append(line([(wx - 20, 566), (wx + 20, 566)], 3, "weirbar", amp=0.3, taper=0))
out.append(text(wx, 640, "Toll-free Weir", "sc", 22, INK, "middle", spacing=1.2))
out.append(text(wx, 664, "filters, tier, suppression, CRM account check", "italic", 18, INK, "middle", opacity=0.85))
out.append(text(wx, 686, "nothing is spent above the falls", "italic", 18, RED, "middle"))

# ---- the enrichment waterfall: three ledges, one per provider -------------
ledges = [("Hunter", 760, 560), ("Prospeo", 850, 640), ("Lusha", 940, 720)]
for i, (name, x, y) in enumerate(ledges):
    out.append(line([(x - 30, y), (x + 70, y)], 6, f"ledge{i}", amp=0.8, taper=0.1))
    out.append(line([(x + 70, y), (x + 70, y + 80)], 4, f"cliff{i}", amp=1.0, taper=0))
    out.append('<path d="%s" fill="%s" fill-opacity="0.22"/>' % (path_d(rect_pts(x + 72, y + 2, 26, 78), True), WATER))
    fr = Rand(f"fall{i}")
    for k in range(9):
        xx = x + 74 + k * 2.8
        out.append(line([(xx, y + 4), (xx + fr.uni(-2, 2), y + 40), (xx + fr.uni(-3, 3), y + 78)], 1.3, f"f{i}{k}", color=WATER, amp=0.6, opacity=0.9))
    out.append(text(x + 18, y + 32, name, "italic", 21, INK, "middle"))
out.append(text(890, 470, "The Enrichment Falls", "sc", 26, INK, "middle", spacing=1.5))
out.append(text(890, 495, "GTM-03: first verified answer wins", "italic", 19, INK, "middle", opacity=0.85))
# credit tint below the falls
out.append(line([(1010, 800), (1060, 800)], 9, "nbweir", amp=0.5, taper=0))
out.append(text(1035, 838, "Verification Weir", "sc", 21, INK, "middle", spacing=1))
out.append(text(1035, 860, "no guessed address passes", "italic", 18, RED, "middle"))

# ---- lower river, guard lock and the harbour of record --------------------
river2 = [(1015, 800), (1080, 790), (1130, 760), (1185, 770)]
out.append(line(river2, 7, "river2", color=WATER, amp=2.5, taper=0.05))
gx = 1110
for dx in (-10, 10):
    out.append(line([(gx + dx, 735), (gx + dx, 800)], 6, f"lock{dx}", amp=0.4, taper=0))
out.append(line([(gx - 22, 742), (gx + 22, 742)], 3, "lockbar", amp=0.3, taper=0))
out.append(text(1090, 655, "Guard Lock", "sc", 22, INK, "middle", spacing=1.2))
out.append(text(1090, 677, "GTM-04 one door to the CRM", "italic", 18, INK, "middle", opacity=0.85))
# harbour basin behind a breakwater
hb = [(1180, 720 + 70 * math.sin(a)) if False else (1235 + 85 * math.cos(a), 790 + 70 * math.sin(a)) for a in [i / 24 * math.pi * 1.5 - math.pi * 0.75 for i in range(25)]]
out.append('<path d="%s" fill="#c6cfc6"/>' % path_d(hb, True))
out.append(line(hb, 4, "breakwater", amp=1.5, taper=0.05))
out.append(text(1222, 905, "Harbour of Record", "sc", 26, INK, "end", spacing=1.5))
out.append(text(1222, 930, "the CRM is the source of truth", "italic", 19, INK, "end", opacity=0.85))
# pier for the call ferry and the pilot house
out.append(line([(1300, 850), (1345, 935)], 4, "pier", amp=0.5, taper=0))
out.append(text(1362, 970, "Call Ferry Pier", "sc", 20, INK, "start", spacing=1))
out.append(text(1362, 992, "GTM-08 outcomes come ashore", "italic", 17, INK, "start", opacity=0.85))
px, py = 770, 960
out.append('<path d="%s" fill="%s"/>' % (path_d([(px - 14, py), (px + 14, py), (px + 14, py - 22), (px, py - 36), (px - 14, py - 22)], True), PAPER))
out.append(line([(px - 14, py), (px + 14, py), (px + 14, py - 22), (px, py - 36), (px - 14, py - 22), (px - 14, py)], 2.2, "pilot", amp=0.3, taper=0))
out.append(text(px + 28, py - 22, "Pilot House", "sc", 19, INK, "start", spacing=1))
out.append(text(px + 28, py - 2, "GTM-10 meeting prep", "italic", 17, INK, "start", opacity=0.85))
# tide gauge for the daily digest
tx, ty = 1300, 270
out.append(line([(tx, ty), (tx, ty + 70)], 3, "gauge", amp=0.2, taper=0))
for k in range(6):
    out.append(line([(tx, ty + 8 + k * 11), (tx + (12 if k % 2 == 0 else 7), ty + 8 + k * 11)], 1.4, f"g{k}", amp=0.1, taper=0))
out.append(text(tx + 30, ty + 30, "Tide Gauge", "sc", 19, INK, "start", spacing=1))
out.append(text(tx + 30, ty + 50, "GTM-11 zero is an alarm", "italic", 17, INK, "start", opacity=0.85))

# ---- the inbound lighthouse on the headland -------------------------------
lx, ly = 1335, 545
out.append('<path d="%s" fill="%s"/>' % (path_d([(lx - 15, ly), (lx + 15, ly), (lx + 8, ly - 70), (lx - 8, ly - 70)], True), PAPER))
out.append(line([(lx - 15, ly), (lx - 8, ly - 70), (lx + 8, ly - 70), (lx + 15, ly), (lx - 15, ly)], 2.4, "tower", amp=0.3, taper=0))
for k in range(3):
    out.append(line([(lx - 13 + k, ly - 20 - k * 18), (lx + 13 - k, ly - 20 - k * 18)], 2.2, f"band{k}", color=RED, amp=0.1, taper=0))
for a in (-14, -2, 10, 22):
    rad = math.radians(a)
    out.append(line([(lx + 12, ly - 78), (lx + 12 + 110 * math.cos(rad), ly - 78 + 110 * math.sin(rad))], 1.2, f"ray{a}", color=RED, amp=0.2, opacity=0.7))
out.append(text(lx + 40, ly - 128, "Inbound Light", "sc", 24, INK, "start", spacing=1.5))
out.append(text(lx + 40, ly - 104, "GTM-05 every lead answered at once", "italic", 18, INK, "start", opacity=0.85))

# ---- sea lanes: sequences out, replies back --------------------------------
lane_out = [(1320, 830), (1470, 900), (1630, 865), (1700, 760), (1690, 640)]
lane_back = [(1665, 600), (1545, 600), (1440, 660), (1335, 765)]


def dashed_line(pts, seed, color, w):
    pts = jitter_line(pts, 2, seed)
    segs, cur, acc, on = [], [pts[0]], 0, True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        acc += L
        cur.append((x1, y1))
        if acc > (18 if on else 12):
            if on and len(cur) > 1:
                segs.append(cur)
            cur, acc, on = [(x1, y1)], 0, not on
    return "\n".join(stroke(s, w, f"{seed}{i}", color=color, taper=0.3) for i, s in enumerate(segs))


out.append(dashed_line(lane_out, "laneout", INK, 2.2))
out.append(dashed_line(lane_back, "laneback", RED, 2.2))
for i, (sx, sy) in enumerate([(1470, 898), (1660, 838), (1697, 700)]):
    out.append('<path d="%s" fill="%s"/>' % (path_d([(sx - 16, sy - 6), (sx + 16, sy - 6), (sx + 10, sy + 4), (sx - 10, sy + 4)], True), INK))
    out.append('<path d="%s" fill="%s" stroke="%s" stroke-width="1.2"/>' % (path_d([(sx, sy - 8), (sx, sy - 34), (sx + 14, sy - 10)], True), PAPER, INK))
out.append(curved_text([(1430, 845), (1560, 830), (1650, 770)], "sequence lanes, GTM-06", "italic", 21, INK, spacing=2))
out.append(curved_text([(1360, 705), (1460, 625), (1600, 580)], "reply current, GTM-07", "italic", 20, RED, spacing=2))

# ---- watch tower at the north cape ----------------------------------------
wx2, wy2 = 1300, 230
out.append(line([(wx2 - 12, wy2), (wx2 - 6, wy2 - 60), (wx2 + 6, wy2 - 60), (wx2 + 12, wy2)], 2.6, "watch", amp=0.3, taper=0))
out.append(line([(wx2 - 14, wy2 - 60), (wx2 + 14, wy2 - 60)], 3, "watchtop", amp=0.2, taper=0))
out.append(text(wx2 + 30, wy2 - 40, "Watch Tower", "sc", 22, INK, "start", spacing=1.2))
out.append(text(wx2 + 30, wy2 - 18, "GTM-00 errors, GTM-00b silence", "italic", 18, INK, "start", opacity=0.85))

# ---- cartouche ---------------------------------------------------------------
cx0, cy0, cw, ch = 100, 730, 640, 230
out.append('<path d="%s" fill="%s" fill-opacity="0.93"/>' % (path_d(rect_pts(cx0, cy0, cw, ch), True), PAPER))
out.append(stroke(jitter_line(rect_pts(cx0, cy0, cw, ch), 1, "cart"), 2.6, "cart", taper=0))
out.append(stroke(jitter_line(rect_pts(cx0 + 9, cy0 + 9, cw - 18, ch - 18), 0.7, "cart2"), 1.0, "cart2", taper=0))
out.append(text(cx0 + cw / 2, cy0 + 92, "GTM ATLAS", "sc", 66, INK, "middle", spacing=8))
out.append(stroke(jitter_line([(cx0 + 170, cy0 + 118), (cx0 + cw - 170, cy0 + 118)], 1, "cdiv"), 1.6, "cdiv", color=RED))
out.append(text(cx0 + cw / 2, cy0 + 158, "a survey of the revenue watershed, from first signal to harbour", "italic", 22, INK, "middle"))
out.append(text(cx0 + cw / 2, cy0 + 194, "fourteen flows, thirty-one patterns, every job with one owner", "italic", 20, INK, "middle", opacity=0.85))

# scale of credits
sx0, sy0 = 110, 1000
out.append(text(sx0, sy0 - 8, "Scale of credits spent", "italic", 18, INK, "start"))
for k in range(8):
    fill = PAPER if k < 4 else (RED if k % 2 == 0 else INK)
    out.append('<rect x="%s" y="%s" width="34" height="9" fill="%s" stroke="%s" stroke-width="1.2"/>' % (sx0 + k * 34, sy0, fill, INK))
out.append(text(sx0 + 290, sy0 + 9, "above the falls: none; below: only what passed the weir", "italic", 16, INK, "start", opacity=0.8))

out.append(frame(W, H, 34, "gtmframe"))
out.append(text(W - 70, H - 62, "Plate I, drawn for Claude, 2026", "italic", 19, INK, "end", opacity=0.75))

open(sys.argv[1], "w").write(svg(W, H, "\n".join(out)))
