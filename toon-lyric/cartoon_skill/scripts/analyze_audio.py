"""
analyze_audio.py — 20ms Center-Channel Vocal Onset, Bass & Beat Analyzer (Mobile Edition)

Extracts:
- Prepared 48kHz stereo song.mp3 (with optional --start / --end trim)
- Exact durationSec, totalFrames, BPM, beatFrames
- Per-frame vocalEnergy & bassEnergy curves (for character lip-sync & beat bounce)
- 20ms Stereo Center-Channel Isolated Vocal Curve (|Mid| - 0.65*|Side|, 260-3400Hz)
- Precision vocalSegments (breath splits >= 0.16s) and vocalOnsets (syllable/word attacks)
"""
import argparse
import json
import os
import subprocess
import numpy as np


def run_ffmpeg_prep(src: str, out_mp3: str, start: float | None, end: float | None):
    trim_args: list[str] = []
    if start is not None and start > 0:
        trim_args += ["-ss", f"{start:.3f}"]
    if end is not None and end > 0:
        dur = max(1.0, end - start) if (start is not None and start > 0) else end
        trim_args += ["-t", f"{dur:.3f}"]

    os.makedirs(os.path.dirname(os.path.abspath(out_mp3)), exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            *trim_args, "-i", src,
            "-vn", "-ar", "48000", "-ac", "2", "-b:a", "192k", out_mp3,
        ],
        check=True,
    )


def get_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        text=True,
    ).strip()
    return float(out)


def analyze_audio(mp3_path: str, total_frames: int, fps: int, dur_sec: float):
    raw = subprocess.check_output(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", mp3_path,
            "-f", "f32le", "-acodec", "pcm_f32le", "-ar", "22050", "-ac", "2", "-",
        ]
    )
    st = np.frombuffer(raw, dtype=np.float32)
    if len(st) % 2 == 1:
        st = st[:-1]
    stereo = st.reshape(-1, 2)
    y_mid = (stereo[:, 0] + stereo[:, 1]) * 0.5
    y_side = (stereo[:, 0] - stereo[:, 1]) * 0.5
    has_stereo = float(np.sqrt(np.mean(y_side * y_side) + 1e-12)) > 0.02 * float(
        np.sqrt(np.mean(y_mid * y_mid) + 1e-12)
    )

    sr = 22050
    hop = sr / float(fps)
    win = 2048
    hann = np.hanning(win).astype(np.float32)
    freqs_w = np.fft.rfftfreq(win, d=1.0 / sr)
    bass_mask = (freqs_w >= 40) & (freqs_w <= 165)

    energy = np.zeros(total_frames, dtype=np.float32)
    bass_e = np.zeros(total_frames, dtype=np.float32)
    flux = np.zeros(total_frames, dtype=np.float32)
    prev_mag = None

    for f in range(total_frames):
        center = int(round(f * hop))
        s = center - win // 2
        buf = np.zeros(win, dtype=np.float32)
        src_s = max(0, s)
        src_e = min(len(y_mid), s + win)
        if src_e > src_s:
            buf[src_s - s : src_s - s + (src_e - src_s)] = y_mid[src_s:src_e]
        energy[f] = float(np.sqrt(np.mean(buf * buf) + 1e-12))
        mag = np.abs(np.fft.rfft(buf * hann))
        bass_e[f] = float(np.mean(mag[bass_mask]))
        if prev_mag is not None:
            flux[f] = float(np.sum(np.maximum(0.0, mag - prev_mag)))
        prev_mag = mag

    e_p95 = float(np.percentile(energy, 95)) + 1e-9 if len(energy) else 1.0
    b_p95 = float(np.percentile(bass_e, 95)) + 1e-9 if len(bass_e) else 1.0
    smooth_e = np.clip(energy / e_p95, 0.0, 1.0)
    smooth_b = np.clip(bass_e / b_p95, 0.0, 1.0)

    f_norm = flux - np.mean(flux) if len(flux) else flux
    ac = np.correlate(f_norm, f_norm, mode="full")[len(f_norm) - 1 :] if len(f_norm) else np.array([1.0])
    min_lag = max(6, int(round(fps * 60.0 / 172.0)))
    max_lag = min(len(ac) - 1, int(round(fps * 60.0 / 68.0)))
    best_lag = min_lag + int(np.argmax(ac[min_lag : max_lag + 1])) if max_lag > min_lag else max(1, int(fps * 0.6))
    bpm = round(fps * 60.0 / max(1, best_lag), 1)

    med_flux = float(np.percentile(flux, 72)) if len(flux) else 0.0
    min_gap = max(5, int(best_lag * 0.58))
    beats = []
    last_b = -min_gap
    for f in range(2, total_frames - 2):
        if f - last_b >= min_gap and flux[f] >= med_flux and flux[f] >= flux[f - 1] and flux[f] >= flux[f + 1]:
            beats.append(int(f))
            last_b = f
    if len(beats) < max(4, total_frames // max(1, int(fps * 1.5))):
        beats = list(range(0, total_frames, max(8, best_lag)))

    # 20ms high-resolution Center-Channel Vocal Formant Analysis (260Hz - 3400Hz)
    step_sec = 0.02
    n_hi = max(1, int(np.ceil(dur_sec / step_sec)))
    hi_hop = int(round(sr * step_sec))
    hi_voc = np.zeros(n_hi, dtype=np.float32)
    hi_flux = np.zeros(n_hi, dtype=np.float32)
    f1024 = np.fft.rfftfreq(1024, d=1.0 / sr)
    voc_mask = (f1024 >= 260) & (f1024 <= 3400)
    hann1024 = np.hanning(1024).astype(np.float32)
    prev_v = None

    for i in range(n_hi):
        s0 = i * hi_hop
        seg_m = y_mid[s0 : s0 + 1024]
        if len(seg_m) < 1024:
            seg_m = np.pad(seg_m, (0, 1024 - len(seg_m)))
        mm = np.abs(np.fft.rfft(seg_m * hann1024))[voc_mask]
        if has_stereo:
            seg_s = y_side[s0 : s0 + 1024]
            if len(seg_s) < 1024:
                seg_s = np.pad(seg_s, (0, 1024 - len(seg_s)))
            ms = np.abs(np.fft.rfft(seg_s * hann1024))[voc_mask]
            vm = np.maximum(0.0, mm - 0.65 * ms)
        else:
            vm = mm
        hi_voc[i] = float(np.sqrt(np.mean(vm * vm) + 1e-12))
        if prev_v is not None:
            hi_flux[i] = float(np.sum(np.maximum(0.0, vm - prev_v)))
        prev_v = vm

    vp95 = float(np.percentile(hi_voc, 95)) + 1e-9
    hi_norm = np.clip(hi_voc / vp95, 0.0, 1.0)
    hi_smooth = np.convolve(hi_norm, np.array([0.15, 0.70, 0.15], dtype=np.float32), mode="same")

    # Resample vocal energy to video fps for lip-sync
    voc_fps = []
    for f in range(total_frames):
        idx = min(len(hi_smooth) - 1, int(round((f / float(fps)) / step_sec)))
        voc_fps.append(round(float(hi_smooth[idx]), 3))

    # Fine phrase segmentation (split on breaths >= 0.16s)
    voc_thresh = max(0.18, float(np.percentile(hi_smooth, 30)))
    raw_segs = []
    in_seg = False
    seg_s = 0.0
    for i, val in enumerate(hi_smooth):
        t = round(i * step_sec, 3)
        if val >= voc_thresh and not in_seg:
            in_seg = True
            seg_s = t
        elif val < voc_thresh * 0.80 and in_seg:
            in_seg = False
            raw_segs.append([seg_s, t])
    if in_seg:
        raw_segs.append([seg_s, round(dur_sec, 3)])

    merged = []
    for s0, e0 in raw_segs:
        if merged and s0 - merged[-1][1] < 0.16:
            merged[-1][1] = e0
        else:
            merged.append([s0, e0])

    vocal_segments = []
    for s0, e0 in merged:
        if e0 - s0 < 0.12:
            continue
        i0 = max(0, int(round(s0 / step_sec)))
        i1 = min(len(hi_smooth), max(i0 + 1, int(round(e0 / step_sec))))
        sl = hi_smooth[i0:i1]
        vocal_segments.append({
            "start": round(s0, 2),
            "end": round(min(dur_sec, e0), 2),
            "peakSec": round(min(dur_sec, (i0 + int(np.argmax(sl))) * step_sec), 2),
            "vocalScore": round(float(np.mean(sl)), 3),
        })

    # 20ms vocal syllable/word attack detector
    flux_smooth = np.convolve(hi_flux, np.array([0.2, 0.6, 0.2], dtype=np.float32), mode="same")
    flux_thr = float(np.median(flux_smooth) + 0.35 * np.std(flux_smooth)) if len(flux_smooth) else 0.0
    vocal_onsets = []
    last_on = -1.0
    for i in range(1, len(flux_smooth) - 1):
        t = round(i * step_sec, 3)
        if flux_smooth[i] >= flux_thr and hi_smooth[i] >= voc_thresh * 0.78:
            if flux_smooth[i] >= flux_smooth[i - 1] and flux_smooth[i] >= flux_smooth[i + 1]:
                if t - last_on >= 0.13:
                    vocal_onsets.append(round(t, 2))
                    last_on = t

    return (
        bpm,
        beats,
        [round(float(v), 3) for v in smooth_e],
        [round(float(v), 3) for v in smooth_b],
        voc_fps,
        vocal_segments,
        vocal_onsets,
        [round(float(v), 3) for v in hi_smooth],
    )


def main():
    ap = argparse.ArgumentParser(description="Analyze audio for Toon-Lyric (Mobile Edition)")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--start", type=float, default=None)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--fps", type=int, default=24)
    args = ap.parse_args()

    fps = max(20, min(30, int(args.fps)))
    os.makedirs(args.out_dir, exist_ok=True)
    out_mp3 = os.path.join(args.out_dir, "song.mp3")
    out_json = os.path.join(args.out_dir, "audio_analysis.json")

    run_ffmpeg_prep(args.audio, out_mp3, args.start, args.end)
    dur = get_duration(out_mp3)
    total_frames = max(fps * 3, int(round(dur * fps)))

    bpm, beats, energy, bass_e, voc_fps, vocal_segments, vocal_onsets, curve_20 = analyze_audio(
        out_mp3, total_frames, fps, dur
    )

    payload = {
        "fps": fps,
        "durationSec": round(dur, 3),
        "totalFrames": total_frames,
        "bpm": bpm,
        "beatFrames": beats,
        "energy": energy,
        "bassEnergy": bass_e,
        "vocalEnergy": voc_fps,
        "vocalSegments": vocal_segments,
        "vocalOnsets": vocal_onsets,
        "vocalCurve20ms": curve_20,
    }
    with open(out_json, "w", encoding="utf-8") as fp:
        json.dump(payload, fp, ensure_ascii=False)

    print(
        f"Prepared {out_mp3}: {dur:.2f}s ({total_frames} frames @ {fps}fps) | "
        f"BPM={bpm} | Beats={len(beats)} | VocalSegments={len(vocal_segments)} | VocalOnsets={len(vocal_onsets)}"
    )
    for idx, vs in enumerate(vocal_segments, 1):
        print(f"  [{idx:02d}] {vs['start']:5.2f}s -> {vs['end']:5.2f}s (peak {vs['peakSec']:5.2f}s, score={vs['vocalScore']:.2f})")
    print("Vocal Onsets (20ms center-isolated, s):")
    for k in range(0, len(vocal_onsets), 12):
        row = ", ".join(f"{t:.2f}" for t in vocal_onsets[k : k + 12])
        print(f"  {row}")
    print(f"Wrote {out_json}")


if __name__ == "__main__":
    main()
