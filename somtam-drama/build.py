import html,json
from story import *
def prompt(e,s):
    n,cast,place,beats,dia,nar,snd,cam,light=EP[e][3][s]
    cb="\n".join("- "+(C[c][2] if not(e==4 and s==4 and c=="ลีฟเฟิง") else "MODERN LIF FENG: the same man, 32, identical face, sharp jaw, straight brows with the very thin faint old scar crossing his left eyebrow, calm black eyes, 183 cm; short neat black hair, plain white shirt, dark trousers") for c in cast)
    show_m = any(w in (place+" ".join(beats)).lower() for w in("mortar","pestle","pound"))
    d="\n".join(f'- {(C[c][2].split(":")[0] if c in C else "SOLDIER")} says in Thai: "{t}"' for c,t in dia)
    return f"""[EP{e+1} SCENE {s+1}/5 – 10 seconds]
STYLE: {STYLE}
CHARACTERS (match the reference images exactly):
{cb}{chr(10)+"- "+MORTAR if show_m else ""}
LOCATION: {place}.
ACTION:
0-3s: {beats[0]}.
3-7s: {beats[1]}.
7-10s: {beats[2]}.
DIALOGUE (natural Thai voices, clear lip-sync, no other speech):
{d}
NARRATOR: {'warm deep male Thai voice-over: "'+nar+'"' if nar else 'none'}
SOUND: {snd}.
CAMERA: {cam}.
LIGHT & MOOD: {light}.
CONTINUITY: keep every face, hairstyle, body and costume identical to the reference images and the previous scene; one continuous 10-second shot sequence.
AVOID: {NEG}"""
def sheet(c): return f"Character reference sheet, plain light-grey studio background, photorealistic film costume test, one single person shown in 4 views: full-body front, full-body side, full-body back, and a face close-up. {C[c][2]}. Neutral expression, even soft light, 4K, consistent identity in all views, no text."
def cover(e): 
    return f'Vertical 9:16 movie poster, 4K, premium cinematic realistic. {COVER[e]}. Characters: '+"; ".join(C[c][2] for c in (["วิว","ลีฟเฟิง"] if e in(0,2,4) else ["วิว","เว่ยจง"] if e==1 else ["วิว","ไทเฮา"]))+f'. Dramatic rim light, rich contrast, clear empty space at the top and bottom for text. Thai title text at the top, bold gold letters with dark red outline, spelled exactly: "{TITLE}". At the bottom, white text: "ตอนที่ {e+1} {EP[e][0]}". No other text, no watermark.'
OV=[("แนวละคร","แฟนตาซีทะลุมิติ โรแมนติกคอมเมดี้ ดราม่าครอบครัว"),
("เรื่องย่อ","วิว แม่ค้าส้มตำอีสานปากไว ใช้ครกเก่าของยายตำส้มตำกลางพายุ แล้วถูกพัดข้ามมิติไปแคว้นต้าอัน เธอต้องใช้ฝีมือเอาตัวรอดจากคมดาบ คนริษยาในวัง และโทษประหาร จนพบว่ายายของเธอเคยมาที่นี่ก่อน และรสชาติของบ้านคือกุญแจที่จะพาเธอกลับไปหาแม่"),
("แก่นเรื่อง","รสมือของคนที่รักเรา เดินทางข้ามเวลาได้"),
("โลกและสถานที่","อีสานยุคปัจจุบัน: ตลาดนัดชนบท / แคว้นต้าอัน (สมมติ): ถนนเมืองหลวง ตลาดเครื่องเทศ ห้องเครื่องหลวง ท้องพระโรง คุกใต้ดิน ลานประหาร กำแพงวัง สวนบัว"),
("กติกาของโลก","ครกดอกบัวของยายเปิดประตูมิติได้เมื่อมีพายุและตำแรงสามครั้ง ครกแตกเมื่อไร กลับบ้านไม่ได้"),
("เกร็ดที่ใช้เป็นปม","พริก มะละกอ และมะเขือเทศมาจากทวีปอเมริกา จีนโบราณจึงยังไม่มี วิวเลยต้องใช้จูอวี๋ (ผลไม้รสเผ็ดที่จีนใช้ก่อนมีพริก) กับหัวไชเท้าแทน")]
if __name__=='__main__':
    esc=html.escape; k=[0]; T=[]; H=[]
    def block(t,x,lab="คัดลอก"):
        k[0]+=1; T.append(f"--- {t} ---\n{x}\n"); return f'<div class=b><div class=bh><b>{esc(t)}</b><button data-t="p{k[0]}">{lab}</button></div><pre id=p{k[0]}>{esc(x)}</pre></div>'
    def h2(i,t): T.append(f"\n==================== {t} ====================\n"); H.append(f'<h2 id=s{i}>{t}</h2>')
    T.append(TITLE+"\nละครสั้น 5 ตอนจบ ตอนละ 50 วินาที\n")
    h2(1,"PART 1: ภาพรวมซีรีส์")
    for a,b in OV: H.append(f'<p><b>{a}:</b> {esc(b)}</p>'); T.append(f"{a}: {b}\n")
    h2(2,"PART 2: ตัวละคร"); H.append('<p class=n>สร้างภาพต้นแบบเหล่านี้ก่อน แล้วแนบเป็นภาพอ้างอิงทุกฉาก หน้าและชุดจะได้คงที่</p>')
    for c in C: H.append(f'<h3>{c}</h3><p>{C[c][0]} | {C[c][1]}</p>'); T.append(f"\n{c}: {C[c][0]} | {C[c][1]}"); H.append(block("Prompt ภาพต้นแบบ: "+c,sheet(c)))
    H.append(block("Prompt ภาพต้นแบบ: ครกของยาย","Prop reference photo, plain light-grey studio background, front, side and top views, photorealistic, 4K. "+MORTAR+". No text."))
    h2(3,"PART 3: โครงเรื่อง 5 ตอน")
    for e,(n,sy,cl,sc) in enumerate(EP): H.append(f'<div class=e><b>ตอนที่ {e+1}: {n}</b><p>{esc(sy)}</p><p>🔥 <b>{"บทสรุป" if e==4 else "ปมท้ายตอน"}:</b> {esc(cl)}</p></div>'); T.append(f"ตอนที่ {e+1}: {n}\n{sy}\nท้ายตอน: {cl}\n")
    h2(4,"PART 4: Prompt วิดีโอ 25 ฉาก")
    for e,(n,sy,cl,sc) in enumerate(EP):
        H.append(f'<details {"open" if e==0 else ""}><summary>ตอนที่ {e+1}: {n} (5 ฉาก × 10 วินาที)</summary>')
        for s,x in enumerate(sc): H.append(block(f"EP{e+1} ฉาก {s+1}: {x[0]}",prompt(e,s)))
        H.append('</details>')
    h2(5,"PART 5: Prompt ภาพปก 9:16")
    for e in range(5): H.append(block(f"ปกตอนที่ {e+1}: {EP[e][0]}",cover(e)))
    h2(6,"PART 6: แคปชันเฟซบุ๊ก"); H.append(block("แคปชันเปิดตัวซีรีส์",CAP0))
    for e in range(5): H.append(block(f"แคปชันตอนที่ {e+1}",f"🎬 {TITLE}\nตอนที่ {e+1}{'/5' if e<4 else ' (ตอนจบ)'}: {EP[e][0]}\n\n{CAPS[e]}\n\n(ภาพและเสียงสร้างด้วย AI)\n{TAGS}"))
    css="body{margin:0;background:#1b1013;color:#f5e9dc;font:17px/1.65 'Noto Sans Thai',Sarabun,system-ui,sans-serif}main{max-width:820px;margin:auto;padding:20px 16px 80px}h1{color:#f3bf55;line-height:1.3;font-size:1.7rem}h2{color:#f3bf55;border-bottom:2px solid #7a2a2c;padding-bottom:6px;margin-top:44px;font-size:1.3rem;scroll-margin-top:60px}h3{margin:26px 0 0}p{margin:8px 0}nav{position:sticky;top:0;background:#1b1013;display:flex;gap:8px;overflow-x:auto;padding:10px 16px;border-bottom:1px solid #4a2427;z-index:2}nav a{color:#f5e9dc;white-space:nowrap;text-decoration:none;background:#3a1c20;padding:6px 12px;border-radius:16px;font-size:.88rem}.b{background:#291619;border:1px solid #4a2427;border-radius:12px;margin:14px 0;overflow:hidden}.bh{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 12px;background:#3a1c20}button{background:#f3bf55;color:#2a1012;border:0;border-radius:8px;min-height:44px;padding:0 16px;font:inherit;font-weight:700;white-space:nowrap;cursor:pointer}pre{margin:0;padding:12px;white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.6 'Noto Sans Thai',system-ui,sans-serif;max-height:260px;overflow:auto}.e{background:#291619;border-left:4px solid #f3bf55;padding:10px 14px;margin:12px 0;border-radius:0 10px 10px 0}summary{cursor:pointer;font-weight:700;padding:14px 0;font-size:1.08rem}.n{color:#d9b98e}"
    js="document.querySelectorAll('button[data-t]').forEach(b=>b.onclick=async()=>{const p=document.getElementById(b.dataset.t);let ok=true;try{await navigator.clipboard.writeText(p.textContent)}catch(e){const r=document.createRange();r.selectNodeContents(p);const s=getSelection();s.removeAllRanges();s.addRange(r);try{ok=document.execCommand('copy')}catch(_){ok=false}}const o=b.textContent;b.textContent=ok?'คัดลอกแล้ว ✓':'กดค้างเพื่อคัดลอก';setTimeout(()=>b.textContent=o,1600)})"
    nav="".join(f'<a href="#s{i}">{t}</a>' for i,t in enumerate(["ภาพรวม","ตัวละคร","โครงเรื่อง","Prompt วิดีโอ","ปก","แคปชัน"],1))
    open('somtam_series.html','w').write(f'<!DOCTYPE html><html lang=th><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>{TITLE}</title><style>{css}</style><nav>{nav}</nav><main><h1>{TITLE}</h1><p>ละครสั้น 5 ตอนจบ · ตอนละ 50 วินาที · 25 ฉาก</p>{"".join(H)}</main><script>{js}</script></html>')
    open('somtam_series.txt','w').write("\n".join(T))
    assert len(EP)==5 and all(len(x[3])==5 for x in EP)
    L=[(sum(len(t) for _,t in x[4])+len(x[5]),e+1,i+1) for e,ep in enumerate(EP) for i,x in enumerate(ep[3])]; print('longest speech (chars):',sorted(L)[-6:]); print('longest prompt',max(len(prompt(e,s)) for e in range(5) for s in range(5)))
