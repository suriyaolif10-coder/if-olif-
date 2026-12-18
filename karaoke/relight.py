"""Relight one frame with a Gemini image model, one picture per look (Awa K. Penn's guide, step 2).
    python3 -I relight.py FRAME.png OUT_DIR [model ...]
Key from ~/.secrets/gemini_key. Prompts are the guide's, adapted to this clip (father and daughter on the stairs)."""
import sys, os, json, base64, urllib.request, urllib.error, time

frame, out = sys.argv[1], sys.argv[2]
models = sys.argv[3:] or ['gemini-3.1-flash-image', 'gemini-2.5-flash-image']
KEY = open(os.path.expanduser('~/.secrets/gemini_key')).read().strip()
os.makedirs(out, exist_ok=True)
KEEP = ("Keep both people's face structure, face shape, skin tone, hair, clothes (his white sleeveless top, "
        "her light blue T-shirt, the pink blanket), the stairs, the tablet in the foreground and their exact poses "
        "identical to the original. No face smoothing, same room, same framing, no text.")
LOOKS = {
  '1_warm': "Relight this photo only. Dark room, a single warm orange tungsten light from the left side, deep soft shadows on the right side of their faces, the stairs and wall behind them falling into darkness. Cinematic low-key mood, realistic. " + KEEP,
  '2_neon': "Relight this photo only. Dark room, strong red light from the left and deep blue light from the right, red and blue light mixing on their faces and the stairs behind them, karaoke-party neon mood, realistic. " + KEEP,
  '3_blinds': "Relight this photo only. Warm late-afternoon sunlight coming through window blinds from the left, casting sharp striped shadows across their faces, clothes and the wall and stairs behind them. Soft warm tone, realistic. " + KEEP,
  '4_night': "Relight this photo only. Cold blue moonlight coming from a window on the right, low-key night mood, light haze in the air, soft blue tones on their faces and clothes, dark background, realistic. " + KEEP,
}
img = base64.b64encode(open(frame, 'rb').read()).decode()
for name, prompt in LOOKS.items():
    dst = os.path.join(out, name + '.png')
    if os.path.exists(dst): continue
    for model in models:
        body = {'contents': [{'parts': [{'inline_data': {'mime_type': 'image/png', 'data': img}}, {'text': prompt}]}],
                'generationConfig': {'responseModalities': ['IMAGE']}}
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                     json.dumps(body).encode(), {'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=180))
            parts = r['candidates'][0]['content']['parts']
            data = next(p['inlineData']['data'] for p in parts if 'inlineData' in p)
            open(dst, 'wb').write(base64.b64decode(data)); print('ok', name, model, flush=True); break
        except urllib.error.HTTPError as e:
            print('fail', name, model, e.code, e.read()[:200], flush=True)
        except Exception as e:
            print('fail', name, model, repr(e)[:200], flush=True)
        time.sleep(3)
