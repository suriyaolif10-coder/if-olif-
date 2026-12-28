"""Dialogue takes from AI Studio (Gemini TTS): python3 dlg.py GROUP -> audio/d_GROUP.wav"""
import sys,json,base64,urllib.request,urllib.error,os,time,wave
from story import STORY
MODEL=os.environ.get("TTS","gemini-3.8-flash-tts"); k=open(os.path.expanduser('~/.secrets/gemini_key')).read().strip(); L={s:(w,t) for _,b in STORY for w,t,s in b}
VOICE=dict(N='Charon',T='Orus')
G={g:[i for i in L if i[0]==g] for g in 'abcdt'}
def run(g):
    ids=G[g]; sp=sorted({L[i][0] for i in ids})
    text=('พูดเป็นแม่ทัพไทยโบราณ เสียงทุ้มเด็ดขาด ปลุกใจทหาร: ' if g=='t' else 'เล่าเป็นสารคดีประวัติศาสตร์ เสียงทุ้มลึก ช้า ขรึม ตื่นเต้น เว้นจังหวะหนึ่งวินาทีระหว่างบรรทัด: ')+chr(10)+chr(10).join(L[i][1] for i in ids); sc={"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":VOICE[L[ids[0]][0]]}}}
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
