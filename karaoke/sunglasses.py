"""Put gold mirrored aviator sunglasses on the father in every frame and crop the vertical video to a square.

    python3 -I sunglasses.py YUNET.onnx IN.mp4 OUT.mp4 [CROP_Y]
Face + eye landmarks per frame from OpenCV's YuNet detector. The father is the larger face on the left;
he is followed from frame to frame, his eye points are smoothed, and if he is not found for a moment the
last position is held for a few frames (no glasses after that, rather than glasses in the wrong place).
Writes video only (H.264, near-lossless); sound and lyrics are added afterwards.
"""
import sys, subprocess, math, json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

model, src, dst = sys.argv[1:4]
CROP_Y = int(sys.argv[4]) if len(sys.argv) > 4 else 40
probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:stream_side_data=rotation', '-of', 'json', src], capture_output=True, text=True).stdout)
st = probe['streams'][0]
w, h = st['width'], st['height']
rot = next((abs(int(sd.get('rotation', 0))) for sd in st.get('side_data_list', []) if 'rotation' in sd), 0)
if rot in (90, 270): w, h = h, w  # ffmpeg auto-rotates when decoding
fps = st['r_frame_rate']
S = w  # square side

# ---- the sunglasses, drawn once at high resolution (RGBA), eye centres at (EL, EY) and (ER, EY) ----
GW, GH = 1200, 480
EL, ER, EY = 330, 870, 190
def lens_pts(cx, cy, a, b, inner):  # aviator teardrop: flat top, deep rounded bottom leaning to the nose
    pts = []
    for k in range(120):
        t = 2 * math.pi * k / 120
        x, y = cx + a * math.cos(t), cy + b * math.sin(t)
        if math.sin(t) < 0: y = cy + b * 0.62 * math.sin(t)                  # flatter top
        else: x += inner * 0.22 * a * math.sin(t) * (1 - abs(math.cos(t)))     # bottom leans toward the nose
        pts.append((x, y))
    return pts

def make_glasses():
    """Gold aviators with mirrored lenses reflecting sky and a sunny landscape, like the reference photo."""
    g = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))
    sky = Image.new('RGBA', (GW, GH))
    sd = ImageDraw.Draw(sky)
    stops = [(0.0, (88, 150, 222)), (0.38, (200, 226, 250)), (0.52, (250, 252, 255)), (0.66, (214, 192, 140)), (0.82, (150, 128, 70)), (1.0, (96, 86, 48))]
    top, bot = EY - 110, EY + 255
    for y in range(GH):
        u = min(1, max(0, (y - top) / (bot - top)))
        for (u0, c0), (u1, c1) in zip(stops, stops[1:]):
            if u0 <= u <= u1:
                f = (u - u0) / (u1 - u0); col = tuple(int(c0[q] + (c1[q] - c0[q]) * f) for q in range(3)); break
        sd.line([(0, y), (GW, y)], fill=col + (248,))
    for x in range(0, GW, 6):  # a soft, uneven tree line on the horizon of the reflection
        hgt = 6 + 10 * abs(math.sin(x * 0.037) * math.sin(x * 0.011 + 1.3))
        sd.line([(x, EY + 95 - hgt), (x, EY + 100)], fill=(84, 84, 46, 248), width=6)
    sky = sky.filter(ImageFilter.GaussianBlur(2))
    for cx, inner in ((EL, 1), (ER, -1)):
        pts = lens_pts(cx, EY + 40, 255, 215, inner)
        m = Image.new('L', (GW, GH), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
        g.paste(sky, (0, 0), m)
        shine = Image.new('RGBA', (GW, GH), (0, 0, 0, 0))   # diagonal shine on the mirror
        ImageDraw.Draw(shine).polygon([(cx - 200, EY - 60), (cx - 120, EY - 90), (cx + 40, EY + 150), (cx - 40, EY + 170)], fill=(255, 255, 255, 60))
        shine = Image.composite(shine.filter(ImageFilter.GaussianBlur(10)), Image.new('RGBA', (GW, GH), (0, 0, 0, 0)), m)
        g.alpha_composite(shine)
        d = ImageDraw.Draw(g)
        d.line(pts + [pts[0]], fill=(120, 90, 30, 255), width=14)   # gold wire frame: dark edge...
        d.line(pts + [pts[0]], fill=(222, 182, 82, 255), width=7)   # ...and bright gold
    d = ImageDraw.Draw(g)
    gold = [(120, 90, 30, 255, 14), (222, 182, 82, 255, 7)]
    for r, gg, b, a, wdt in gold:
        d.line([(EL + 150, EY - 82), (ER - 150, EY - 82)], fill=(r, gg, b, a), width=wdt)                 # top bar
        d.arc((EL + 205, EY - 75, ER - 205, EY + 15), 200, 340, fill=(r, gg, b, a), width=wdt)             # nose bridge
    return np.array(g).astype(np.float32) / 255.0
GLASS = make_glasses()

def place(frame, pr, pl):
    """frame RGB uint8; pr, pl = the father's right and left eye (image left, image right)."""
    (x1, y1), (x2, y2) = pr, pl
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist < 8: return
    scale = dist / (ER - EL) * 1.34  # a little wider than the eyes, like real sunglasses
    ang = math.atan2(y2 - y1, x2 - x1)
    c, s = math.cos(ang) * scale, math.sin(ang) * scale
    gx, gy = (EL + ER) / 2, EY + 10   # the glasses' centre goes on the point between the eyes
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    M = np.array([[c, -s, mx - (c * gx - s * gy)], [s, c, my - (s * gx + c * gy)]], np.float32)
    warped = cv2.warpAffine(GLASS, M, (frame.shape[1], frame.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4]
    frame[:] = (frame.astype(np.float32) * (1 - a) + warped[..., :3] * 255 * a).astype(np.uint8)

det = cv2.FaceDetectorYN.create(model, '', (w, h), 0.55)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{S}x{S}', '-r', fps, '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
prev, sm, miss, n, found = None, None, 99, 0, 0
while True:
    buf = dec.stdout.read(w * h * 3)
    if len(buf) < w * h * 3: break
    bgr = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    _, faces = det.detect(bgr)
    pick = None
    if faces is not None:
        cands = [f for f in faces]
        if prev is not None:  # follow the father: the face nearest to where he was, if it is close
            best = min(cands, key=lambda f: math.hypot(f[0] + f[2] / 2 - prev[0], f[1] + f[3] / 2 - prev[1]))
            if math.hypot(best[0] + best[2] / 2 - prev[0], best[1] + best[3] / 2 - prev[1]) < best[2] * 0.8: pick = best
        if pick is None:  # (re)acquire: the largest face whose centre is in the left 60% of the frame
            left = [f for f in cands if f[0] + f[2] / 2 < w * 0.6]
            if left: pick = max(left, key=lambda f: f[2] * f[3])
    rgb = bgr[..., ::-1].copy()
    if pick is not None:
        prev = (pick[0] + pick[2] / 2, pick[1] + pick[3] / 2)
        eyes = np.array([pick[4], pick[5], pick[6], pick[7]], np.float32)
        sm = eyes if sm is None or miss > 3 else sm * 0.45 + eyes * 0.55  # smooth jitter
        miss = 0; found += 1
    else:
        miss += 1
    if sm is not None and miss <= 6:
        place(rgb, (sm[0], sm[1]), (sm[2], sm[3]))
    crop = rgb[CROP_Y:CROP_Y + S, :, :]
    enc.stdin.write(np.ascontiguousarray(crop).tobytes())
    n += 1
    if n % 300 == 0: print(f'{n} frames, father found in {found}', flush=True)
enc.stdin.close(); enc.wait(); dec.wait()
print(f'done: {n} frames, father found in {found} ({100 * found / max(n, 1):.0f}%)')
