"""Bespoke scenes for "พี่ไม่ได้แพ้": a big-talking older guy (พี่ใหญ่) trash-talks a small kid (ไอ้น้อง),
then gets knocked silly by two punches. Setting: a Thai village dirt lot at dusk, temple roof and power lines behind.
"""
import math
from PIL import Image, ImageDraw
import cartoon_engine as ce

W, H = ce.W, ce.H
GROUND = 960

PEE = {  # the boaster: tall, mullet, leather jacket, sunglasses that glint
    "bodyStyle": "indie-tall", "skin": "#D9A07A", "skinShadow": "#C08660",
    "hairColor": "#1B1418", "hairHighlight": "#4A3A44", "hairStyle": "mullet-rock",
    "topColor": "#26222E", "topAccent": "#E9E2D6", "topStyle": "leather-jacket",
    "pantsColor": "#3A4E73", "shoeColor": "#6B3F22", "accessory": "sunglasses-glint",
    "outlineWidth": 4, "outlineColor": "#1A1010",
}
NONG = {  # the kid: small, spiky hair, red hoodie, headband
    "bodyStyle": "chibi-cute", "skin": "#F2C29A", "skinShadow": "#E0A983",
    "hairColor": "#2A1D16", "hairHighlight": "#5C4434", "hairStyle": "spiky-rock",
    "topColor": "#D7263D", "topAccent": "#FFE8D6", "topStyle": "hoodie",
    "pantsColor": "#2E3A4F", "shoeColor": "#F4F1EA", "accessory": "phakhaoma-headband",
    "outlineWidth": 4, "outlineColor": "#1A1010",
}


# ── backdrops (cached) ─────────────────────────────────────────────
def village_dusk():
    img = ce.make_gradient("#3B2A6B", "#E0705A", "#F6C26B")
    d = ImageDraw.Draw(img)
    ce.paste_glow(img, 560, 760, 260, "#FFD27A", 0.55)
    d.ellipse((500, 700, 620, 820), fill=ce.hex_rgba("#FFE3A0"))
    # far trees + temple roof silhouette
    for i, x in enumerate(range(-40, 760, 70)):
        r = 50 + (i * 17) % 30
        d.ellipse((x, 840 - r, x + r * 2, 840 + r), fill=ce.hex_rgba("#3E2F4F"))
    d.polygon([(90, 860), (170, 760), (250, 860)], fill=ce.hex_rgba("#5A3550"))
    d.polygon([(120, 800), (170, 700), (220, 800)], fill=ce.hex_rgba("#6B3B58"))
    d.line([(170, 700), (170, 660)], fill=ce.hex_rgba("#E8B44A"), width=5)
    # power pole + sagging lines
    d.rectangle((640, 560, 652, 900), fill=ce.hex_rgba("#2B2033"))
    d.rectangle((600, 590, 700, 600), fill=ce.hex_rgba("#2B2033"))
    for k in range(3):
        pts = [(x, 600 + k * 14 + 30 * math.sin(math.pi * x / 720)) for x in range(-10, 730, 20)]
        d.line(pts, fill=ce.hex_rgba("#2B2033"), width=2)
    # dirt lot
    d.rectangle((0, 860, W, H), fill=ce.hex_rgba("#B8794A"))
    d.polygon([(0, 860), (W, 860), (W, 900), (0, 930)], fill=ce.hex_rgba("#9C6240"))
    for i in range(40):
        x, y = (i * 97) % W, 900 + (i * 53) % 360
        d.ellipse((x, y, x + 10, y + 5), fill=ce.hex_rgba("#8E5838"))
    return img


def flat_burst(c1, c2, rays=18):
    img = ce.make_gradient(c1, c2, c1)
    d = ImageDraw.Draw(img)
    cx, cy = W / 2, 760
    for i in range(rays):
        a0, a1 = i * 2 * math.pi / rays, (i + .5) * 2 * math.pi / rays
        d.polygon([(cx, cy), (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)), (cx + 1600 * math.cos(a1), cy + 1600 * math.sin(a1))],
                  fill=ce.blend_opaque(c2, "#FFFFFF", .18))
    return img


def bg(ctx, key, fn):
    if key not in ctx["cache"]:
        ctx["cache"][key] = fn()
    return ctx["cache"][key].copy()


# ── small props ────────────────────────────────────────────────────
def arrow_up(img, x, y, h, prog, col="#3DDC84"):
    d = ImageDraw.Draw(img)
    top = y - max(80, h * prog)
    d.rectangle((x - 26, top + 40, x + 26, y), fill=ce.hex_rgba(col), outline=ce.hex_rgba("#14301F"), width=5)
    d.polygon([(x - 60, top + 44), (x, top - 30), (x + 60, top + 44)], fill=ce.hex_rgba(col), outline=ce.hex_rgba("#14301F"))


def impact_star(img, cx, cy, r, t, txt=None, fonts=None):
    d = ImageDraw.Draw(img)
    n = 12
    pts = []
    for i in range(n * 2):
        a = i * math.pi / n + t * 1.5
        rr = r if i % 2 == 0 else r * .55
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=ce.hex_rgba("#FFD23F"), outline=ce.hex_rgba("#1A1010"))
    if txt and fonts:
        f = fonts["vs"]
        d.text((cx, cy), txt, font=f, fill=ce.hex_rgba("#D7263D"), anchor="mm", stroke_width=4, stroke_fill=ce.hex_rgba("#FFFFFF"))


def dizzy_stars(img, cx, cy, t, n=4, r=70):
    d = ImageDraw.Draw(img)
    for i in range(n):
        a = t * 4 + i * 2 * math.pi / n
        ce.draw_star5(d, cx + r * math.cos(a), cy + r * .35 * math.sin(a), 18, ce.hex_rgba("#FFE066"), outline=ce.hex_rgba("#1A1010"), width=2)


def snowflakes(img, t, seed=3):
    def fn(d):
        for i in range(46):
            x = (i * 157 + seed * 31) % W + 20 * math.sin(t * 1.3 + i)
            y = (i * 89 + t * 120 * (1 + i % 3)) % H
            r = 4 + i % 4
            d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 245, 255, 210))
    ce.draw_overlay_layer(img, fn)


def bump(d, cx, cy, s):
    d.ellipse((cx - s, cy - s * 1.2, cx + s, cy + s * .2), fill=ce.hex_rgba("#F08A7E"), outline=ce.hex_rgba("#1A1010"), width=3)


def spit_drop(img, x, y):
    def fn(d):
        d.ellipse((x - 9, y - 9, x + 9, y + 12), fill=(210, 235, 255, 230), outline=(40, 60, 90, 255), width=2)
    ce.draw_overlay_layer(img, fn)


def char(img, x, dna, t, vocal, bass, s=1.0, y=GROUND, **kw):
    ce.draw_character(img, x=x, y=y, scale=s * 1.5, t=t, vocal=vocal, bass=bass, dna=dna, **kw)


# ── scenes ─────────────────────────────────────────────────────────
def render_scene(scene_id, lt, dur, t, vocal, bass, ctx):
    F = ctx["fonts"]
    k = ce.clamp(lt / max(.3, dur), 0, 1)

    if scene_id == "boss_walk_in":           # wide: the boaster strides into the lot at sunset
        img = bg(ctx, "village", village_dusk)
        x = ce.lerp(120, 250, ce.ease_out(min(1, lt / 1.6)))
        char(img, x, PEE, t, vocal, bass, 1.12, expr="smirk", pose="walk", singing=True)
        char(img, 560, NONG, t, vocal, bass, .78, expr="annoyed", pose="crossed-arms", flip_x=True)
        if lt > 1.3:
            ce.draw_bubble(img, 330, 470, "ทางของพี่!", F)
        return img

    if scene_id == "power_rising":           # boasting: a green arrow shoots up behind him
        img = bg(ctx, "burst_gold", lambda: flat_burst("#2B1E5C", "#F2A93B"))
        arrow_up(img, 560, 1000, 520, ce.ease_out(k))
        d = ImageDraw.Draw(img)
        for i in range(5):
            ce.draw_sparkle(d, 470 + 40 * i, 520 + 60 * math.sin(t * 3 + i), 14, ce.hex_rgba("#FFF6C8"))
        char(img, 260, PEE, t, vocal, bass, 1.2, expr="excited", pose="cheer", singing=True)
        return img

    if scene_id == "not_lose_just_soft":     # two-shot: he shrugs it off, the kid is unimpressed
        img = bg(ctx, "village", village_dusk)
        char(img, 210, PEE, t, vocal, bass, 1.1, expr="closed-smile", pose="shrug", singing=True)
        char(img, 540, NONG, t, vocal, bass, .82, expr="puffy-cheeks", pose="crossed-arms", flip_x=True)
        if lt > 1.6:
            ce.draw_bubble(img, 250, 500, "ออมให้นะ~", F, bg="#FFF4D6")
        return img

    if scene_id == "big_bro_warning":        # close-up: arms crossed, red warning glow
        img = bg(ctx, "warn", lambda: ce.make_gradient("#40122A", "#B0303A", "#2A0E1E"))
        ce.paste_glow(img, 360, 720, 330, "#FF5A4F", .45)
        char(img, 360, PEE, t, vocal, bass, 1.5, y=1020, expr="annoyed", pose="crossed-arms", singing=True)
        d = ImageDraw.Draw(img)
        d.polygon([(560, 470), (640, 610), (480, 610)], fill=ce.hex_rgba("#FFD23F"), outline=ce.hex_rgba("#1A1010"))
        d.text((560, 570), "!", font=F["vs"], fill=ce.hex_rgba("#1A1010"), anchor="mm")
        return img

    if scene_id == "laughing_at_kid":        # he laughs and waves the kid off
        img = bg(ctx, "village", village_dusk)
        bob = 8 * math.sin(t * 14)
        char(img, 260, PEE, t, vocal, bass, 1.12, y=GROUND + bob, expr="happy", pose="swipe-away", singing=True)
        char(img, 560, NONG, t, vocal, bass, .8, expr="sad", pose="idle", flip_x=True)
        d = ImageDraw.Draw(img)
        for i, s in enumerate(("ฮ่า", "ฮ่า")):
            d.text((150 + i * 120, 520 - 20 * i + 6 * math.sin(t * 9 + i)), s, font=F["vs"], fill=ce.hex_rgba("#FFE066"),
                   anchor="mm", stroke_width=4, stroke_fill=ce.hex_rgba("#1A1010"))
        return img

    if scene_id == "who_am_i_vs":            # the song's one face-off: boaster vs kid, snow for "จะหนาว"
        top = bg(ctx, "vs_top", lambda: ce.make_gradient("#1F2B6B", "#3D5AFE", "#1F2B6B"))
        char(top, 250, PEE, t, vocal, bass, .95, y=430, expr="smirk", pose="crossed-arms", singing=True)
        bot = bg(ctx, "vs_bot", lambda: ce.make_gradient("#6B1F2B", "#E53950", "#6B1F2B"))
        char(bot, 470, NONG, t, vocal, bass, .95, y=1000, expr="annoyed", pose="idle", flip_x=True)
        img = ce.draw_split_diagonal(top, bot, F, divider_color="#FFE066", badge_text="VS", t=lt)
        if lt > 1.6:
            snowflakes(img, t)
        return img

    if scene_id == "cant_beat_me":           # taunting dance; the kid is fuming
        img = bg(ctx, "village", village_dusk)
        char(img, 220, PEE, t, vocal, bass, 1.12, expr="mischievous", pose="dance", singing=True)
        char(img, 560, NONG, t, vocal, bass, .84, expr="scream", pose="scream", flip_x=True)
        d = ImageDraw.Draw(img)
        for i in range(3):   # steam puffs over the kid
            a = (t * 2 + i) % 1
            d.ellipse((540 + i * 24 - 10, 600 - a * 120, 560 + i * 24 + 10, 620 - a * 120), fill=ce.hex_rgba("#F5F5F5"), outline=ce.hex_rgba("#1A1010"), width=2)
        return img

    if scene_id == "spit_and_scoff":         # the kid spits "ถุย" and scoffs; the boaster is stunned
        img = bg(ctx, "village", village_dusk)
        char(img, 210, PEE, t, vocal, bass, 1.1, expr="shock-love" if lt < .9 else "annoyed", pose="idle")
        char(img, 520, NONG, t, vocal, bass, .9, expr="annoyed", pose="swipe-away", flip_x=True, singing=True)
        if lt < 1.2:
            x = ce.lerp(470, 300, min(1, lt / .5)); spit_drop(img, x, 760 - 60 * math.sin(min(1, lt / .5) * math.pi))
        if lt > 1.5:
            ce.draw_bubble(img, 520, 520, "นึกว่าเจ๋ง", F, bg="#FFFFFF", fg="#1A1010")
        return img

    if scene_id == "one_punch_more":         # action: punch impact, speedlines, a second punch
        img = bg(ctx, "punch", lambda: ce.make_gradient("#1A0E2E", "#5B2A86", "#1A0E2E"))
        ce.draw_speedlines(img, 360, 760, "#FFFFFF", "#FFD23F", t)
        hit2 = lt > 1.2
        char(img, 250, NONG, t, vocal, bass, .95, expr="excited", pose="cheer", singing=True)
        char(img, 520 + (30 if hit2 else 0), PEE, t, vocal, bass, 1.08, expr="scream", pose="scream", flip_x=True)
        impact_star(img, 420, 640, 110 + 10 * math.sin(t * 20), t, "ปั้ก!" if not hit2 else "อีกดอก!", F)
        return img

    if scene_id == "soft_like_jelly":        # the boaster wobbles like jelly; the kid pokes him
        img = bg(ctx, "village", village_dusk)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        char(layer, 420, PEE, t, vocal, bass, 1.0, expr="crying", pose="hands-chest")
        sq = 1 + .08 * math.sin(t * 16)
        jw, jh = int(W * sq), int(H / sq)
        jel = layer.resize((jw, jh))
        img.alpha_composite(jel, ((W - jw) // 2 + 60, int(H - jh - (H - jh) * 0)))
        char(img, 190, NONG, t, vocal, bass, .88, expr="mischievous", pose="finger-heart", singing=True)
        d = ImageDraw.Draw(img)
        d.text((450, 520), "ดึ๋ง~", font=F["vs"], fill=ce.hex_rgba("#7EE3FF"), anchor="mm", stroke_width=4, stroke_fill=ce.hex_rgba("#1A1010"))
        return img

    if scene_id == "hits_so_hard":           # KO: bump on the head, dizzy stars; the kid celebrates
        img = bg(ctx, "village", village_dusk)
        char(img, 470, PEE, t, vocal, bass, 1.1, expr="crying", pose="idle", singing=True)
        d = ImageDraw.Draw(img)
        bump(d, 485, 800, 30)
        dizzy_stars(img, 485, 770, t, r=110)
        char(img, 190, NONG, t, vocal, bass, .88, expr="happy", pose="cheer", flip_x=False)
        if lt > .9:
            ce.draw_bubble(img, 200, 560, "ตีจังเลย!", F, bg="#FFF4D6")
        return img

    return bg(ctx, "village", village_dusk)
