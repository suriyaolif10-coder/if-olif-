import sys,json,base64,urllib.request,urllib.error,os,time,wave
k=open(os.path.expanduser('~/.secrets/gemini_key')).read().strip()
STY='อ่านออกเสียงเป็นภาษาอีสาน สำเนียงคนอีสานแท้ (ลาวอีสาน แถบอุดรธานี–หนองบัวลำภู) ใช้วรรณยุกต์แบบอีสาน ไม่ใช่สำเนียงไทยกลาง น้ำเสียงผู้เฒ่านักเล่านิทาน ทุ้ม ขลัง น่าติดตาม เว้นจังหวะหายใจระหว่างบรรทัด อ่านตามบทเท่านั้น:\n\n'
SHORT='Say in a native Isan (Lao Isan, Udon Thani) accent with Isan tones, as a deep, slow, gripping old storyteller:\n'
def tts(model,voice,text,out):
    b={"contents":[{"parts":[{"text":(SHORT+text)}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
    for i in range(5):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":k}),timeout=170))
            d=r['candidates'][0]['content']['parts'][0]['inlineData']; raw=base64.b64decode(d['data'])
            if raw[:4]==b'RIFF': open(out,'wb').write(raw)
            else:
                w=wave.open(out,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw); w.close()
            print(out,d['mimeType'],round(len(raw)/48000,1),'s'); return True
        except urllib.error.HTTPError as e: print(out,e.code,e.read().decode()[:260].replace('\n',' ')); time.sleep(8 if e.code!=429 else 25)
        except Exception as e: print(out,repr(e)[:200]); time.sleep(5)
    return False
