"""Code2Image Master test: watercolor of a red pillar mailbox in snow.
Drawn natively with NumPy/Pillow/SciPy (subtractive pigment model, no image models).
Edit PARAMS to change light, mailbox placement/size, palette and snowfall."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull

PARAMS = dict(
    W=1600, H=1200, seed=7,
    light=(-0.82, 0.45, 0.14),          # light dir: x right, y up, z toward viewer
    box_cx=520, box_base=905, box_r=132, box_h=540, ell=0.30,   # ell = ellipse ratio of horizontal circles
    horizon=640,
    red=(0.08, 1.55, 1.45), shade=(0.55, 1.05, 0.35), blue=(1.05, 0.62, 0.18),
    umber=(0.55, 0.85, 1.15), fir=(0.95, 0.55, 0.62),
    snowflakes=230,
)
P = PARAMS
W, H = P['W'], P['H']
rng = np.random.default_rng(P['seed'])
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

def noise(scale, octaves=4, seed=None):
    r = np.random.default_rng(seed if seed is not None else int(rng.integers(1e9)))
    out = np.zeros((H, W), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(W / (scale / 2 ** o)))
        g = r.random((int(s * H / W) + 3, s + 3)).astype(np.float32)
        z = ndi.zoom(g, (H / (g.shape[0] - 2), W / (g.shape[1] - 2)), order=3)[:H, :W]
        out += amp * z; tot += amp; amp *= .5
    out /= tot
    return (out - out.mean()) / (out.std() + 1e-6)

def soft(mask, width, wander=6, wscale=120):
    """Binary shape -> wash coverage with a wandering edge (small width = dry, large = wet)."""
    mask = mask.astype(bool)
    d = ndi.distance_transform_edt(mask) - ndi.distance_transform_edt(~mask)
    if wander: d = d + wander * noise(wscale, 3)
    return np.clip(0.5 + d / (2 * max(width, .5)), 0, 1)

absorb = np.zeros((H, W, 3), np.float32)
_pr = np.random.default_rng(1).standard_normal((H, W)).astype(np.float32)
paper_g = ndi.gaussian_filter(_pr, 1.4) * 2 + ndi.gaussian_filter(_pr, 6) * 5
paper_g = (paper_g - paper_g.mean()) / paper_g.std()

def wash(cov, amount, pig, vary=.35, vscale=260, edge=0.0, gran=0.0):
    c = cov * amount * np.clip(1 + vary * noise(vscale, 3), .15, 2.2)
    if edge:   # pigment pooled at the drying boundary
        c = c + edge * amount * np.clip(cov - ndi.gaussian_filter(cov, 7), 0, None) * 3
    if gran: c = c * (1 + gran * paper_g)
    absorb[...] += c[..., None] * np.array(pig, np.float32)

def blob(cx, cy, rx, ry, wob=.25, seed=0):
    a = np.arctan2((Y - cy) / ry, (X - cx) / rx)
    rr = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
    k = np.random.default_rng(seed).random(4)
    edge = 1 + wob * (np.sin(3 * a + 6 * k[0]) * .5 + np.sin(5 * a + 6 * k[1]) * .3 + np.sin(9 * a + 6 * k[2]) * .2)
    return rr < edge

# ---------------- geometry ----------------
L = np.array(P['light'], float); L /= np.linalg.norm(L)
cx, base, r, h, e = P['box_cx'], P['box_base'], P['box_r'], P['box_h'], P['ell']
top = base - h
horizon = P['horizon']
u = np.clip((X - cx) / r, -1, 1)
nz = np.sqrt(np.clip(1 - u ** 2, 0, 1))
inside_x = np.abs(X - cx) < r
arc = e * r * nz                                   # front-arc offset of a horizontal circle
lam = np.clip(u * L[0] + nz * L[2], 0, 1)          # lambert on the cylinder
snow_ground = horizon + 14 * noise(520, 2, seed=4)[0]

# snow drift line: a mound gathered around the box, overlapping its front
mound = 26 * np.exp(-((X[0] - cx) / (r * 1.5)) ** 2)
drift = base + e * r - 6 + 7 * np.sin((X[0] - cx) / 41) + 9 * noise(260, 2, seed=3)[0] - mound
_ux = np.clip((X[0] - cx) / r, -1, 1); _lip = 14 + 10 * np.sin((X[0] - cx) / 19 + 1) * np.cos((X[0] - cx) / 47) + 6 * noise(40, 2, seed=5)[0]
drift = np.where(np.abs(X[0] - cx) < r + 6, base + e * r * np.sqrt(np.clip(1 - _ux ** 2, 0, 1)) - _lip, drift)
drift = ndi.gaussian_filter1d(drift, 3)

body = inside_x & (Y > top + arc) & (Y < drift[None, :])
dome_h = r * .48
dome = inside_x & (Y <= top + arc) & (((X - cx) / r) ** 2 + ((Y - (top + 4)) / dome_h) ** 2 < 1)
# snow cap: convex mound following the dome, slight overhang with a few soft drips
capx = (X - cx) / (r * 1.07)
cap_top = top + 4 - (dome_h + 30) * np.sqrt(np.clip(1 - capx ** 2, 0, 1)) + 6 * noise(60, 2, seed=8)
cap_bot = top + arc * 1.05 + 10 + 4 * np.sin((X - cx) / 13) + 9 * np.clip(np.sin((X - cx) / 31 + 2), 0, 1) ** 3
snowcap = (np.abs(capx) < 1) & (Y > cap_top) & (Y < cap_bot)
box = (body | dome) & ~snowcap
fg = body | dome | snowcap
behind = 1 - soft(fg, 1.0, 0)

# ---------------- sky: unequal wet washes with blooms ----------------
flakes = np.zeros((H, W), np.float32)
for i in range(P['snowflakes']):
    a, b = rng.uniform(0, W), rng.uniform(0, horizon + 200)
    rr = rng.choice([1.3, 2, 3, 4.5, 6.5], p=[.35, .3, .2, .1, .05])
    sw = rng.uniform(.5, 2.5)
    flakes = np.maximum(flakes, np.clip((rr - np.sqrt((X - a) ** 2 + (Y - b) ** 2)) / sw + .5, 0, 1))
reserve = (1 - flakes) * behind
skyzone = soft(Y < snow_ground[None, :] - 10, 26, 16, 300)
wash(skyzone * reserve * np.clip(1.25 - Y / 760, .3, 1), .20, P['blue'], vary=.25, vscale=600)
for k, (bx, by, brx, bry, amt) in enumerate([(240, 120, 520, 230, .28), (980, 70, 640, 200, .22),
                                              (1420, 260, 420, 210, .2), (650, 360, 500, 150, .12)]):
    wash(soft(blob(bx, by, brx, bry, .22, k), 22, 18, 200) * skyzone * reserve, amt,
         P['blue'], vary=.45, vscale=220, edge=.55)
wash(soft(blob(1150, 330, 520, 160, .3, 9), 30, 14) * skyzone * reserve, .10, (0.95, 0.75, 0.45), vary=.4, edge=.3)

# ---------------- fir tree line, feathered into a mist band ----------------
far, near = np.zeros((H, W), bool), np.zeros((H, W), bool)
xs = np.arange(-40, W + 60, 36); xs = xs + rng.integers(-14, 14, len(xs))
for tx in xs:
    th = rng.uniform(70, 185) * (1.2 - 0.45 * tx / W)
    tb = snow_ground[int(np.clip(tx, 0, W - 1))] + 8
    tri = (Y < tb) & (Y > tb - th) & (np.abs(X - tx) < (Y - (tb - th)) * 0.32 + 2 * np.sin(Y / 7 + tx))
    (near if (tx < 300 or tx > 1150) else far).__ior__(tri)
mist = np.clip((snow_ground[None, :] - Y) / 60, 0, 1) ** .8       # trees dissolve into ground mist
wash(soft(far, 10, 8, 60) * reserve * mist, .55, P['fir'], vary=.5, vscale=150, edge=.2)
wash(soft(near, 4, 5, 50) * reserve * mist, .85, P['fir'], vary=.45, vscale=120, edge=.35)
wash(soft(near, 4, 5, 50) * reserve * mist, .2, P['umber'], vary=.7)
band = soft(np.abs(Y - snow_ground[None, :] + 8) < 22, 18, 10, 200)
wash(band * reserve, .12, P['blue'], vary=.4, edge=.2)

# ---------------- snowfield: few broad pale washes with pooled edges ----------------
ground = soft(Y > snow_ground[None, :] - 4, 6, 6)
for k, (bx, by, brx, bry, amt) in enumerate([(1250, 760, 700, 70, .12), (300, 1080, 600, 90, .07),
                                              (1100, 1050, 520, 60, .05), (900, 700, 600, 35, .07)]):
    wash(soft(blob(bx, by, brx, bry, .15, 20 + k), 10, 12, 220) * ground * behind, amt, P['blue'],
         vary=.35, vscale=260, edge=.6)
# distant fence: broken dry posts sinking into snow, sagging rail in pieces
for k, px in enumerate([1010, 1135, 1250, 1355, 1450, 1535]):
    pb = snow_ground[px] + 26 + k * 4; ph = 64 - k * 5; pw = 5.5 - k * .5
    post = (np.abs(X - px - (pb - Y) * .04) < pw) & (Y > pb - ph) & (Y < pb - 4 * np.sin(px))
    wash(soft(post, .9, 1.5, 15) * behind, 1.0, P['umber'], vary=.5, gran=.6)
    wash(soft(post & (X < px), .8, 1, 15) * behind, .5, P['blue'])
for seg in range(5):
    x0, x1 = [1010, 1135, 1250, 1355, 1450, 1535][seg:seg + 2]
    t = np.clip((X - x0) / (x1 - x0), 0, 1)
    ry = snow_ground[x0] + 2 + seg * 4 + 10 * np.sin(np.pi * t)
    rail = (np.abs(Y - ry) < 1.3) & (X > x0) & (X < x1) & (noise(40, 2, seed=30 + seg) > -.6)
    wash(soft(rail, .6, .6, 15) * behind, .7, P['umber'], vary=.5)

# ---------------- cast shadow (projected from the light, attached at the base) ----------------
Lh = np.array([-L[0], -L[2]]) / L[1]
ang = np.linspace(0, 2 * np.pi, 72)
pts = []
for hh in (0, h * .97 + dome_h):
    for a in ang:
        gx, gz = r * np.cos(a) + Lh[0] * hh, r * np.sin(a) + Lh[1] * hh
        pts.append((cx + gx, base + gz * e))
pts = np.array(pts); hull = pts[ConvexHull(pts).vertices]
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in hull], fill=1)
shadow = np.array(m).astype(bool) & (X > cx - r * 1.05)
taper = np.exp(-np.clip(X - cx, 0, None) / 650)
sh_cov = soft(shadow, 6, 7, 70) * behind * soft(Y > drift[None, :] - 30, 4, 3)
wash(sh_cov * (.45 + .7 * taper), .45, P['blue'], vary=.25, edge=.45)
# contact accent where snow meets the box
contact = np.exp(-((Y - drift[None, :] - 4) / 7) ** 2) * np.exp(-((X - cx) / (r * 1.25)) ** 6) * behind
wash(contact * np.clip(.55 + .6 * u, .2, 1.2), .55, P['blue'], vary=.3)
wash(soft(blob(cx - r * 1.5, drift[int(cx - r * 1.5)] + 16, 70, 10, .3, 40), 5, 3) * behind, .15, P['blue'], edge=.4)

lip = np.exp(-np.clip(Y - drift[None, :], 0, None) / 10) * (Y > drift[None, :] - 1) * np.exp(-((X - cx) / (r * 1.1)) ** 8)
wash(lip * np.clip(.35 + .75 * (u + 1) / 2, 0, 1) * behind, .5, P['blue'], vary=.3, edge=.3)
# ---------------- the mailbox ----------------
cov_box = soft(box, 1.3, 1.5, 40)
hl = np.exp(-((u + .62) / .14) ** 2)                        # reserved highlight on the lit turn
rim = np.clip((u - .72) / .28, 0, 1)
wash(cov_box * (1 - .78 * hl) * (1 - .3 * rim), .95, P['red'], vary=.18, vscale=200, edge=.15, gran=.12)
core = np.clip(1 - lam, 0, 1) ** 1.3 * (1 - .75 * np.clip((u - .72) / .28, 0, 1))   # dark core, rim reflected light
term = soft(box & (lam < .5 + .07 * noise(90, 2, seed=21)), 5, 4, 60) * cov_box
wash(term * core, .95, P['red'], vary=.3, vscale=140, edge=.45)
wash(term * core ** 1.6, .75, P['shade'], vary=.35, vscale=160)
for k, (gy, gh, gx0, gx1, amt) in enumerate([(top + 180, 150, -.15, .75, .35), (top + 360, 170, .05, .8, .3), (top + 90, 90, -.4, .35, .2)]):
    g = box & (Y > gy + arc) & (Y < gy + gh + arc + 14 * noise(80, 2, seed=50 + k)) & (u > gx0) & (u < gx1)
    wash(soft(g, 1.6, 4, 50) * cov_box, amt, P['red'], vary=.3, edge=.9)
refl = cov_box * np.clip((u - .74) / .14, 0, 1) * (1 - np.clip((u - .94) / .06, 0, 1)) * np.clip((Y - top) / h, .35, 1)
wash(refl, .55, P['blue'], vary=.3)
# details follow the cylinder's arcs
def ring(y0, half):
    return box & (np.abs(Y - (y0 + arc)) < half)
wash(soft(ring(top + 58, 9), 1.1, 1), .5, P['shade'], vary=.3)
wash(soft(ring(top + 46, 2) , .8, .6), .35, (1.0, 1.0, .8))          # lip catching a little cool light? keep subtle
slot = (np.abs(X - cx + 10) < r * .55) & (np.abs(Y - (top + 130 + arc * 1.6)) < 6.5)
wash(soft(slot, .8, .6, 20), 1.7, P['umber'], vary=.15)
wash(soft(slot & (Y < top + 126 + arc * 1.6), .6, .3), .9, (1.2, 1.2, 1.0), vary=.1)
plate = (np.abs(X - cx + 22) < r * .34) & (np.abs(Y - (top + 240 + arc * 1.6)) < 28)
wash(soft(plate, .8, .6), .18, P['umber'], vary=.3)
wash(soft(plate & ~(np.abs(Y - (top + 240 + arc * 1.6)) < 24) | plate & ~(np.abs(X - cx + 22) < r * .34 - 4), .5, .3), .5, P['umber'])
for k in range(3):
    wash(soft((np.abs(X - cx + 22) < r * .24 - k * 8) & (np.abs(Y - (top + 230 + k * 10 + arc * 1.6)) < 1.6), .6, .3), .75, P['umber'], vary=.2)
wash(cov_box * np.clip(1 - (drift[None, :] - Y) / 45, 0, 1), .55, P['shade'], vary=.3)   # snow shadow at the drift
# snow cap: soft left->right modelling, cool shadow under the overhang, no seam
capm = soft(snowcap, 1.2, 1.2, 30)
wash(capm * np.clip((X - cx + r * .1) / (r * 1.2), 0, 1) ** 1.2, .5, P['blue'], vary=.35, vscale=80, edge=.25)
wash(capm * np.exp(-((Y - cap_bot) / 9) ** 2), .25, P['blue'], vary=.3)
wash(cov_box * np.exp(-np.clip(Y - cap_bot, 0, None) / 14) * (Y > cap_bot - 2), .5, P['shade'], vary=.3)  # shadow cast by cap

# ---------------- grass tufts: grouped, varied weight ----------------
for gcx, n in [(cx - r * 1.9, 9), (cx + r * 1.7, 7), (cx + r * 3.3, 5), (cx - r * 3.4, 4)]:
    for k in range(n):
        gx = gcx + rng.normal(0, 22); gy = drift[int(gx)] + rng.uniform(8, 30)
        ln = rng.uniform(22, 78); lean = rng.normal(.1, .25); wd = rng.uniform(.8, 2.4)
        t = np.clip((gy - Y) / ln, 0, 1)
        stalk = (np.abs(X - (gx + lean * (gy - Y) + 6 * t ** 2 * lean * 3)) < wd * (1 - t) + .35) & (Y < gy) & (Y > gy - ln)
        wash(soft(stalk, .5, .4, 10), rng.uniform(.6, 1.2), P['umber'], vary=.4, gran=.3)

paper = np.array([0.985, 0.975, 0.95], np.float32) * (1 + 0.009 * paper_g[..., None])
img = np.clip(paper * np.exp(-absorb) * 255, 0, 255).astype(np.uint8)
out = sys.argv[1] if len(sys.argv) > 1 else 'mailbox.png'
Image.fromarray(img).save(out); print('saved', out)
