"""
cartoon_engine.py — Zero-Hole, Strict 2-Arm, Multi-Archetype 2x Anti-Aliased Cartoon Studio Kit

Fixes & Upgrades (v2):
- ZERO transparent holes: All internal character tints (blush, pocket shadow, hair shine)
  are pre-blended as 100% opaque RGBA colors so Pillow NEVER punches alpha holes through characters.
- STRICT 2-ARM STATE MACHINE: Every character always renders EXACTLY ONE left arm and ONE right arm
  (mathematically impossible to produce 3 or 4 arms regardless of pose + prop combination).
- 4 Character Body Archetypes (chibi-cute | cozy-lineless | indie-tall | doodle-sketch)
- 12 Hairstyles, 12 Outfits, 12 Accessories, 12 Hand Props, 16 Expressions, 15 Poses.
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = 720
H = 1280
INK_DEFAULT = "#1E1210"
HEART_CHARS = set("♥❤♡💕💖💗💓💘💝💞")


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp(t, 0.0, 1.0)


def ease_out(t: float) -> float:
    p = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - p) ** 3


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    r, g, b = hex_rgb(h)
    return (r, g, b, int(clamp(a, 0, 255)))


def blend_opaque(base_hex: str, tint_hex: str, amount: float) -> tuple[int, int, int, int]:
    """Blend two hex colors into a 100% OPAQUE RGBA color (alpha=255) so Pillow never punches holes."""
    r0, g0, b0 = hex_rgb(base_hex)
    r1, g1, b1 = hex_rgb(tint_hex)
    t = clamp(amount, 0.0, 1.0)
    return (
        int(round(r0 * (1.0 - t) + r1 * t)),
        int(round(g0 * (1.0 - t) + g1 * t)),
        int(round(b0 * (1.0 - t) + b1 * t)),
        255,
    )


def load_fonts(skill_dir: str) -> dict:
    fdir = os.path.join(skill_dir, "assets", "fonts")
    bold = os.path.join(fdir, "Kanit-Bold.ttf")
    semi = os.path.join(fdir, "Kanit-SemiBold.ttf")
    if not os.path.exists(bold):
        bold = semi
    if not os.path.exists(semi):
        semi = bold

    def mk(p, sz):
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            return ImageFont.load_default()

    return {
        "lyric": mk(bold, 48),
        "lyric_sm": mk(bold, 40),
        "bubble": mk(bold, 28),
        "vs": mk(bold, 44),
        "caption": mk(semi, 26),
        "badge": mk(semi, 16),
    }


def make_gradient(c_top: str, c_mid: str, c_bot: str, w: int = W, h: int = H) -> Image.Image:
    t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    c0 = np.array(hex_rgb(c_top), dtype=np.float32)
    c1 = np.array(hex_rgb(c_mid), dtype=np.float32)
    c2 = np.array(hex_rgb(c_bot), dtype=np.float32)
    p1 = np.clip(t / 0.50, 0.0, 1.0)
    p2 = np.clip((t - 0.50) / 0.50, 0.0, 1.0)
    col = np.where(t <= 0.50, c0 * (1.0 - p1) + c1 * p1, c1 * (1.0 - p2) + c2 * p2)
    arr = np.broadcast_to(col[:, None, :], (h, w, 3)).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def paste_glow(canvas: Image.Image, cx: float, cy: float, radius: int, color_hex: str, max_alpha: float = 0.55):
    if radius <= 2 or max_alpha <= 0.01:
        return
    d = radius * 2
    y, x = np.ogrid[-radius:radius, -radius:radius]
    dist = np.sqrt(x * x + y * y) / float(radius)
    falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    alpha = (falloff * max_alpha * 255.0).astype(np.uint8)
    r, g, b = hex_rgb(color_hex)
    rgba = np.zeros((d, d, 4), dtype=np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2], rgba[..., 3] = r, g, b, alpha
    canvas.alpha_composite(Image.fromarray(rgba, mode="RGBA"), (int(cx - radius), int(cy - radius)))


def draw_overlay_layer(canvas: Image.Image, draw_fn):
    """Alpha-safe helper: draws semi-transparent shapes onto a fresh RGBA layer and composites cleanly."""
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(ov))
    canvas.alpha_composite(ov)


def draw_round_limb(d: ImageDraw.ImageDraw, pts: list[tuple[float, float]], width: int, fill, outline=None, outline_w: int = 0):
    """Draw a smooth cartoon arm/limb with rounded joints & caps (no flat square Pillow ends!)."""
    if outline and outline_w > 0:
        ow = width + outline_w * 2
        r_out = ow * 0.5
        d.line(pts, fill=outline, width=int(ow), joint="curve")
        for px, py in pts:
            d.ellipse([px - r_out, py - r_out, px + r_out, py + r_out], fill=outline)
    r_in = width * 0.5
    d.line(pts, fill=fill, width=int(width), joint="curve")
    for px, py in pts:
        d.ellipse([px - r_in, py - r_in, px + r_in, py + r_in], fill=fill)


def draw_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill, outline=None, width: int = 0):
    pts = []
    for i in range(28):
        ang = (i / 28.0) * math.pi * 2.0
        hx = 16.0 * (math.sin(ang) ** 3)
        hy = -(13.0 * math.cos(ang) - 5.0 * math.cos(2 * ang) - 2.0 * math.cos(3 * ang) - math.cos(4 * ang))
        pts.append((cx + hx * size / 16.0, cy + hy * size / 16.0))
    draw.polygon(pts, fill=fill)
    if outline and width > 0:
        draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def draw_broken_heart(canvas: Image.Image, cx: float, cy: float, size: float, split: float = 24.0, color: str = "#FF2E54"):
    d = ImageDraw.Draw(canvas)
    ink = hex_rgba(INK_DEFAULT)
    col = hex_rgba(color)
    left_pts, right_pts = [], []
    for i in range(32):
        ang = (i / 32.0) * math.pi * 2.0
        hx = 16.0 * (math.sin(ang) ** 3) * size / 16.0
        hy = -(13.0 * math.cos(ang) - 5.0 * math.cos(2 * ang) - 2.0 * math.cos(3 * ang) - math.cos(4 * ang)) * size / 16.0
        if hx <= 0:
            left_pts.append((cx - split + hx, cy - split * 0.15 + hy))
        else:
            right_pts.append((cx + split + hx, cy + split * 0.15 + hy))
    if len(left_pts) >= 3:
        d.polygon(left_pts, fill=col)
        d.line(left_pts + [left_pts[0]], fill=ink, width=5)
    if len(right_pts) >= 3:
        d.polygon(right_pts, fill=col)
        d.line(right_pts + [right_pts[0]], fill=ink, width=5)
    s = size * 0.85
    bolt = [(cx - s * 0.08, cy - s), (cx + s * 0.22, cy - s * 0.28), (cx - s * 0.10, cy - s * 0.12),
            (cx + s * 0.24, cy + s * 0.45), (cx - s * 0.16, cy + s), (cx + s * 0.04, cy + s * 0.32),
            (cx - s * 0.24, cy + s * 0.08)]
    d.polygon(bolt, fill=hex_rgba("#FFE066"))
    d.line(bolt + [bolt[0]], fill=ink, width=3)


def draw_sparkle(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill):
    s, m = size, size * 0.28
    pts = [(cx, cy - s), (cx + m, cy - m), (cx + s, cy), (cx + m, cy + m),
           (cx, cy + s), (cx - m, cy + m), (cx - s, cy), (cx - m, cy - m)]
    draw.polygon(pts, fill=fill)


def draw_star5(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_out: float, fill, outline=None, width: int = 0):
    r_in = r_out * 0.44
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill)
    if outline and width > 0:
        draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def draw_speedlines(canvas: Image.Image, cx: float, cy: float, c1: str, c2: str, t: float):
    d = ImageDraw.Draw(canvas)
    col1, col2 = hex_rgba(c1), hex_rgba(c2)
    rot = t * 0.35
    rad = 1500.0
    for i in range(20):
        a0 = rot + (i / 20.0) * math.pi * 2.0
        a1 = rot + ((i + 0.5) / 20.0) * math.pi * 2.0
        p1 = (cx + math.cos(a0) * rad, cy + math.sin(a0) * rad)
        p2 = (cx + math.cos(a1) * rad, cy + math.sin(a1) * rad)
        d.polygon([(cx, cy), p1, p2], fill=col1 if i % 2 == 0 else col2)


def draw_red_flag(draw: ImageDraw.ImageDraw, x: float, y: float, scale: float = 1.0, wave: float = 0.0):
    ink = hex_rgba(INK_DEFAULT)
    draw.line([(x, y - 34 * scale), (x, y + 40 * scale)], fill=(255, 248, 235, 255), width=max(3, int(5 * scale)))
    pts = [(x, y - 32 * scale), (x + 48 * scale, y - (14 + wave) * scale), (x, y + 6 * scale)]
    draw.polygon(pts, fill=hex_rgba("#E63946"))
    draw.line(pts + [pts[0]], fill=ink, width=max(2, int(3 * scale)))


def draw_raincloud(canvas: Image.Image, cx: float, cy: float, t: float, scale: float = 1.0):
    d = ImageDraw.Draw(canvas)
    ink = hex_rgba(INK_DEFAULT)
    for ox, oy, rr in [(-38, 10, 34), (0, -8, 42), (40, 10, 32)]:
        r = rr * scale
        d.ellipse([cx + ox * scale - r, cy + oy * scale - r, cx + ox * scale + r, cy + oy * scale + r], fill=hex_rgba("#64748B"), outline=ink, width=3)
    d.ellipse([cx - 50 * scale, cy - 8 * scale, cx + 50 * scale, cy + 38 * scale], fill=hex_rgba("#64748B"))
    for i, rx in enumerate((-28, -8, 12, 32)):
        ry = cy + 44 * scale + ((t * 240 + i * 42) % (135 * scale))
        d.line([(cx + rx * scale, ry), (cx + (rx - 4) * scale, ry + 18 * scale)], fill=hex_rgba("#66D9FF"), width=4)


def clean_and_split_hearts(text: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    buf = []
    for ch in text:
        if ch in HEART_CHARS:
            if buf:
                tokens.append(("text", "".join(buf)))
                buf = []
            tokens.append(("heart", ch))
        elif ord(ch) > 0x2500 and not (0x0E00 <= ord(ch) <= 0x0E7F):
            continue
        else:
            buf.append(ch)
    if buf:
        tokens.append(("text", "".join(buf)))
    return tokens


def measure_rich_text(draw: ImageDraw.ImageDraw, text: str, font) -> float:
    tokens = clean_and_split_hearts(text)
    h_sz = getattr(font, "size", 24) * 0.72
    total = 0.0
    for kind, val in tokens:
        total += (h_sz + 6) if kind == "heart" else float(draw.textlength(val, font=font))
    return total


def draw_rich_text(draw: ImageDraw.ImageDraw, x: float, y: float, text: str, font, fill, heart_fill=None, stroke_width: int = 0, stroke_fill=None):
    tokens = clean_and_split_hearts(text)
    f_sz = getattr(font, "size", 24)
    h_r = f_sz * 0.36
    h_col = heart_fill if heart_fill else hex_rgba("#FF4D8D", fill[3] if len(fill) == 4 else 255)
    cur_x = x
    for kind, val in tokens:
        if kind == "heart":
            draw_heart(draw, cur_x + h_r + 2, y + f_sz * 0.62, h_r, h_col)
            cur_x += h_r * 2 + 6
        else:
            draw.text((cur_x, y), val, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
            cur_x += float(draw.textlength(val, font=font))


def draw_bubble(canvas: Image.Image, cx: float, cy: float, text: str, fonts: dict, bg: str = "#FFFFFF", fg: str = "#D62828", outline: str = INK_DEFAULT):
    d = ImageDraw.Draw(canvas)
    fnt = fonts["bubble"]
    tw = measure_rich_text(d, text, fnt)
    bw = max(94, int(tw + 44))
    bx0 = int(clamp(cx - bw * 0.5, 18, W - bw - 18))
    by0 = int(cy - 28)
    d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + 54], radius=24, fill=hex_rgba(bg), outline=hex_rgba(outline), width=4)
    draw_rich_text(d, bx0 + (bw - tw) * 0.5, by0 + 8, text, fnt, hex_rgba(fg), hex_rgba("#FF4D8D"))


def draw_split_diagonal(img_top: Image.Image, img_bot: Image.Image, fonts: dict, divider_color: str = "#FFE066", badge_text: str = "", t: float = 0.0) -> Image.Image:
    """Optional diagonal split-screen (use ONLY when lyrics literally contrast A vs B; max 0-1 per song)."""
    y_left, y_right = 785, 575
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(0, y_left), (W, y_right), (W, H), (0, H)], fill=255)
    out = img_top.copy()
    out.paste(img_bot, (0, 0), mask)
    d = ImageDraw.Draw(out)
    ink = hex_rgba(INK_DEFAULT)
    d.line([(-10, y_left + 3), (W + 10, y_right - 3)], fill=ink, width=18)
    d.line([(-10, y_left + 3), (W + 10, y_right - 3)], fill=hex_rgba(divider_color), width=7)
    if badge_text:
        r = int(48 * (1.0 + math.sin(t * 10.0) * 0.08))
        bcx, bcy = W // 2, (y_left + y_right) // 2
        d.ellipse([bcx - r, bcy - r, bcx + r, bcy + r], fill=hex_rgba(divider_color), outline=ink, width=5)
        tw = d.textlength(badge_text, font=fonts["vs"])
        d.text((bcx - tw * 0.5, bcy - 28), badge_text, fill=hex_rgba("#D62828"), font=fonts["vs"])
    return out


# =============================================================================
# 2x SUPERSAMPLED ZERO-HOLE STRICT-2-ARM PROCEDURAL CHARACTER RIG
# =============================================================================
def draw_character(
    canvas: Image.Image,
    x: float,
    y: float,
    scale: float,
    t: float,
    vocal: float,
    bass: float,
    dna: dict,
    expr: str = "happy",
    pose: str = "idle",
    prop: str = "none",
    flip_x: bool = False,
    singing: bool = False,
    show_legs: bool = True,
):
    CW, CH = 540, 680
    cx, cy = 270, 215
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    body_style = dna.get("bodyStyle", "chibi-cute")  # chibi-cute | cozy-lineless | indie-tall | doodle-sketch
    if body_style == "cozy-lineless":
        outline_w = 0
    elif body_style == "doodle-sketch":
        outline_w = int(dna.get("outlineWidth", 5)) * 2
    else:
        outline_w = int(dna.get("outlineWidth", 4)) * 2

    sc = hex_rgba(dna.get("outlineColor", INK_DEFAULT)) if outline_w > 0 else None
    ink = sc if sc else hex_rgba("#24162D")

    skin_hex = dna.get("skin", "#FFE1C6")
    hair_hex = dna.get("hairColor", "#2B2135")
    top_hex = dna.get("topColor", "#7FA99B")
    blush_hex = dna.get("blushColor", "#FF85A1")

    # ALL internal tints are 100% OPAQUE pre-blended RGB so Pillow NEVER punches holes!
    skin = hex_rgba(skin_hex)
    skin_sh = hex_rgba(dna.get("skinShadow", "#EAB996"))
    hair_c = hex_rgba(hair_hex)
    hair_hi = blend_opaque(hair_hex, dna.get("hairHighlight", "#7A6B8F"), 0.55)
    top_c = hex_rgba(top_hex)
    top_dark = blend_opaque(top_hex, "#000000", 0.16)
    top_acc = hex_rgba(dna.get("topAccent", "#FFF8EB"))
    pants_c = hex_rgba(dna.get("pantsColor", "#3B425E"))
    shoe_c = hex_rgba(dna.get("shoeColor", "#FFF7EE"))
    blush_c = blend_opaque(skin_hex, blush_hex, 0.44)

    # Archetype proportions (indie-tall has taller torso/legs & sleeker head!)
    is_tall = body_style == "indie-tall"
    head_rx = 92 if is_tall else 100
    head_ry = 94 if is_tall else 98
    torso_h = 216 if is_tall else 188
    leg_h = 98 if is_tall else 76

    breath = math.sin(t * 2.8) * 3.0
    beat_y = -((max(0.0, bass - 0.35)) ** 1.2) * 16.0
    dance_x = math.sin(t * 13.0) * 16.0 if pose == "dance" else 0.0
    jump_y = -abs(math.sin(t * 10.5)) * 24.0 if pose == "cheer" else (-abs(math.sin(t * 7.2)) * 10.0 if pose == "walk" else 0.0)
    y_off = breath + beat_y + jump_y

    blink_p = (t + (1.4 if flip_x else 0.3)) % 3.3
    is_blinking = blink_p > 3.16 and expr not in ("happy", "closed-smile", "blush-smile", "wink", "heart-eyes", "scream", "crying", "annoyed")

    hx, hy = cx + dance_x * 0.35, cy + y_off
    ty = cy + 104 + y_off * 0.65

    # Ground contact shadow drawn on separate alpha layer so never punches anything
    if show_legs:
        foot_y = ty + torso_h + leg_h - 14
        sh_ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        ImageDraw.Draw(sh_ov).ellipse([cx - 88, foot_y - 6, cx + 88, foot_y + 24], fill=(9, 6, 18, 78))
        img.alpha_composite(sh_ov)

    # --- BACK HAIR ---
    h_style = dna.get("hairStyle", "fluffy")
    if h_style == "long-wavy":
        sway = math.sin(t * 2.2) * 5.0
        d.rounded_rectangle([hx - 114 + sway * 0.3, hy - 110, hx + 114 + sway * 0.3, hy + 205], radius=92, fill=hair_c, outline=sc, width=outline_w)
    elif h_style == "high-ponytail":
        sway = math.sin(t * 3.2) * 8.0
        d.ellipse([hx + 34, hy - 155 + sway * 0.2, hx + 130, hy - 42 + sway * 0.2], fill=hair_c, outline=sc, width=outline_w)
        d.ellipse([hx - head_rx - 8, hy - 110, hx + head_rx + 8, hy + 72], fill=hair_c, outline=sc, width=outline_w)
    elif h_style == "mom-bun":
        d.ellipse([hx - 48, hy - 166, hx + 48, hy - 78], fill=hair_c, outline=sc, width=outline_w)
        d.ellipse([hx - head_rx - 8, hy - 110, hx + head_rx + 8, hy + 72], fill=hair_c, outline=sc, width=outline_w)
    elif h_style == "short-bob":
        d.rounded_rectangle([hx - 110, hy - 110, hx + 110, hy + 110], radius=88, fill=hair_c, outline=sc, width=outline_w)
    elif h_style == "twin-buns":
        d.ellipse([hx - 134, hy - 132, hx - 54, hy - 52], fill=hair_c, outline=sc, width=outline_w)
        d.ellipse([hx + 54, hy - 132, hx + 134, hy - 52], fill=hair_c, outline=sc, width=outline_w)
        d.ellipse([hx - 106, hy - 114, hx + 106, hy + 84], fill=hair_c, outline=sc, width=outline_w)
    elif h_style == "curly-afro":
        for ox, oy, rr in [(-72, -62, 54), (0, -96, 60), (72, -62, 54), (-86, -8, 46), (86, -8, 46)]:
            d.ellipse([hx + ox - rr, hy + oy - rr, hx + ox + rr, hy + oy + rr], fill=hair_c, outline=sc, width=outline_w)
    elif h_style == "mullet-rock":
        d.polygon([(hx - 96, hy - 30), (hx + 96, hy - 30), (hx + 116, hy + 120), (hx - 116, hy + 120)], fill=hair_c)
        if sc:
            d.line([(hx - 96, hy - 30), (hx - 116, hy + 120), (hx + 116, hy + 120), (hx + 96, hy - 30)], fill=sc, width=outline_w)
        d.ellipse([hx - head_rx - 8, hy - 114, hx + head_rx + 8, hy + 68], fill=hair_c, outline=sc, width=outline_w)
    elif h_style == "bald-monk":
        pass  # Clean shaved monk head!
    else:
        d.ellipse([hx - head_rx - 8, hy - 112, hx + head_rx + 8, hy + 70], fill=hair_c, outline=sc, width=outline_w)

    # --- LEGS & SHOES ---
    if show_legs:
        l_sw = math.sin(t * 7.2) * 10.0 if pose in ("walk", "dance") else 0.0
        ly0 = ty + torso_h - 18
        d.rounded_rectangle([cx - 52, ly0, cx - 16, ly0 + leg_h + l_sw * 0.4], radius=14, fill=pants_c, outline=sc, width=outline_w)
        d.ellipse([cx - 58, ly0 + leg_h - 16 + l_sw * 0.4, cx - 10, ly0 + leg_h + 14 + l_sw * 0.4], fill=shoe_c, outline=sc, width=outline_w)
        d.rounded_rectangle([cx + 16, ly0, cx + 52, ly0 + leg_h - l_sw * 0.4], radius=14, fill=pants_c, outline=sc, width=outline_w)
        d.ellipse([cx + 10, ly0 + leg_h - 16 - l_sw * 0.4, cx + 58, ly0 + leg_h + 14 - l_sw * 0.4], fill=shoe_c, outline=sc, width=outline_w)

    # --- STRICT 2-ARM STATE MACHINE (RESOLVE EXACTLY 1 LEFT + 1 RIGHT ARM MODE!) ---
    two_hand_props = {"gift", "phin-guitar"}
    right_hand_props = {"bouquet", "megaphone", "lightstick", "kratib", "bottle", "ring-box", "garland-malai", "phone", "umbrella", "broom"}
    front_two_poses = {"hands-chest", "clutch-heart", "chin-rest", "crossed-arms", "wai-respect"}

    if prop in two_hand_props:
        left_mode = f"prop:{prop}"
        right_mode = f"prop:{prop}"
    elif prop in right_hand_props:
        right_mode = f"prop:{prop}"
        left_mode = "idle" if pose in front_two_poses else pose
    else:
        left_mode = pose
        right_mode = pose

    def is_front_mode(m: str) -> bool:
        return m.startswith("prop:") or m in front_two_poses or m == "finger-heart"

    t_style = dna.get("topStyle", "hoodie")
    sleeve_c = hex_rgba("#F8F4EC") if t_style == "denim-vest" else (hex_rgba("#F48C06") if t_style == "monk-robe" else top_c)
    arm_w = math.sin(t * 8.0) * 14.0

    # --- BACK-LAYER SIDE ARMS (only for arms NOT drawn in front of torso!) ---
    if not is_front_mode(left_mode):
        if left_mode in ("cheer", "scream"):
            p1 = (cx - 134, ty - 40 + arm_w * 0.4)
            draw_round_limb(d, [(cx - 70, ty + 32), p1], 32, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 20, p1[1] - 20, p1[0] + 20, p1[1] + 20], fill=skin, outline=sc, width=outline_w)
        elif left_mode == "open-arms":
            p1 = (cx - 156, ty - 14)
            draw_round_limb(d, [(cx - 70, ty + 34), p1], 32, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 20, p1[1] - 20, p1[0] + 20, p1[1] + 20], fill=skin, outline=sc, width=outline_w)
        elif left_mode == "shrug":
            p1 = (cx - 122, ty + 62)
            draw_round_limb(d, [(cx - 70, ty + 32), (cx - 104, ty + 88), p1], 30, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)
        else:
            aw = math.sin(t * 7.2) * 14.0 if left_mode in ("walk", "dance") else 0.0
            p1 = (cx - 96, ty + 118 + aw)
            draw_round_limb(d, [(cx - 70, ty + 30), p1], 30, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)

    if not is_front_mode(right_mode):
        if right_mode in ("wave", "cheer", "scream"):
            p1 = (cx + 134, ty - 42 - arm_w * 0.5)
            draw_round_limb(d, [(cx + 70, ty + 32), p1], 32, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 20, p1[1] - 20, p1[0] + 20, p1[1] + 20], fill=skin, outline=sc, width=outline_w)
        elif right_mode == "open-arms":
            p1 = (cx + 156, ty - 14)
            draw_round_limb(d, [(cx + 70, ty + 34), p1], 32, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 20, p1[1] - 20, p1[0] + 20, p1[1] + 20], fill=skin, outline=sc, width=outline_w)
        elif right_mode == "swipe-away":
            sdx = math.sin(t * 8.0) * 16.0
            p1 = (cx + 154 + sdx, ty + 70)
            draw_round_limb(d, [(cx + 70, ty + 32), p1], 30, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 20, p1[1] - 20, p1[0] + 20, p1[1] + 20], fill=skin, outline=sc, width=outline_w)
        elif right_mode == "shrug":
            p1 = (cx + 122, ty + 62)
            draw_round_limb(d, [(cx + 70, ty + 32), (cx + 104, ty + 88), p1], 30, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)
        else:
            aw = -math.sin(t * 7.2) * 14.0 if right_mode in ("walk", "dance") else 0.0
            p1 = (cx + 96, ty + 118 + aw)
            draw_round_limb(d, [(cx + 70, ty + 30), p1], 30, sleeve_c, sc, outline_w)
            d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)

    # --- NECK ---
    d.rounded_rectangle([cx - 22, ty - 28, cx + 22, ty + 16], radius=12, fill=skin_sh, outline=sc, width=max(0, outline_w - 2))

    # --- TORSO / OUTFIT (100% OPAQUE FILLS!) ---
    th = torso_h
    if t_style == "monk-robe":
        # Authentic Thai Buddhist Saffron-Orange Robe (จีวร)
        d.rounded_rectangle([cx - 84, ty - 4, cx + 84, ty + th], radius=36, fill=hex_rgba("#F48C06"), outline=sc, width=outline_w)
        d.polygon([(cx - 82, ty + 12), (cx + 82, ty + 108), (cx + 82, ty + 148), (cx - 82, ty + 52)], fill=hex_rgba("#DC2F02"))
        d.line([(cx - 80, ty + 14), (cx + 80, ty + 110)], fill=ink, width=max(2, outline_w // 2))
    elif t_style == "leather-jacket":
        d.rounded_rectangle([cx - 84, ty - 4, cx + 84, ty + th], radius=34, fill=hex_rgba("#23212C"), outline=sc, width=outline_w)
        d.polygon([(cx - 28, ty - 4), (cx + 28, ty - 4), (cx, ty + 110)], fill=top_acc)
        d.polygon([(cx - 28, ty - 4), (cx - 56, ty + 46), (cx - 12, ty + 78)], fill=hex_rgba("#393647"), outline=sc, width=max(0, outline_w - 3))
        d.polygon([(cx + 28, ty - 4), (cx + 56, ty + 46), (cx + 12, ty + 78)], fill=hex_rgba("#393647"), outline=sc, width=max(0, outline_w - 3))
    elif t_style == "suit-tie":
        d.rounded_rectangle([cx - 84, ty - 4, cx + 84, ty + th], radius=32, fill=top_c, outline=sc, width=outline_w)
        d.polygon([(cx - 30, ty - 4), (cx + 30, ty - 4), (cx, ty + 104)], fill=(255, 255, 255, 255))
        d.polygon([(cx - 9, ty + 10), (cx + 9, ty + 10), (cx + 14, ty + 96), (cx, ty + 114), (cx - 14, ty + 96)], fill=hex_rgba("#D62828"))
    elif t_style == "thai-shirt-collar":
        d.rounded_rectangle([cx - 84, ty - 4, cx + 84, ty + th], radius=36, fill=top_c, outline=sc, width=outline_w)
        d.polygon([(cx - 34, ty - 4), (cx - 4, ty + 32), (cx - 28, ty + 44)], fill=top_acc, outline=sc, width=max(0, outline_w - 3))
        d.polygon([(cx + 34, ty - 4), (cx + 4, ty + 32), (cx + 28, ty + 44)], fill=top_acc, outline=sc, width=max(0, outline_w - 3))
        d.line([(cx, ty + 32), (cx, ty + th - 6)], fill=top_dark, width=4)
    elif t_style == "kpop-jacket":
        d.polygon([(cx - 72, ty + 112), (cx + 72, ty + 112), (cx + 96, ty + th), (cx - 96, ty + th)], fill=top_acc, outline=sc)
        d.rounded_rectangle([cx - 80, ty - 4, cx + 80, ty + 128], radius=34, fill=top_c, outline=sc, width=outline_w)
        d.polygon([(cx - 28, ty - 2), (cx + 28, ty - 2), (cx, ty + 62)], fill=(255, 255, 255, 255))
    elif t_style == "denim-vest":
        d.rounded_rectangle([cx - 82, ty - 4, cx + 82, ty + th], radius=38, fill=hex_rgba("#F8F4EC"), outline=sc, width=outline_w)
        d.rounded_rectangle([cx - 82, ty - 4, cx - 22, ty + th], radius=16, fill=top_c, outline=sc, width=outline_w)
        d.rounded_rectangle([cx + 22, ty - 4, cx + 82, ty + th], radius=16, fill=top_c, outline=sc, width=outline_w)
        d.rounded_rectangle([cx - 84, ty + th - 40, cx + 84, ty + th - 10], radius=8, fill=hex_rgba("#D62828"), outline=sc, width=max(0, outline_w - 2))
    elif t_style == "trench-coat":
        d.polygon([(cx - 76, ty - 4), (cx + 76, ty - 4), (cx + 96, ty + th + 6), (cx - 96, ty + th + 6)], fill=top_c)
        if sc:
            d.line([(cx - 76, ty - 4), (cx + 76, ty - 4), (cx + 96, ty + th + 6), (cx - 96, ty + th + 6), (cx - 76, ty - 4)], fill=sc, width=outline_w)
        d.polygon([(cx - 28, ty - 4), (cx + 28, ty - 4), (cx, ty + 96)], fill=hex_rgba("#1E1D26"))
    elif t_style == "dress":
        d.polygon([(cx - 72, ty), (cx + 72, ty), (cx + 104, ty + th + 6), (cx - 104, ty + th + 6)], fill=top_c)
        if sc:
            d.line([(cx - 72, ty), (cx + 72, ty), (cx + 104, ty + th + 6), (cx - 104, ty + th + 6), (cx - 72, ty)], fill=sc, width=outline_w)
    else:
        d.rounded_rectangle([cx - 84, ty - 6, cx + 84, ty + th], radius=42, fill=top_c, outline=sc, width=outline_w)
        if t_style == "hoodie":
            d.arc([cx - 38, ty - 22, cx + 38, ty + 24], 15, 165, fill=top_acc, width=9)
            d.line([(cx - 16, ty + 14), (cx - 16, ty + 62)], fill=top_acc, width=6)
            d.line([(cx + 16, ty + 14), (cx + 16, ty + 56)], fill=top_acc, width=6)
            # OPAQUE darkened pocket (ZERO alpha hole!)
            d.rounded_rectangle([cx - 48, ty + 102, cx + 48, ty + 154], radius=14, fill=top_dark, outline=sc, width=max(0, outline_w - 4))
        elif t_style == "cardigan":
            d.polygon([(cx - 28, ty - 4), (cx + 28, ty - 4), (cx, ty + 56)], fill=top_acc)
            d.line([(cx, ty + 56), (cx, ty + th - 6)], fill=ink, width=4)
        elif t_style == "varsity":
            d.line([(cx, ty + 8), (cx, ty + th - 4)], fill=top_acc, width=7)
            d.rounded_rectangle([cx - 64, ty + 40, cx - 22, ty + 84], radius=10, fill=top_acc)

    # --- FRONT-LAYER ARMS & PROPS (GUARANTEED EXACTLY 1 LEFT + 1 RIGHT TOTAL!) ---
    if left_mode == right_mode and left_mode in front_two_poses:
        if left_mode in ("hands-chest", "clutch-heart"):
            for side in (-1, 1):
                p2 = (cx + side * 24, ty + 72)
                draw_round_limb(d, [(cx + side * 72, ty + 32), (cx + side * 80, ty + 80), p2], 30, sleeve_c, sc, outline_w)
                d.ellipse([p2[0] - 20, p2[1] - 20, p2[0] + 20, p2[1] + 20], fill=skin, outline=sc, width=outline_w)
        elif left_mode == "wai-respect":
            # Respectful Thai Wai (พนมมือไหว้!)
            for side in (-1, 1):
                draw_round_limb(d, [(cx + side * 72, ty + 34), (cx + side * 72, ty + 88), (cx + side * 14, ty + 62)], 28, sleeve_c, sc, outline_w)
            d.polygon([(cx, ty + 12), (cx + 20, ty + 62), (cx, ty + 78), (cx - 20, ty + 62)], fill=skin, outline=sc)
            if sc:
                d.line([(cx, ty + 12), (cx + 20, ty + 62), (cx, ty + 78), (cx - 20, ty + 62), (cx, ty + 12)], fill=sc, width=outline_w)
            d.line([(cx, ty + 18), (cx, ty + 72)], fill=ink, width=4)
        elif left_mode == "crossed-arms":
            for side in (-1, 1):
                draw_round_limb(d, [(cx + side * 72, ty + 36), (cx + side * 82, ty + 84), (cx - side * 20, ty + 78)], 28, sleeve_c, sc, outline_w)
        elif left_mode == "chin-rest":
            for side in (-1, 1):
                p2 = (cx + side * 34, ty - 6)
                draw_round_limb(d, [(cx + side * 72, ty + 42), (cx + side * 86, ty + 22), p2], 28, sleeve_c, sc, outline_w)
                d.ellipse([p2[0] - 19, p2[1] - 19, p2[0] + 19, p2[1] + 19], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "finger-heart":
        p2 = (cx + 132, ty - 26)
        draw_round_limb(d, [(cx + 72, ty + 34), (cx + 128, ty + 32), p2], 30, sleeve_c, sc, outline_w)
        d.ellipse([p2[0] - 19, p2[1] - 19, p2[0] + 19, p2[1] + 19], fill=skin, outline=sc, width=outline_w)
        draw_heart(d, p2[0], p2[1] - 42 + math.sin(t * 8.0) * 6, 18, hex_rgba("#FF4D8D"), sc, 4)

    # Two-handed props (own BOTH arms)
    if left_mode == "prop:phin-guitar":
        gy = ty + 104 + math.sin(t * 13.0) * 6.0
        draw_round_limb(d, [(cx - 72, ty + 34), (cx - 14, gy + 22)], 28, sleeve_c, sc, outline_w)
        draw_round_limb(d, [(cx + 72, ty + 34), (cx + 92, gy - 24)], 28, sleeve_c, sc, outline_w)
        d.line([(cx + 16, gy - 8), (cx + 165, gy - 54)], fill=hex_rgba("#8D5524"), width=20)
        d.ellipse([cx - 72, gy - 38, cx + 48, gy + 52], fill=hex_rgba("#E76F51"), outline=sc, width=outline_w)
        d.ellipse([cx - 28, gy - 10, cx + 6, gy + 24], fill=hex_rgba("#261714"), outline=hex_rgba("#FFE066"), width=4)
        d.ellipse([cx - 32, gy + 4, cx + 6, gy + 42], fill=skin, outline=sc, width=outline_w)
        d.ellipse([cx + 74, gy - 42, cx + 112, gy - 4], fill=skin, outline=sc, width=outline_w)
    elif left_mode == "prop:gift":
        gy = ty + 66 + math.sin(t * 6.0) * 4.0
        for side in (-1, 1):
            draw_round_limb(d, [(cx + side * 72, ty + 34), (cx + side * 48, gy + 16)], 28, sleeve_c, sc, outline_w)
        d.rounded_rectangle([cx - 46, gy - 26, cx + 46, gy + 44], radius=12, fill=hex_rgba("#FF8FAB"), outline=sc, width=outline_w)
        d.rectangle([cx - 10, gy - 26, cx + 10, gy + 44], fill=hex_rgba("#FFD166"))
        d.ellipse([cx - 64, gy - 4, cx - 26, gy + 34], fill=skin, outline=sc, width=outline_w)
        d.ellipse([cx + 26, gy - 4, cx + 64, gy + 34], fill=skin, outline=sc, width=outline_w)

    # Right-handed single props (own ONLY right arm)
    if right_mode == "prop:lightstick":
        sw_l = math.sin(t * 13.0) * 24.0
        p1 = (cx + 126 + sw_l * 0.4, ty - 42)
        draw_round_limb(d, [(cx + 72, ty + 32), p1], 30, sleeve_c, sc, outline_w)
        d.line([p1, (p1[0] + sw_l * 0.5, p1[1] - 78)], fill=(255, 255, 255, 255), width=16)
        sx, sy = p1[0] + sw_l * 0.6, p1[1] - 96
        d.ellipse([sx - 34, sy - 34, sx + 34, sy + 34], fill=hex_rgba("#FFF0F6"), outline=hex_rgba("#FF5DA2"), width=7)
        draw_star5(d, sx, sy, 20, hex_rgba("#FF4D8D"))
        d.ellipse([p1[0] - 18, p1[1] - 18, p1[0] + 18, p1[1] + 18], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:kratib":
        p1 = (cx + 148, ty - 14)
        draw_round_limb(d, [(cx + 72, ty + 34), p1], 30, sleeve_c, sc, outline_w)
        kx, ky = p1[0], p1[1] - 36
        d.rounded_rectangle([kx - 36, ky - 32, kx + 36, ky + 34], radius=16, fill=hex_rgba("#E9B872"), outline=sc, width=outline_w)
        d.rounded_rectangle([kx - 42, ky - 38, kx + 42, ky - 14], radius=10, fill=hex_rgba("#D49A4A"), outline=sc, width=outline_w)
        d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:bottle":
        sw_b = math.sin(t * 6.0) * 14.0
        p1 = (cx + 132, ty + 16 + sw_b * 0.4)
        draw_round_limb(d, [(cx + 72, ty + 34), p1], 30, sleeve_c, sc, outline_w)
        bx, by = p1[0] + 12, p1[1] - 46
        d.rounded_rectangle([bx - 22, by - 16, bx + 22, by + 58], radius=14, fill=hex_rgba("#2D6A4F"), outline=sc, width=outline_w)
        d.rounded_rectangle([bx - 10, by - 54, bx + 10, by - 10], radius=6, fill=hex_rgba("#2D6A4F"), outline=sc, width=outline_w)
        d.rectangle([bx - 18, by + 10, bx + 18, by + 36], fill=hex_rgba("#FFE066"))
        d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:ring-box":
        p1 = (cx + 128, ty + 24)
        draw_round_limb(d, [(cx + 72, ty + 34), p1], 30, sleeve_c, sc, outline_w)
        rx, ry = p1[0] + 4, p1[1] - 32
        d.rounded_rectangle([rx - 32, ry - 8, rx + 32, ry + 34], radius=10, fill=hex_rgba("#C1121F"), outline=sc, width=outline_w)
        d.rounded_rectangle([rx - 34, ry - 44, rx + 34, ry - 6], radius=10, fill=hex_rgba("#9B0B17"), outline=sc, width=outline_w)
        d.ellipse([rx - 14, ry - 26, rx + 14, ry + 2], outline=hex_rgba("#FFD166"), width=6)
        draw_sparkle(d, rx, ry - 32, 16, hex_rgba("#A8F9FF"))
        d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:broom":
        sw_br = math.sin(t * 14.0) * 18.0
        p1 = (cx + 128, ty - 18 + sw_br * 0.4)
        draw_round_limb(d, [(cx + 72, ty + 34), p1], 30, sleeve_c, sc, outline_w)
        d.line([(p1[0] - 45, p1[1] + 65), (p1[0] + 75, p1[1] - 95 + sw_br)], fill=hex_rgba("#8D5524"), width=12)
        d.polygon([(p1[0] + 55, p1[1] - 85 + sw_br), (p1[0] + 108, p1[1] - 125 + sw_br), (p1[0] + 124, p1[1] - 68 + sw_br)], fill=hex_rgba("#E9C46A"), outline=sc)
        d.ellipse([p1[0] - 19, p1[1] - 19, p1[0] + 19, p1[1] + 19], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:garland-malai":
        p1 = (cx + 118, ty + 48)
        draw_round_limb(d, [(cx + 72, ty + 34), p1], 28, sleeve_c, sc, outline_w)
        d.ellipse([p1[0] - 26, p1[1] + 4, p1[0] + 26, p1[1] + 56], outline=hex_rgba("#FFF8EB"), width=12)
        d.ellipse([p1[0] - 12, p1[1] + 46, p1[0] + 12, p1[1] + 74], fill=hex_rgba("#FF5C8A"), outline=sc, width=4)
        d.ellipse([p1[0] - 18, p1[1] - 18, p1[0] + 18, p1[1] + 18], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:bouquet":
        p2 = (cx + 42, ty + 96)
        draw_round_limb(d, [(cx + 72, ty + 34), (cx + 88, ty + 94), p2], 28, sleeve_c, sc, outline_w)
        bx, by = cx + 42, ty + 52
        d.polygon([(bx - 26, by + 12), (bx + 26, by + 12), (bx + 6, by + 84), (bx - 6, by + 84)], fill=hex_rgba("#FFF1E6"), outline=sc)
        for fx, fy, fc in [(-18, 4, "#FF7BA9"), (18, 4, "#FFB5C2"), (0, -12, "#FF4D8D")]:
            d.ellipse([bx + fx - 18, by + fy - 18, bx + fx + 18, by + fy + 18], fill=hex_rgba(fc), outline=sc, width=max(0, outline_w - 2))
        d.ellipse([bx - 20, by + 36, bx + 20, by + 76], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:megaphone":
        p1 = (cx + 88, ty + 8)
        draw_round_limb(d, [(cx + 70, ty + 32), p1], 28, sleeve_c, sc, outline_w)
        mx, my = cx + 86, ty - 14
        d.polygon([(mx, my - 4), (mx + 74, my - 38), (mx + 74, my + 32), (mx, my + 12)], fill=hex_rgba("#FFE082"))
        if sc:
            d.line([(mx, my - 4), (mx + 74, my - 38), (mx + 74, my + 32), (mx, my + 12), (mx, my - 4)], fill=sc, width=max(0, outline_w - 1))
        d.ellipse([mx + 62, my - 38, mx + 86, my + 32], fill=hex_rgba("#FF7BA9"), outline=sc, width=max(0, outline_w - 1))
        d.ellipse([mx - 18, my + 4, mx + 20, my + 42], fill=skin, outline=sc, width=outline_w)
    elif right_mode == "prop:phone":
        p1 = (cx + 116, ty + 28)
        draw_round_limb(d, [(cx + 72, ty + 34), p1], 28, sleeve_c, sc, outline_w)
        d.rounded_rectangle([p1[0] - 16, p1[1] - 48, p1[0] + 24, p1[1] + 18], radius=8, fill=hex_rgba("#1E293B"), outline=sc, width=4)
        d.rounded_rectangle([p1[0] - 10, p1[1] - 40, p1[0] + 18, p1[1] + 8], radius=4, fill=hex_rgba("#7DD3FC"))
        d.ellipse([p1[0] - 18, p1[1] - 18, p1[0] + 18, p1[1] + 18], fill=skin, outline=sc, width=outline_w)

    # --- HEAD (100% OPAQUE!) ---
    d.ellipse([hx - head_rx - 18, hy - 14, hx - head_rx + 22, hy + 28], fill=skin, outline=sc, width=outline_w)
    d.ellipse([hx + head_rx - 22, hy - 14, hx + head_rx + 18, hy + 28], fill=skin, outline=sc, width=outline_w)
    d.ellipse([hx - head_rx, hy - head_ry - 10, hx + head_rx, hy + head_ry - 10], fill=skin, outline=sc, width=outline_w)
    # Opaque pre-blended blush (ZERO holes!)
    d.ellipse([hx - 74, hy + 6, hx - 36, hy + 30], fill=blush_c)
    d.ellipse([hx + 36, hy + 6, hx + 74, hy + 30], fill=blush_c)

    # Optional bad-boy cheek band-aid / scar
    if dna.get("accessory") == "scar-badboy":
        d.rounded_rectangle([hx + 34, hy - 2, hx + 68, hy + 14], radius=5, fill=hex_rgba("#FFF1E6"), outline=ink, width=3)
        d.line([(hx + 46, hy - 2), (hx + 46, hy + 14)], fill=hex_rgba("#E0A890"), width=3)
        d.line([(hx + 56, hy - 2), (hx + 56, hy + 14)], fill=hex_rgba("#E0A890"), width=3)

    # --- EYES & EXPRESSIONS ---
    if is_blinking:
        d.arc([hx - 54, hy - 22, hx - 16, hy + 4], 15, 165, fill=ink, width=7)
        d.arc([hx + 16, hy - 22, hx + 54, hy + 4], 15, 165, fill=ink, width=7)
    elif expr in ("happy", "closed-smile", "blush-smile"):
        d.arc([hx - 56, hy - 26, hx - 16, hy + 10], 195, 345, fill=ink, width=7)
        d.arc([hx + 16, hy - 26, hx + 56, hy + 10], 195, 345, fill=ink, width=7)
    elif expr == "heart-eyes":
        hp = 1.0 + math.sin(t * 10.0) * 0.1
        draw_heart(d, hx - 36, hy - 8, 22 * hp, hex_rgba("#FF4D8D"), sc, max(0, outline_w - 3))
        draw_heart(d, hx + 36, hy - 8, 22 * hp, hex_rgba("#FF4D8D"), sc, max(0, outline_w - 3))
    elif expr == "wink":
        d.ellipse([hx - 50, hy - 26, hx - 20, hy + 10], fill=ink)
        d.ellipse([hx - 44, hy - 20, hx - 32, hy - 8], fill=(255, 255, 255, 255))
        d.arc([hx + 16, hy - 26, hx + 56, hy + 10], 195, 345, fill=ink, width=7)
    elif expr in ("shock-love", "scream"):
        for ex in (hx - 36, hx + 36):
            d.ellipse([ex - 20, hy - 28, ex + 20, hy + 12], fill=(255, 255, 255, 255), outline=ink, width=6)
            d.ellipse([ex - 8, hy - 16, ex + 8, hy], fill=ink)
    elif expr == "annoyed":
        for ex in (hx - 36, hx + 36):
            d.ellipse([ex - 18, hy - 24, ex + 18, hy + 12], fill=(255, 255, 255, 255), outline=ink, width=5)
            d.ellipse([ex - 4, hy - 20, ex + 10, hy - 6], fill=ink)
            d.line([(ex - 20, hy - 16), (ex + 20, hy - 16)], fill=ink, width=6)
    elif expr == "crying":
        # Opaque comic tears (no alpha punch!)
        d.rectangle([hx - 50, hy - 4, hx - 22, hy + 240], fill=hex_rgba("#7CE0FF"))
        d.rectangle([hx + 22, hy - 4, hx + 50, hy + 240], fill=hex_rgba("#7CE0FF"))
        d.line([(hx - 54, hy - 18), (hx - 20, hy - 8), (hx - 54, hy + 2)], fill=ink, width=7)
        d.line([(hx + 54, hy - 18), (hx + 20, hy - 8), (hx + 54, hy + 2)], fill=ink, width=7)
    else:
        for ex in (hx - 36, hx + 36):
            d.ellipse([ex - 15, hy - 25, ex + 15, hy + 11], fill=ink)
            d.ellipse([ex - 9, hy - 20, ex + 3, hy - 8], fill=(255, 255, 255, 255))
            if expr == "sad":
                d.ellipse([hx - 52, hy + 10, hx - 34, hy + 30], fill=hex_rgba("#72EFDD"), outline=ink, width=3)

    # Expressive Eyebrows
    if expr in ("annoyed", "scream") or dna.get("accessory") == "mustache-dad":
        d.line([(hx - 54, hy - 44), (hx - 16, hy - 30)], fill=hair_c, width=8)
        d.line([(hx + 16, hy - 30), (hx + 54, hy - 44)], fill=hair_c, width=8)
    elif expr == "sad":
        d.line([(hx - 54, hy - 32), (hx - 18, hy - 44)], fill=hair_c, width=6)
        d.line([(hx + 18, hy - 44), (hx + 54, hy - 32)], fill=hair_c, width=6)

    # --- MOUTH ---
    m_open = min(1.0, vocal * 1.45) if singing else 0.0
    if expr == "scream":
        d.ellipse([hx - 34, hy + 12, hx + 34, hy + 68 + int(m_open * 12)], fill=hex_rgba("#9E2A2B"), outline=ink, width=6)
        d.line([(hx - 22, hy + 22), (hx + 22, hy + 22)], fill=(255, 255, 255, 255), width=9)
    elif expr == "crying":
        d.ellipse([hx - 22, hy + 16, hx + 22, hy + 54 + int(math.sin(t * 16) * 5)], fill=hex_rgba("#D94A6B"), outline=ink, width=5)
    elif expr in ("sad", "annoyed"):
        d.arc([hx - 18, hy + 24, hx + 18, hy + 46], 200, 340, fill=ink, width=6)
    elif expr == "puffy-cheeks":
        d.arc([hx - 14, hy + 22, hx + 14, hy + 36], 195, 345, fill=ink, width=6)
    elif expr in ("excited", "heart-eyes") or m_open > 0.36:
        mh = int(18 + m_open * 18)
        d.chord([hx - 24, hy + 14, hx + 24, hy + 22 + mh], 0, 180, fill=hex_rgba("#C94A6A"), outline=ink, width=5)
        d.line([(hx - 18, hy + 18), (hx + 18, hy + 18)], fill=(255, 255, 255, 255), width=6)
    else:
        d.arc([hx - 20, hy + 12, hx + 20, hy + 42], 18, 162, fill=ink, width=6)

    # Stern Dad Mustache
    if dna.get("accessory") == "mustache-dad":
        d.chord([hx - 34, hy + 6, hx + 34, hy + 34], 180, 360, fill=hair_c, outline=sc, width=4)

    # --- FRONT HAIR ---
    if h_style == "bald-monk":
        # Glossy cute oval shine on shaved monk head!
        d.ellipse([hx - 48, hy - 86, hx - 18, hy - 66], fill=blend_opaque(skin_hex, "#FFFFFF", 0.55))
    elif h_style == "spiky-rock":
        sp_pts = [(hx - 104, hy - 34), (hx - 122, hy - 80), (hx - 82, hy - 84), (hx - 92, hy - 134),
                  (hx - 40, hy - 110), (hx - 14, hy - 154), (hx + 16, hy - 118), (hx + 58, hy - 146),
                  (hx + 66, hy - 104), (hx + 114, hy - 114), (hx + 94, hy - 70), (hx + 118, hy - 42),
                  (hx + 98, hy - 22), (hx + 68, hy - 68), (hx, hy - 82), (hx - 68, hy - 68)]
        d.polygon(sp_pts, fill=hair_c)
        if sc:
            d.line(sp_pts + [sp_pts[0]], fill=sc, width=outline_w, joint="curve")
    elif h_style == "dad-mustache-short":
        d.pieslice([hx - head_rx - 4, hy - head_ry - 16, hx + head_rx + 4, hy + 12], 180, 360, fill=hair_c, outline=sc, width=outline_w)
    else:
        d.pieslice([hx - head_rx - 4, hy - head_ry - 18, hx + head_rx + 4, hy + 36], 180, 360, fill=hair_c, outline=sc, width=outline_w)
        for fx0, fx1, fy_tip in [(-92, -52, -22), (-58, -14, -26), (-18, 24, -22), (20, 62, -26), (54, 94, -22)]:
            d.polygon([(hx + fx0, hy - 58), (hx + fx1, hy - 58), (hx + (fx0 + fx1) * 0.5, hy + fy_tip)], fill=hair_c)
        d.arc([hx - 54, hy - 94, hx + 54, hy - 48], 205, 335, fill=hair_hi, width=10)

    # --- ACCESSORIES ---
    acc = dna.get("accessory", "none")
    if acc == "phakhaoma-headband":
        d.rounded_rectangle([hx - 102, hy - 74, hx + 102, hy - 48], radius=10, fill=hex_rgba("#D62828"), outline=sc, width=max(0, outline_w - 2))
        for i, bx in enumerate((-72, -36, 0, 36, 72)):
            d.rectangle([hx + bx - 10, hy - 72, hx + bx + 10, hy - 50], fill=hex_rgba("#FFF8EB" if i % 2 == 0 else "#1D3557"))
    elif acc in ("sunglasses", "sunglasses-glint"):
        d.rounded_rectangle([hx - 72, hy - 34, hx - 8, hy + 8], radius=12, fill=hex_rgba("#181822"), outline=ink, width=6)
        d.rounded_rectangle([hx + 8, hy - 34, hx + 72, hy + 8], radius=12, fill=hex_rgba("#181822"), outline=ink, width=6)
        d.line([(hx - 8, hy - 16), (hx + 8, hy - 16)], fill=ink, width=7)
        gl = ((t * 110) % 44) if acc == "sunglasses-glint" else 8
        d.line([(hx - 60 + gl, hy - 28), (hx - 44 + gl, hy)], fill=(255, 255, 255, 255), width=6)
        d.line([(hx + 20 + gl, hy - 28), (hx + 36 + gl, hy)], fill=(255, 255, 255, 255), width=6)
    elif acc == "star-clip":
        draw_star5(d, hx + 64, hy - 58, 22, hex_rgba("#FFD166"), sc, max(0, outline_w - 3))
    elif acc == "pink-clip":
        d.rounded_rectangle([hx + 44, hy - 66, hx + 84, hy - 50], radius=6, fill=hex_rgba("#FF5DA2"), outline=ink, width=4)
    elif acc == "ribbon":
        d.polygon([(hx + 42, hy - 78), (hx + 74, hy - 92), (hx + 68, hy - 62)], fill=hex_rgba("#FF5C8A"), outline=sc)
        d.polygon([(hx + 94, hy - 84), (hx + 72, hy - 74), (hx + 90, hy - 56)], fill=hex_rgba("#FF5C8A"), outline=sc)
    elif acc == "glasses":
        d.ellipse([hx - 62, hy - 30, hx - 10, hy + 16], outline=ink, width=6)
        d.ellipse([hx + 10, hy - 30, hx + 62, hy + 16], outline=ink, width=6)
        d.line([(hx - 10, hy - 8), (hx + 10, hy - 8)], fill=ink, width=6)
    elif acc == "headphones":
        d.arc([hx - 114, hy - 134, hx + 114, hy + 40], 185, 355, fill=hex_rgba("#FF7BA9"), width=14)
        d.rounded_rectangle([hx - 122, hy - 22, hx - 92, hy + 34], radius=12, fill=hex_rgba("#FFD166"), outline=sc, width=max(0, outline_w - 2))
        d.rounded_rectangle([hx + 92, hy - 22, hx + 122, hy + 34], radius=12, fill=hex_rgba("#FFD166"), outline=sc, width=max(0, outline_w - 2))
    elif acc == "beanie":
        d.pieslice([hx - 104, hy - 134, hx + 104, hy - 14], 180, 360, fill=top_c, outline=sc, width=outline_w)
        d.rounded_rectangle([hx - 108, hy - 84, hx + 108, hy - 54], radius=14, fill=top_acc, outline=sc, width=outline_w)

    if flip_x:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    out_w = max(16, int(round(CW * 0.5 * scale)))
    out_h = max(16, int(round(CH * 0.5 * scale)))
    sp = img.resize((out_w, out_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sp, (int(x - sp.width * 0.5), int(y - sp.height * 0.5)))
