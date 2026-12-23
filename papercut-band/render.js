// node render.js            -> frames/NNNN.jpg (12 fps, stop-motion)   node render.js 1.2,3 -> test_*.jpg
const {chromium}=require('playwright'),fs=require('fs');const FPS=12,D=16.4;
(async()=>{const b=await chromium.launch();const only=process.argv[2]&&process.argv[2].split(',').map(Number);
const n=Math.round(FPS*D),jobs=only?only.map(t=>[t,`test_${t}.jpg`]):Array.from({length:n},(_,i)=>[i/FPS,`frames/${String(i).padStart(4,'0')}.jpg`]);fs.mkdirSync('frames',{recursive:true});
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+__dirname+'/page.html');await p.evaluate(()=>{seek(0);return document.fonts.load('80px TH','ก')});
while(jobs.length){const [t,f]=jobs.shift();await p.evaluate(t=>seek(t),t);await p.screenshot({path:f,type:'jpeg',quality:93})}}));await b.close()})();
