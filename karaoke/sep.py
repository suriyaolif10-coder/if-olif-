"""Split a recording into vocals and accompaniment with an MDX-Net ONNX model (UVR-MDX-NET-Voc_FT).

    python3 -I sep.py MODEL.onnx IN_AUDIO_OR_VIDEO OUT_DIR
writes OUT_DIR/vocals.f32 and OUT_DIR/music.f32 (raw float32, stereo, 44.1 kHz) via numpy only;
ffmpeg does the decoding. STFT settings are the ones this model was trained with.
"""
import sys, os, subprocess
import numpy as np
import onnxruntime as ort

model, src, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
SR, N_FFT, HOP, DIM_F, DIM_T = 44100, 7680, 1024, 3072, 256
CHUNK = HOP * (DIM_T - 1)
TRIM = N_FFT // 2
GEN = CHUNK - 2 * TRIM
WIN = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N_FFT) / N_FFT)).astype(np.float32)  # periodic Hann

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
mix = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).T.copy()  # [2, n]
n = mix.shape[1]

def stft(x):  # x [2, CHUNK] -> [4, DIM_F, DIM_T] (ch0 re, ch0 im, ch1 re, ch1 im), center=True reflect pad
    xp = np.pad(x, ((0, 0), (N_FFT // 2, N_FFT // 2)), mode='reflect')
    frames = np.lib.stride_tricks.sliding_window_view(xp, N_FFT, axis=1)[:, ::HOP][:, :DIM_T]  # [2, T, N_FFT]
    spec = np.fft.rfft(frames * WIN, axis=2)  # [2, T, F]
    spec = spec[:, :, :DIM_F].transpose(0, 2, 1)  # [2, F, T]
    return np.stack([spec.real[0], spec.imag[0], spec.real[1], spec.imag[1]]).astype(np.float32)

def istft(s):  # [4, DIM_F, DIM_T] -> [2, CHUNK]
    F = N_FFT // 2 + 1
    out = np.zeros((2, CHUNK + N_FFT), np.float32)
    norm = np.zeros(CHUNK + N_FFT, np.float32)
    for c in range(2):
        z = np.zeros((F, DIM_T), np.complex64)
        z[:DIM_F] = s[2 * c] + 1j * s[2 * c + 1]
        fr = np.fft.irfft(z.T, n=N_FFT, axis=1) * WIN  # [T, N_FFT]
        for t in range(DIM_T):
            out[c, t * HOP:t * HOP + N_FFT] += fr[t]
            if c == 0: norm[t * HOP:t * HOP + N_FFT] += WIN ** 2
    out /= np.maximum(norm, 1e-8)
    return out[:, N_FFT // 2:N_FFT // 2 + CHUNK]

so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 4
sess = ort.InferenceSession(model, so, providers=['CPUExecutionProvider'])
pad = GEN - n % GEN
mp = np.concatenate([np.zeros((2, TRIM), np.float32), mix, np.zeros((2, pad + TRIM), np.float32)], axis=1)
vox = []
for i in range(0, n + pad, GEN):
    spec = stft(mp[:, i:i + CHUNK])[None]
    pred = sess.run(None, {'input': spec})[0][0]
    vox.append(istft(pred)[:, TRIM:-TRIM])
    print(f'{min(i + GEN, n) / SR:6.1f}s / {n / SR:.1f}s', flush=True)
voc = np.concatenate(vox, axis=1)[:, :n] * 1.021  # the model's level compensation
music = mix - voc
voc.T.astype(np.float32).tofile(os.path.join(out, 'vocals.f32'))
music.T.astype(np.float32).tofile(os.path.join(out, 'music.f32'))
print('done', n / SR)
