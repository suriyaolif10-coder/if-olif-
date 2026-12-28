"""Female narration from AI Studio (Gemini TTS), one take per group: python3 voice.py a -> audio/d_a.wav"""
import sys,json,base64,urllib.request,urllib.error,os,time,wave
from story import L
g=sys.argv[1]; V=os.environ.get('VOICE','Sulafat'); M=os.environ.get('TTS','gemini-3.8-flash-tts'); k=open(os.path.expanduser('~/.secrets/gemini_key')).read().strip()
b={"contents":[{"parts":[{"text":"\n\n".join(l[-1] for l in L if l[0][0]==g)}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":V}}}}}
for _ in range(3):
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":k}),timeout=80))
        raw=base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']); o=f'audio/d_{g}.wav'
        if raw[:4]==b'RIFF': open(o,'wb').write(raw)
        else: w=wave.open(o,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw); w.close()
        print(g,'ok',round(len(raw)/48000,1)); break
    except urllib.error.HTTPError as e: m=e.read().decode(); print(g,e.code,m[:300]); time.sleep(20 if e.code==429 else 5)
    except Exception as e: print(g,repr(e)[:150]); time.sleep(3)
