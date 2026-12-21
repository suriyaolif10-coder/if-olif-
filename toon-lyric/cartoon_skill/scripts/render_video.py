"""
render_video.py — Universal Custom-Scene Cartoon Lyric Renderer (Mobile Edition)

Loads:
- story_sync.json (from build_sync.py)
- custom_scenes.py (written fresh per song, defining render_scene(scene_id, local_t, dur, t, vocal, bass, ctx))

Applies:
- Smooth cross-dissolves between scenes
- Subtle beat-reactive camera zoom
- Top readability scrim + Zero-Tofu Kanit Karaoke Word-Highlight Lyrics
- Direct FFmpeg H.264 + AAC muxing (720x1280 @ 24fps)
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
import numpy as np
from PIL import Image, ImageDraw

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import cartoon_engine as ce


def load_custom_module(path: str):
    spec = importlib.util.spec_from_file_location("custom_scenes", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load custom scenes module: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "render_scene"):
        raise RuntimeError("custom_scenes.py must define render_scene(scene_id, local_t, dur, t, vocal, bass, ctx)")
    return mod


def draw_karaoke_and_overlay(
    canvas: Image.Image,
    data: dict,
    fonts: dict,
    t: float,
    top_scrim: Image.Image,
):
    canvas.alpha_composite(top_scrim, (0, 0))
    style = data["style"]

    active = None
    for sc in data["scenes"]:
        if sc["start"] - 0.06 <= t < sc["end"] + 0.06:
            active = sc
            break

    if active and active.get("words"):
        l_age = t - active["start"]
        l_rem = active["end"] - t
        op = min(ce.clamp((l_age + 0.06) / 0.13, 0.0, 1.0), ce.clamp((l_rem + 0.04) / 0.15, 0.0, 1.0))
        if op > 0.03:
            slide_y = int(ce.lerp(12, 0, ce.clamp((l_age + 0.06) / 0.16, 0.0, 1.0)))
            rows: dict[int, list] = {}
            for w in active["words"]:
                rows.setdefault(int(w.get("line", 1)), []).append(w)

            lyr_img = Image.new("RGBA", (ce.W, 290), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lyr_img)
            y_cur = 14 + slide_y

            for ln_key in sorted(rows.keys()):
                row_words = rows[ln_key]
                full_str = "".join(w["text"] for w in row_words)
                fnt = fonts["lyric"]
                if ce.measure_rich_text(ld, full_str, fnt) > ce.W - 60:
                    fnt = fonts["lyric_sm"]
                widths = [ce.measure_rich_text(ld, w["text"], fnt) for w in row_words]
                total_w = sum(widths) + max(0, len(row_words) - 1) * 2
                x_cur = (ce.W - total_w) * 0.5

                for w, ww in zip(row_words, widths):
                    is_reached = t >= float(w["start"])
                    is_curr = float(w["start"]) <= t <= float(w["end"]) + 0.11
                    dy = -4 if is_curr else 0
                    if is_reached:
                        col_hex = style["lyricKeyword"] if w.get("highlight") else style["lyricActive"]
                        col = ce.hex_rgba(col_hex, int(255 * op))
                        st_col = ce.hex_rgba(style["lyricStroke"], int(235 * op))
                    else:
                        col = ce.hex_rgba(style["lyricIdle"], int(145 * op))
                        st_col = ce.hex_rgba(style["lyricStroke"], int(120 * op))

                    ce.draw_rich_text(
                        ld,
                        x_cur,
                        y_cur + dy,
                        w["text"],
                        fnt,
                        col,
                        stroke_width=4 if is_reached else 2,
                        stroke_fill=st_col,
                    )
                    x_cur += ww + 2
                y_cur += 58

            canvas.alpha_composite(lyr_img, (0, 108))

    # Closing subtle lower label
    total_dur = float(data["durationSec"])
    mark_start = max(0.0, total_dur - 4.2)
    mark_op = ce.clamp((t - mark_start) / 0.45, 0.0, 1.0)
    if mark_op > 0.02:
        ov = Image.new("RGBA", (ce.W, ce.H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        label = "Fukuiz"
        lw = float(od.textlength(label, font=fonts["badge"]))
        bw = lw + 26
        bx0 = int((ce.W - bw) * 0.5)
        by0 = ce.H - 114
        od.rounded_rectangle(
            [bx0, by0, bx0 + bw, by0 + 30],
            radius=6,
            fill=(0, 0, 0, 0),
            outline=(255, 255, 255, int(155 * mark_op)),
            width=1,
        )
        od.text((bx0 + 13, by0 + 4), label, fill=(255, 255, 255, int(225 * mark_op)), font=fonts["badge"])
        canvas.alpha_composite(ov)


def main():
    ap = argparse.ArgumentParser(description="Render Custom-Scene Cartoon Lyric Video (Mobile Edition)")
    ap.add_argument("--data", required=True)
    ap.add_argument("--scenes", required=True, help="Path to song-specific custom_scenes.py")
    ap.add_argument("--song", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cover", default="")
    args = ap.parse_args()

    t0 = time.time()
    with open(args.data, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    custom_mod = load_custom_module(args.scenes)
    fonts = ce.load_fonts(SKILL_DIR)
    ctx = {"fonts": fonts, "data": data, "cache": {}}

    fps = int(data["fps"])
    total_frames = int(data["totalFrames"])
    dur = float(data["durationSec"])
    voc_env = data.get("vocalEnergy", [])
    bass_env = data.get("bassEnergy", [])
    scenes = data["scenes"]
    crossfade = float(data["style"].get("crossfadeSec", 0.24))
    zoom_amt = float(data["style"].get("zoomAmount", 0.045))

    scrim_h = 380
    grad_a = np.linspace(0.60, 0.0, scrim_h, dtype=np.float32)[:, None]
    scrim_arr = np.zeros((scrim_h, ce.W, 4), dtype=np.uint8)
    scrim_arr[..., :3] = [14, 8, 22]
    scrim_arr[..., 3] = np.broadcast_to((grad_a * 255.0).astype(np.uint8), (scrim_h, ce.W))
    top_scrim = Image.fromarray(scrim_arr, mode="RGBA")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    fade_audio_st = max(0.0, dur - 0.55)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ce.W}x{ce.H}", "-r", str(fps), "-i", "-",
        "-i", args.song,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-af", f"afade=t=out:st={fade_audio_st:.3f}:d=0.50",
        "-shortest", "-movflags", "+faststart", args.out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    cover_idx = min(total_frames - 1, int(round(dur * 0.52 * fps)))
    cover_saved = False

    def render_one(sc, t_now, v_e, b_e):
        local_t = max(0.0, t_now - sc["start"])
        sdur = max(0.35, sc["end"] - sc["start"])
        img = custom_mod.render_scene(sc["scene"], local_t, sdur, t_now, v_e, b_e, ctx)
        if img.size != (ce.W, ce.H):
            img = img.resize((ce.W, ce.H), Image.Resampling.BILINEAR)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        # Gentle cinematic zoom
        prog = ce.clamp(local_t / sdur, 0.0, 1.0)
        z = 1.0 + prog * zoom_amt + max(0.0, b_e - 0.68) * 0.02
        if z > 1.003:
            cw, ch = int(ce.W / z), int(ce.H / z)
            x0, y0 = (ce.W - cw) // 2, (ce.H - ch) // 2
            img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((ce.W, ce.H), Image.Resampling.BILINEAR)
        return img

    print(f"Rendering {total_frames} frames ({ce.W}x{ce.H} @ {fps}fps)...", flush=True)
    for fi in range(total_frames):
        t = fi / float(fps)
        v_e = float(voc_env[fi]) if fi < len(voc_env) else 0.0
        b_e = float(bass_env[fi]) if fi < len(bass_env) else 0.0

        vis = []
        for idx, sc in enumerate(scenes):
            is_first = idx == 0
            is_last = idx == len(scenes) - 1
            vs = 0.0 if is_first else sc["start"] - crossfade * 0.5
            ve = dur + 0.5 if is_last else sc["end"] + crossfade * 0.5
            if vs <= t <= ve:
                if not is_first and t < sc["start"] + crossfade * 0.5:
                    op = ce.clamp((t - (sc["start"] - crossfade * 0.5)) / max(0.01, crossfade), 0.0, 1.0)
                elif not is_last and t > sc["end"] - crossfade * 0.5:
                    op = ce.clamp(((sc["end"] + crossfade * 0.5) - t) / max(0.01, crossfade), 0.0, 1.0)
                else:
                    op = 1.0
                vis.append((sc, op))
        if not vis:
            vis = [(scenes[-1], 1.0)]

        if len(vis) == 1:
            canvas = render_one(vis[0][0], t, v_e, b_e)
        else:
            img_a = render_one(vis[0][0], t, v_e, b_e)
            img_b = render_one(vis[1][0], t, v_e, b_e)
            canvas = Image.blend(img_a, img_b, ce.clamp(vis[1][1], 0.0, 1.0))

        draw_karaoke_and_overlay(canvas, data, fonts, t, top_scrim)

        m_in = ce.clamp(t / 0.25, 0.0, 1.0)
        m_out = ce.clamp((dur - t) / 0.42, 0.0, 1.0)
        m_op = min(m_in, m_out)
        rgb = canvas.convert("RGB")
        if m_op < 0.995:
            arr = (np.asarray(rgb, dtype=np.float32) * m_op).astype(np.uint8)
            rgb = Image.fromarray(arr, mode="RGB")

        if args.cover and not cover_saved and fi >= cover_idx:
            os.makedirs(os.path.dirname(os.path.abspath(args.cover)), exist_ok=True)
            rgb.save(args.cover, quality=92)
            cover_saved = True

        proc.stdin.write(rgb.tobytes())
        if fi % max(1, total_frames // 5) == 0 or fi == total_frames - 1:
            pct = int(round((fi + 1) * 100.0 / total_frames))
            print(f"  Progress: {pct}% ({time.time() - t0:.1f}s)", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg exited with code {ret}")
    print(f"Rendered -> {args.out} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
