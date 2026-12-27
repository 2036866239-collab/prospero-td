# -*- coding: utf-8 -*-
"""v4 map design data (half-res design space 1280x720; full logical = x2)."""
import math

J = (760, 430)          # triple merge junction
GOAL = (920, 278)       # gate arch (full 1840,556)

MAIN_CTRL = [(272,536),(302,528),(334,522),(366,519),(398,519),(430,523),(462,526),(494,526),(526,523),(556,519),(586,518),(616,520),(644,518),(670,511),(694,501),(716,488),(734,473),(748,458),(758,444),(760,430)]
NORTH_CTRL = [(210,186),(236,193),(262,205),(288,221),(316,242),(346,263),(378,278),(412,285),(446,286),(480,282),(512,279),(542,285),(568,300),(590,322),(612,348),(636,376),(662,397),(688,412),(714,423),(738,428),(760,430)]
EAST_CTRL = [(1256,452),(1228,452),(1200,452),(1172,453),(1144,454),(1116,455),(1092,458),(1070,466),(1048,478),(1024,492),(998,504),(970,514),(942,521),(914,524),(886,525),(860,522),(836,516),(816,506),(798,492),(784,476),(772,460),(764,446),(760,430)]
SHARED_CTRL = [(760,430),(784,416),(810,400),(836,382),(860,362),(882,340),(900,318),(912,300),(918,288),(920,278)]

def catmull(pts, spacing=8.0):
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        seg = math.hypot(p2[0]-p1[0], p2[1]-p1[1])
        n = max(2, int(round(seg / spacing)))
        for k in range(n):
            t = k / n
            t2, t3 = t*t, t*t*t
            x = 0.5*((2*p1[0]) + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y = 0.5*((2*p1[1]) + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x, y))
    out.append(pts[-1])
    return out

def dens(ctrl):
    """Catmull-Rom densify, then round to int half-px (full px = x2, always even)."""
    return [(int(round(x)), int(round(y))) for x, y in catmull(ctrl, 8.0)]

def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx-ax, by-ay
    L2 = dx*dx + dy*dy
    if L2 == 0: return math.hypot(px-ax, py-ay)
    t = max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy) / L2))
    return math.hypot(px - (ax+t*dx), py - (ay+t*dy))

def poly_dist(p, poly):
    return min(seg_dist(p, poly[i], poly[i+1]) for i in range(len(poly)-1))

def poly_len(poly):
    return sum(math.hypot(poly[i+1][0]-poly[i][0], poly[i+1][1]-poly[i][1]) for i in range(len(poly)-1))

# ---------- obstacles in half-res design space ----------
SANCT = (640, 212); SANCT_R = 60
# city bottom boundary (x -> y of lowest wall pixel); spots must stay >= 34 below
CITY_BOTTOM = [(690,145),(720,165),(750,190),(780,215),(810,232),(840,246),(866,262),(890,280),(905,292),(935,298),(965,300),(1000,304),(1030,316),(1060,326),(1100,336),(1140,348),(1180,354),(1220,350),(1285,345)]
ROCKS = [(1222,360,1285,424),(1098,476,1192,554),(893,562,982,632),
         (390,92,412,148),(402,182,446,224)]
SHIP = (48,420,258,632)
SNOW_EDGE_Y = {140:270, 200:262, 260:256, 320:254, 380:262, 420:274, 460:300, 500:330, 560:360}  # x of snow edge at given y (spots must be right of this + 18)

def city_bottom(x):
    for (x0,y0),(x1,y1) in zip(CITY_BOTTOM, CITY_BOTTOM[1:]):
        if x0 <= x <= x1:
            t = (x-x0)/(x1-x0); return y0 + t*(y1-y0)
    return 0

def in_rects(x, y, rects, pad=0):
    for (x0,y0,x1,y1) in rects:
        if x0-pad <= x <= x1+pad and y0-pad <= y <= y1+pad: return True
    return False

def obstacle(x, y, r=29):
    # city
    if x >= 690 and y <= city_bottom(x) + r + 6: return True
    if in_rects(x, y, ROCKS, pad=r): return True
    if in_rects(x, y, [SHIP], pad=r): return True
    # snow edge (interpolate)
    ys = sorted(SNOW_EDGE_Y)
    if y <= ys[0]: edge = SNOW_EDGE_Y[ys[0]]
    elif y >= ys[-1]: edge = SNOW_EDGE_Y[ys[-1]]
    else:
        for y0, y1 in zip(ys, ys[1:]):
            if y0 <= y <= y1:
                t = (y-y0)/(y1-y0); edge = SNOW_EDGE_Y[y0] + t*(SNOW_EDGE_Y[y1]-SNOW_EDGE_Y[y0]); break
    if x < edge + r: return True
    # sanctuary
    if math.hypot(x-SANCT[0], y-SANCT[1]) < SANCT_R + r + 6: return True
    # HUD band: disc must stay above y=560
    if y > 560 - r - 2: return True
    if y < 60: return True
    return False

def build_lanes():
    main = dens(MAIN_CTRL); north = dens(NORTH_CTRL); east = dens(EAST_CTRL); shared = dens(SHARED_CTRL)
    return {"main": main, "north": north, "east": east, "shared": shared}

def full(poly):
    return [[x*2, y*2] for x, y in poly]
