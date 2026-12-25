#!/bin/bash
# clips/ep1_s1..5.mp4 + clips/ep1_shout.mp3 (townsman line, AI Studio) + clips/outro916.mp4 -> clips/ep1.mp4 (1080x1920, Thai subtitles)
set -e; cd "$(dirname "$0")/clips"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
# scene 5: 6.1-8.1 s shows the shouting townsman (crop of shot 3, slowed) and gets a man's voice
ffmpeg -v error -y -i ep1_s5.mp4 -i ep1_shout.mp3 -filter_complex "
[0:v]split=3[a][b][c];[a]trim=0:6.1,setpts=PTS-STARTPTS[va];
[b]trim=5.3:6.8,setpts=(PTS-STARTPTS)*4/3,crop=405:720:0:150,scale=720:1280:flags=lanczos,unsharp=5:5:0.6,fps=24,trim=0:2,setpts=PTS-STARTPTS[vb];
[c]trim=8.1:10.1,setpts=PTS-STARTPTS[vc];[va][vb][vc]concat=n=3:v=1:a=0,setsar=1[v];
[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=3[d][e][f];[d]atrim=0:6.1,afade=t=out:st=6.05:d=0.05[aa];
[e]atrim=1.4:2.4,asetpts=PTS-STARTPTS,aloop=1:48000,atrim=0:2[amb];
[1:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit[g][h];[g]atrim=0:0.95[g1];[h]atrim=1.28,asetpts=PTS-STARTPTS[h1];[g1][h1]concat=n=2:v=0:a=1,atempo=1.2,volume=1.3,aecho=0.9:0.5:28:0.12[sh];
[amb][sh]amix=inputs=2:normalize=0:duration=first[ab];[f]atrim=8.1,asetpts=PTS-STARTPTS,afade=t=in:d=0.03[ac];
[aa][ab][ac]concat=n=3:v=0:a=1[au]" -map "[v]" -map "[au]" -c:v libx264 -crf 14 -preset fast -c:a pcm_s16le $T/s5.mov
python3 - $T/e.ass <<'P'
import sys
t=lambda s:f'0:{int(s//60):02d}:{s%60:05.2f}'
S=[(7,9.7,0,'เอ่อ... รับส้มตำจักครกบ่จ๊ะ?'),
(2.5,5.2,10,'ฝนสิตกแล้ว\\Nเมือบ้านเถาะลูก!'),(5.3,8,10,'ขายเบิ่ดก่อนแม่\\Nครกยายพาเฮารวยแน่!'),
(4.95,7.3,20,'แม่! ซ่อยข้อยแหน่!'),
(.45,2.75,30,'สิ่งประหลาดนั่น คืออะไร!'),(6.7,9.8,30,'ครกจ้ะ!\\Nชิมก่อน ค่อยว่ากัน!'),
(6.12,8.1,40,'ท่านแม่ทัพ!\\Nนางทำอะไรท่าน!'),(8.15,9.95,40,'บ่ได้เฮ็ดหยัง!\\Nมันแค่เผ็ด!')]
o='''[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: Sub,Kanit SemiBold,104,&H00FFFFFF,&H00101010,&H80000000,0,1,6,2,2,50,50,380
Style: Tag,Kanit SemiBold,80,&H0066D9FF,&H00101010,&H80000000,0,1,5,2,8,60,60,230
[Events]
Format: Layer,Start,End,Style,Text
'''
for a,b,k,x in S: o+=f'Dialogue: 0,{t(a+k)},{t(b+k)},Sub,{x}\n'
o+=f'Dialogue: 0,{t(.2)},{t(3.2)},Tag,{{\\fad(200,300)}}แม่ค้าส้มตำทะลุมิติ\\Nตอนที่ 1\n'
o+=f'Dialogue: 0,{t(10.15)},{t(12.4)},Tag,{{\\fad(200,300)}}หนึ่งชั่วโมงก่อนหน้า...\n'
open(sys.argv[1],'w').write(o)
P
f=""; m=""; i=0
for g in 2 0 -1 0.4 0; do   # dB per scene: evens out their loudness
f+="[$i:v]trim=0:10,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=24,setsar=1,format=yuv420p[v$i];[$i:a]aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:10,volume=${g}dB,afade=t=in:d=0.04,afade=t=out:st=9.85:d=0.15[a$i];"; m+="[v$i][a$i]"; i=$((i+1)); done
ffmpeg -v error -y -i ep1_s1.mp4 -i ep1_s2.mp4 -i ep1_s3.mp4 -i ep1_s4.mp4 -i $T/s5.mov -i outro916.mp4 -filter_complex "$f
[5:v]fps=24,setsar=1,format=yuv420p[v5];[5:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-3dB[a5];
${m}concat=n=5:v=1:a=1[mv][ma];[mv]ass=$T/e.ass[ms];[ms][ma][v5][a5]concat=n=2:v=1:a=1[v][x];[x]alimiter=limit=0.84:level=0[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 21 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ep1.mp4
