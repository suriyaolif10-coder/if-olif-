"""Dialogue takes from AI Studio (Gemini TTS): python3 dlg.py GROUP -> audio/d_GROUP.wav"""
import sys,json,base64,urllib.request,urllib.error,os,time,wave
from story import STORY
MODEL=os.environ.get("TTS","gemini-3.8-flash-tts"); k=open(os.path.expanduser('~/.secrets/gemini_key')).read().strip(); L={s:(w,t) for _,b in STORY for w,t,s in b}
VOICE=dict(K='Puck',E='Charon',S='Leda',U='Aoede',I='Iapetus',T='Fenrir',V='Orus',M='Zephyr',F='Sadachbia',N='Algenib')
G=dict(ke=['a0','b0','b1','b2','c0'],kt=['e0','f1','e1','f2','e2','h0','h1','h2','h3'],su=['a1','d0'],vi=['f0','c1','f3'],mf=['g0','g1','g2'],n0=['v0','v1','v2','v3','v4','x0'])
ACT=dict(ke='K is a gentle earnest young prince; E is his stern elderly father the king.',kt='K is a brave young king; T is the proud thundering sky god: angry in his first lines, hurt and yelling at "โอ๊ย", then grumbling and good-humoured.',su='S is a tender mother; U is a sweet young bride.',vi='V is a desperate farmer, then the same farmer cheering joyfully at a festival; I is a calm majestic god.',mf='M is a tiny cheeky ant with a high small voice; F is a funny croaky frog.',n0='')
def run(g):
    ids=G[g]; sp=sorted({L[i][0] for i in ids})
    if g=='n0': text='Say in a native Isan (Lao Isan, Udon Thani) accent with Isan tones, as a deep, slow, gripping old storyteller:\n'+'\n'.join(L[i][1] for i in ids); sc={"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":VOICE['N']}}}
    else:
        text='Perform this animated folk-tale dialogue in a native Isan (Lao Isan, Udon Thani) accent with Isan tones, lively acting, a one-second pause between lines. '+ACT[g]+'\n'+'\n'.join(f'{L[i][0]}: {L[i][1]}' for i in ids)
        sc={"multiSpeakerVoiceConfig":{"speakerVoiceConfigs":[{"speaker":s,"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":VOICE[s]}}} for s in sp]}}
    b={"contents":[{"parts":[{"text":text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":sc}}
    for _ in range(3):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":k}),timeout=90))
            raw=base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']); o=f'audio/d_{g}.wav'
            if raw[:4]==b'RIFF': open(o,'wb').write(raw)
            else:
                w=wave.open(o,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw); w.close()
            print(g,'ok',round(len(raw)/48000,1)); return
        except urllib.error.HTTPError as e: m=e.read().decode(); print(g,e.code,m[m.find('quotaId'):][:110].replace('\n',' ') if e.code==429 else m[:200]); time.sleep(22 if e.code==429 else 6)
        except Exception as e: print(g,repr(e)[:120]); time.sleep(4)
if __name__=='__main__': run(sys.argv[1])
