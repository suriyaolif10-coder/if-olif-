// Paper-cutout band story. frame(t) returns the SVG content for time t (seconds).
const W=1080,H=1920,CREAM='#fbf1dc';
const C={night:'#2a2148',night2:'#3d2d5e',plum:'#5b3a63',rust:'#b5532f',red:'#b8382f',mustard:'#e0a53a',teal:'#3f8f8c',cream:'#f4e4c1',ink:'#3a2a2a',brown:'#7a4a30',navy:'#2f3f63',skin:'#f2c29b',skin2:'#d99f73',yellow:'#f2c53d',pink:'#e58d7d'};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const pop=x=>{x=cl(x);return x===0?0:1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2)};
const ease=x=>{x=cl(x);return 1-Math.pow(1-x,3)};
const at=(t,s,d=.5)=>cl((t-s)/d);
const g=(tr,s,f='')=>`<g transform="${tr}" ${f}>${s}</g>`;
const cut=(tr,s)=>`<g transform="${tr}"><g filter="url(#cut)">${s}</g></g>`;
const P=(d,f,x='')=>`<path d="${d}" fill="${f}" ${x}/>`;
const R=(x,y,w,h,f,r=6)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}"/>`;
const O=(x,y,r,f,ry=r)=>`<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${ry}" fill="${f}"/>`;
const T=(x,y,s,txt,f=C.ink,a='middle',w=800)=>`<text x="${x}" y="${y}" font-size="${s}" font-weight="${w}" text-anchor="${a}" fill="${f}">${txt}</text>`;
const L=(x1,y1,x2,y2,f,w)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${f}" stroke-width="${w}" stroke-linecap="round"/>`;
const label=(x,y,w,h,txt,s,bg,fg,rot,k)=>k<=0?'':cut(`translate(${x} ${y}) rotate(${rot}) scale(${k})`,R(-w/2,-h/2,w,h,bg,4)+T(0,s*.33,s,txt,fg));

// limb: two bones from (x,y) through elbow to hand
const limb=(p,col,w)=>`<polyline points="${p.map(q=>q.join(',')).join(' ')}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
function flowers(x0,y0,x1,y1){let s='';for(let i=0,y=y0;y<y1;y+=24,i++)for(let x=x0+(i%2)*14;x<x1;x+=28)s+=O(x,y,5.5,CREAM)+O(x,y,2,C.mustard);return s}

function face(o,t){
  const blink=(t*1.0+o.seed)%3.1<.14, sing=o.sing?(.35+.65*Math.abs(Math.sin(t*7+o.seed))):0;
  const ey=blink?3:15;
  let s=O(-46,14,11,C.ink,ey)+O(46,14,11,C.ink,ey);
  if(!blink)s+=O(-42,8,4,'#fff')+O(50,8,4,'#fff');
  s+=O(-72,46,19,C.pink,12)+O(72,46,19,C.pink,12);
  s+=o.sing?O(0,60,18,'#8c2f2c',5+20*sing):P('M-18 54 Q0 72 18 54',  'none',`stroke="${C.ink}" stroke-width="6" stroke-linecap="round"`);
  return s;
}
// feet at y=0, head centre at y=-470. big head on a small body
function person(o,t){
  const sw=Math.sin(t*(o.beat||2.2)*Math.PI/1+o.seed), bob=o.still?Math.sin(t*2+o.seed)*3:Math.abs(sw)*-12;
  const sk=o.skin||C.skin; let s='';
  const a=o.arms;
  if(o.hair==='long')s+=cut(`translate(0 ${bob-470}) rotate(${sw*2})`,P('M-128 0 C-140 -150 140 -150 130 0 C140 80 142 150 120 215 L50 200 L-60 205 L-138 190 C-120 120 -134 70 -128 0Z','#2b1c22'));
  // legs
  if(o.tree){ // standing on one leg
    s+=cut('',limb([[26,-190],[84,-120],[28,-88]],sk,30)+P('M10 -104 h54 q12 22 -8 32 h-46 z',C.yellow));
    s+=cut('',limb([[-14,-190],[-12,-20]],sk,34)+P('M-48 -26 q36 -26 70 0 l4 26 h-78z',C.yellow)+O(-14,-24,16,'#dba92c',6));
  }else{
    const sh=o.outfit==='dress'?C.yellow:'#4a3230';
    s+=cut('',limb([[-32,-180],[-36,-22]],sk,32)+limb([[32,-180],[36,-22]],sk,32)+(o.outfit==='dress'?'':R(-52,-66,32,34,CREAM)+R(20,-66,32,34,CREAM))+P('M-70 0 v-22 q30 -22 52 0 v22z',sh)+P('M18 0 v-22 q30 -22 52 0 v22z',sh));
  }
  // body
  if(o.outfit==='dress'){
    s+=cut(`translate(0 ${bob*.5})`,P('M-58 -372 h116 l12 100 h-140z','#fbf6ea')+
      `<g clip-path="url(#dress)"><rect x="-160" y="-380" width="320" height="260" fill="#33304a"/>${flowers(-150,-340,150,-130)}</g>`+
      P('M-119 -150 L119 -150 L126 -112 q-16 14 -32 0 q-16 14 -31 0 q-16 14 -31 0 q-16 14 -32 0 q-16 14 -31 0 q-16 14 -31 0 q-16 14 -32 0 q-16 14 -32 0z','#fbf6ea'));
  }else{
    s+=cut(`translate(0 ${bob*.5})`,(o.skirt?P('M-62 -236 h124 l30 104 h-184z',C.navy):P('M-64 -236 h128 l8 96 h-62 l-10 -40 l-10 40 h-62z',o.short||C.brown))+
      P('M-66 -370 h132 l8 150 h-148z','#fffaf0')+P('M-28 -372 L0 -330 L28 -372z',sk)+(o.skirt?P('M0 -334 l-26 26 l26 -8 l26 8z',C.navy):'')+R(-66,-234,132,14,C.ink,2)+(o.badge?R(24,-318,26,18,o.badge,2):''));
  }
  if(o.item)s+=g(`translate(0 ${bob*.5})`,o.item(t,sw));
  const sleeve=o.outfit==='dress'?null:'#fffaf0';
  const arms=()=>{for(const p of a(t,sw))s+=cut(`translate(0 ${bob*.5})`,limb(p,sk,28)+(sleeve?limb([p[0],[p[0][0]*.45+p[1][0]*.55,p[0][1]*.45+p[1][1]*.55]],sleeve,40):'')+O(p[2][0],p[2][1],19,sk))};
  if(o.hair!=='long')arms();
  // head
  let h=O(-122,10,20,sk)+O(122,10,20,sk)+P('M-122 -10 C-122 -140 122 -140 122 -10 C126 90 60 118 0 118 C-60 118 -126 90 -122 -10Z',sk)+face(o,t);
  s+=cut(`translate(0 ${bob-470}) rotate(${sw*2.5})`,h);
  const hc=o.hc||'#2b1c22';
  const hair={
    long:P('M-134 40 C-160 -160 150 -170 134 40 L128 90 C116 20 90 -40 34 -88 C10 -20 -40 20 -58 120 L-62 200 L-134 180 C-124 120 -138 90 -134 40Z',hc),
    bowl:P('M-134 10 C-150 -160 150 -160 134 10 L108 -16 L70 -34 L30 -26 L-12 -38 L-60 -24 L-104 -18Z',hc),
    spike:P('M-132 6 L-150 -60 L-112 -66 L-112 -128 L-62 -110 L-34 -160 L4 -118 L52 -156 L68 -108 L118 -116 L114 -62 L148 -48 L132 6 L98 -40 L40 -52 L-20 -38 L-90 -44Z',hc),
    crew:P('M-128 -8 C-136 -140 136 -140 128 -8 L104 -56 C40 -84 -40 -84 -104 -56Z',hc)
  }[o.hair];
  s+=cut(`translate(0 ${bob-470}) rotate(${sw*2.5})`,hair+(o.hair==='long'&&o.outfit!=='dress'?O(112,-62,16,C.red):''));
  if(o.front)s+=g(`translate(0 ${bob*.5})`,o.front(t,sw));
  if(o.hair==='long')arms();
  return s;
}
const wai=(t)=>[[[-62,-350],[-116,-262],[-10,-292-3*Math.sin(t*2)]],[[62,-350],[116,-262],[10,-292-3*Math.sin(t*2)]]];
const guitar=(col)=>(t,sw)=>cut(`rotate(${-14+sw*3} 0 -250)`,R(20,-268,210,20,C.brown,3)+R(222,-280,46,42,C.ink)+P('M-110 -258 C-116 -320 -46 -312 -34 -288 C-10 -312 40 -306 36 -258 C40 -208 -10 -204 -34 -228 C-46 -200 -116 -196 -110 -258Z',col)+O(-36,-258,20,CREAM)+[-6,0,6].map(d=>L(-80,-258+d,226,-258+d,'#fff3',2)).join('')+R(-88,-272,12,28,C.ink,2));
const strum=(t,sw)=>[[[-62,-350],[-112,-280],[-40+sw*4,-248+Math.sin(t*22)*13]],[[62,-350],[128,-300],[134+sw*10,-296]]];
const GIRL={seed:.3,hair:'long',outfit:'dress'};
const BAND={
 singer:{...GIRL,sing:1,arms:(t,sw)=>[[[-62,-350],[-124,-280],[-14,-330]],[[62,-350],[140,-330],[186,-430+sw*22]]],front:()=>cut('',R(-14,-372,20,62,C.ink,8)+O(-4,-380,21,'#8b8794'))},
 guitar:{seed:1.4,hair:'spike',badge:C.red,arms:strum,item:guitar(C.red),skin:C.skin2},
 bass:{seed:2.6,hair:'bowl',badge:C.teal,arms:strum,item:guitar(C.teal)},
 drum:{seed:.9,hair:'crew',badge:C.mustard,sing:0,arms:(t)=>[[[-62,-350],[-124,-310],[-120,-300-70*Math.abs(Math.sin(t*8.6))]],[[62,-350],[124,-310],[120,-300-70*Math.abs(Math.cos(t*8.6))]]],skin:C.skin2}
};
const lamp=(x,y,h)=>cut(`translate(${x} ${y})`,R(-6,-h,12,h,'#1d1733')+R(-6,-h,70,10,'#1d1733')+R(44,-h+6,42,16,C.yellow,8))+`<circle cx="${x+64}" cy="${y-h+14}" r="110" fill="url(#glow)"/>`;
const note=(x,y,r,c)=>cut(`translate(${x} ${y}) rotate(${r})`,O(-14,30,20,c,15)+R(0,-50,9,82,c,2)+P('M0 -50 q46 8 40 50 q-14 -26 -40 -24z',c));

function s1(t){ // night street, the storyteller
  const cam=ease(t/4.6); let s=R(0,0,W,H,C.night,0);
  s+=cut(`translate(${-20*cam} 0)`,P('M-60 620 C200 520 420 640 660 560 S1000 520 1200 600 V1300 H-60Z',C.night2));
  for(let i=0;i<22;i++)s+=O((i*197)%W,60+(i*131)%480,3+2*Math.abs(Math.sin(t*2+i)),'#f8e3a5');
  s+=cut(`translate(${870-14*cam} 250)`,O(0,0,74,C.yellow)+O(-24,-14,12,'#dba92c')+O(20,22,16,'#dba92c'));
  s+=cut(`translate(${-34*cam} 0)`,P('M-40 1130 V900 q60 -90 120 0 q50 -70 110 10 V1130Z','#4b2f58')+P('M830 1130 V930 q70 -100 140 -10 q70 -50 180 30 V1130Z','#4b2f58'));
  s+=cut(`translate(${200-46*cam} 1130)`,R(-14,-250,10,250,'#1d1733')+R(80,-250,10,250,'#1d1733')+L(-8,-20,84,-230,'#1d1733',7)+R(-96,-430,270,185,C.teal)+R(-78,-412,234,149,'#7cc9c0'));
  s+=lamp(80-60*cam,1130,330)+lamp(850-60*cam,1130,360);
  s+=cut('',R(-40,1120,W+80,230,'#6b3b4e',0)); 
  for(let i=0;i<7;i++)s+=R(i*190-((t*60)%190),1226,96,12,'#e9cf9a',3);
  const bx=1300-t*560; // passing motorbike
  s+=cut(`translate(${bx} 1300)`,O(-70,-26,34,C.ink)+O(74,-26,34,C.ink)+O(-70,-26,13,CREAM)+O(74,-26,13,CREAM)+P('M-104 -66 L-40 -96 L10 -78 L70 -104 L92 -60 L30 -36 L-50 -38Z',C.red)+P('M-104 -92 h60 v14 h-60z',C.yellow));
  s+=cut(`translate(0 ${10*cam})`,P('M-40 1340 L1120 1310 V2000 H-40Z','#8d5a4c')+P('M-40 1340 L1120 1310 V1352 L-40 1382Z','#b57c62'));
  s+=cut('translate(120 1660)',R(-150,-170,250,26,C.cream)+R(-120,-150,20,190,'#c9b38a')+R(54,-150,20,190,'#c9b38a')+R(-40,-290,150,130,'#5c6a92',26)+R(-14,-262,22,82,'#8d5a4c')+R(26,-262,22,82,'#8d5a4c')+R(64,-262,22,82,'#8d5a4c'));
  const k=pop(at(t,.5,.55)); if(k>0){s+=O(590,1690,150,'#0003',24)+g(`translate(590 1690) scale(${1.42*k})`,person({...GIRL,still:1,tree:1,arms:wai},t))}
  s+=label(540,360,820,150,'เรื่องเล่าวงเพื่อนมัธยม',82,CREAM,C.ink,-3,pop(at(t,1.3)));
  s+=label(330,505,330,100,'พ.ศ. 2545',60,C.red,CREAM,2,pop(at(t,1.9)));
  return s;
}
function s2(t){ // contest stage
  const z=1+.035*ease(t/6), sway=Math.sin(t*.8)*10; let s=R(0,0,W,H,'#6e2f35',0);
  s+=g(`translate(${540+sway*.4} 900) scale(${z}) translate(-540 -900)`,
    cut('',R(70,300,940,1100,'#d98d4a')+[0,1,2,3,4,5,6,7,8].map(i=>i%2?P(`M540 1250 L${i*140-60} 200 L${i*140+80} 200Z`,'#eab765'):'').join(''))+
    [220,540,860].map((x,i)=>`<path d="M${x} 330 L${x-150+90*Math.sin(t*1.6+i*2)} 1380 L${x+150+90*Math.sin(t*1.6+i*2)} 1380Z" fill="#fff3c4" opacity=".26"/>`).join(''));
  for(const m of [0,1])s+=cut(m?`translate(${W-sway} 0) scale(-1 1)`:`translate(${sway} 0)`,P('M-60 150 H230 C200 500 150 700 190 1420 H-60Z',C.red)+P('M60 150 H100 C90 600 60 900 80 1420 H40Z','#962b28')+P('M160 150 H190 C170 500 120 800 140 1420 H115Z','#962b28'));
  s+=cut('',P(Array.from({length:7},(_,i)=>`M${i*180-60} 120 h190 v110 q-95 90 -190 0z`).join(' '),'#a5322c'));
  s+=label(540,360,760,130,'ประกวดวงดนตรีมัธยม',72,C.mustard,C.ink,0,pop(at(t,.25)));
  s+=cut('',P('M-40 1330 H1120 V1540 H-40Z',C.brown)+R(-40,1330,1160,26,'#a56a45',0));
  const who=(o,x,y,k,d)=>{const p=pop(at(t,d,.5));return p>0?O(x,y,110*k,'#0003',16)+g(`translate(${x} ${y}) scale(${k*p})`,person({...o,beat:1.37},t)):''};
  for(let i=0;i<5;i++){const u=((t*.33+i*.21)%1);if(t>1.6)s+=g('',note(120+i*205+30*Math.sin(u*6+i),1000-u*520,20*Math.sin(u*7+i),[C.teal,C.mustard,CREAM,C.red,C.navy][i]),`opacity="${cl(u*6)*cl((1-u)*5)}"`)}
  // drummer behind the kit
  s+=cut('',R(290,1160,500,190,'#8f3a35',4)+R(290,1160,500,22,C.mustard,4));
  s+=who(BAND.drum,540,1120,.98,.45);
  if(t>.45)s+=g(`translate(540 1172) scale(${pop(at(t,.45,.5))})`,cut('',L(-190,0,-170,-210,'#8b8794',8)+L(190,0,170,-210,'#8b8794',8)+O(-170,-212,76,C.yellow,14+4*Math.sin(t*17))+O(170,-212,76,C.yellow,14+4*Math.cos(t*17)))+cut('',R(-150,-190,110,80,C.teal,10)+R(40,-190,110,80,C.teal,10)+O(-95,-190,55,CREAM,14)+O(95,-190,55,CREAM,14))+cut('',O(0,-66,100+3*Math.sin(t*17),C.teal)+O(0,-66,82,CREAM))+cut('',P('M0 -118 l14 34 l37 3 l-28 24 l9 36 l-32 -20 l-32 20 l9 -36 l-28 -24 l37 -3z',C.red)));
  s+=who(BAND.guitar,205,1440,1.02,.7)+who(BAND.bass,845,1440,1.02,.95);
  s+=who(BAND.singer,535,1525,1.04,1.25);
  // audience
  let a=R(-60,1775,1200,300,'#35233f',0);for(let i=0;i<9;i++){const y=1720+22*(i%2)+-Math.abs(Math.sin(t*4.3+i*.9))*22,x=i*135;a+=O(x,y,72,'#35233f')+R(x-84,y+50,168,300,'#35233f',50);if(i%2)a+=limb([[x+60,y+90],[x+92,y+10],[x+76+10*Math.sin(t*8.6),y-90]],'#35233f',34)}
  s+=cut('',a);
  return s;
}
function s3(t){ // timeline
  let s=R(0,0,W,H,'#ecd3a0',0);
  s+=cut('',P('M-40 1500 C260 1400 520 1560 760 1450 S1060 1470 1140 1430 V2000 H-40Z',C.teal))+cut('',P('M-40 1640 C240 1560 560 1700 1140 1600 V2000 H-40Z','#2f6f70'));
  for(let i=0;i<9;i++)s+=O(60+i*125,120+30*(i%2),9,'#d3ad6c');
  s+=label(540,235,760,130,'เส้นทางของวง',88,C.red,CREAM,-2,pop(at(t,.15)));
  const y=[520,830,1140], k=ease(at(t,.5,2.6));
  s+=cut('',R(193,420,14,20+840*k,C.ink));
  const rows=[['2543','ตั้งวงกับเพื่อน',C.mustard,cut('',R(-88,-58,176,116,C.ink,12)+R(-70,-42,140,46,C.mustard)+O(-36,-18,15,CREAM)+O(36,-18,15,CREAM)+P('M-46 58 l12 -34 h68 l12 34z','#6a5450'))],
   ['2544','ซ้อมหลังเลิกเรียน',C.pink,g('translate(-22 128) scale(.5)',guitar(C.red)(0,0))],
   ['2545','ขึ้นเวทีประกวด',C.yellow,cut('',P('M-52 -70 h104 q4 90 -36 100 v26 h26 v20 h-84 v-20 h26 v-26 q-40 -10 -36 -100z',C.mustard)+`<path d="M-52 -54 q-42 0 -28 40 q8 20 34 22 M52 -54 q42 0 28 40 q-8 20 -34 22" fill="none" stroke="${C.mustard}" stroke-width="13"/>`+P('M0 -48 l9 20 l22 2 l-17 14 l6 22 l-20 -12 l-20 12 l6 -22 l-17 -14 l22 -2z',CREAM))]];
  rows.forEach((r,i)=>{const p=pop(at(t,.7+i*.85));if(p<=0)return;const w=Math.sin(t*2+i)*1.2;
    s+=cut(`translate(200 ${y[i]}) scale(${p})`,O(0,0,34,C.red)+O(0,0,14,CREAM));
    s+=g(`translate(640 ${y[i]}) rotate(${(i%2?1.5:-1.5)+w}) scale(${p})`,cut('',R(-370,-122,740,244,CREAM,8))+cut('translate(-235 0)',R(-105,-95,210,190,r[2],6))+g(`translate(-235 0) rotate(${w*3})`,r[3])+T(-100,-14,78,r[0],C.red,'start')+T(-100,58,50,r[1],C.ink,'start',700))});
  const k2=pop(at(t,3.1,.55));if(k2>0)s+=O(800,1850,110,'#0003',16)+g(`translate(800 1850) scale(${.9*k2})`,person({...GIRL,sing:0,beat:1.37,arms:(t,sw)=>[[[-62,-350],[-130,-370],[-150,-470+sw*16]],[[62,-350],[116,-280],[70,-215]]]},t));
  s+=label(355,1560,560,120,'แล้วเรื่องก็เริ่มขึ้น…',58,CREAM,C.ink,-3,pop(at(t,3.6)));
  return s;
}
const CUTS=[0,4.6,10.4,16.4]; const DUR=16.4;
function frame(t){
  const i=t<CUTS[1]?0:t<CUTS[2]?1:2, u=t-CUTS[i]; let s=[s1,s2,s3][i](u);
  // paper-sheet wipe: a sheet slides up, covers the cut, slides away
  for(const c of [CUTS[1],CUTS[2]]){const v=(t-c)/.42;if(Math.abs(v)<1){const y=v<0?H*(-v)**1.6:-H*(v**1.6)-0;s+=cut(`translate(0 ${y})`,P('M-40 -60 '+Array.from({length:15},(_,i)=>`L${i*80-20} ${i%2?-80:-30}`).join(' ')+' V1990 H-40Z',c===CUTS[1]?C.mustard:C.teal))}}
  return s;
}
