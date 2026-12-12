// Windows, Node 22 and Edge. Run with node layout_check.mjs <HTML file> ...
// Exercise standalone output, including changes of width without a reload. Uses a disposable local Edge profile.
import {spawn} from 'node:child_process';
import {dirname,join,resolve,basename} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {writeFileSync} from 'node:fs';
import {once} from 'node:events';
import {execFileSync} from 'node:child_process';

const here = dirname(fileURLToPath(import.meta.url));
const files = process.argv.slice(2);
if (!files.length) throw Error('Expected path to tracker or report');
const port=Number(execFileSync('powershell.exe',['-NoProfile','-Command',
  '$taken = (Get-NetTCPConnection -State Listen -ErrorAction Stop).LocalPort; 8090..8099 + 8080..8089 | Where-Object { $_ -notin $taken } | Select-Object -First 1'
],{encoding:'utf8'}).trim());
if(!(port>=8080&&port<=8099)) throw Error('No free reserved port');
console.log('Edge port',port);
const edge = spawn('C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe', [
  '--headless=new','--no-first-run','--disable-gpu','--remote-debugging-port='+port,
  '--user-data-dir=' + join(here,'edge-profile'), 'about:blank'
],{stdio:'ignore'});
const exited = once(edge,'exit');
const pending = new Map();
let seq = 0, ws;
async function connect(){
  for(let n=0;n<70;n++){
    let pages;
    try {pages=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()} catch {}
    const page=pages?.find(p=>p.type==='page');
    if(page){
      ws=new WebSocket(page.webSocketDebuggerUrl);
      ws.addEventListener('message',ev=>{
        const m=JSON.parse(ev.data);
        pending.get(m.id)?.(m);
      });
      await once(ws,'open');
      return;
    }
    await new Promise(ok=>setTimeout(ok,150));
  }
  throw Error('Edge did not start');
}
function send(method,params={}){
  return new Promise((accept,reject)=>{
    const id=++seq;
    const timer=setTimeout(()=>reject(Error('Timeout: '+method)),15000);
    pending.set(id,m=>{
      clearTimeout(timer);
      pending.delete(id);
      if (m.error) reject(Error(m.error.message));
      else accept(m.result);
    });
    ws.send(JSON.stringify({method,params,id}));
  });
}
async function evaluate(expression) {
  const {result,exceptionDetails}=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  if(exceptionDetails) throw Error(exceptionDetails.exception?.description || exceptionDetails.text);
  return result.value;
}
function inspect(){
  const all = s=>[...document.querySelectorAll(s)];
  const label = el=>(el.closest('section')?.id||'header')+' '+el.tagName+'.'+el.className;
  const problems = new Set();
  const check = (ok,why)=>{if(!ok) problems.add(why)};
  const free = all('article.card > .free').map(el=>{
    const card=el.parentElement;
    const style=getComputedStyle(card);
    const available=card.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight);
    const used=el.getBoundingClientRect().width;
    const range=document.createRange();
    range.selectNodeContents(el);
    const lines=[...range.getClientRects()].filter(r=>r.width>0);
    check(Math.abs(available-used)<2 && el.getClientRects().length===1,'narrow or split '+label(el));
    check(el.scrollWidth<=el.clientWidth+1,'overflow '+label(el));
    return [el.closest('section').id, Math.round(used),Math.round(available),Math.round(Math.max(...lines.map(r=>r.width))),el.textContent.length];
  });
  let prose, kv;
  if (window.Tracker) {
    const data=JSON.parse(document.getElementById('tracker-data').textContent);
    check(all('main > section').length===data.sections.length,'missing sections');
    check(free.length>0,'missing custom cards');
    data.sections.forEach((s,i)=>{
      if(s.type!=='html') return;
      const inputs=s.items||[s];
      const actual=document.querySelectorAll('#sec-'+(i+1)+' > .cards > .card > .free');
      check(inputs.length===actual.length,'missing HTML card');
      inputs.forEach((it,j)=>{
        const original=document.createElement('div');
        original.innerHTML=it.html||'';
        check(original.textContent===actual[j]?.textContent,'custom text changed');
      });
    });
  } else {
    const sections=all('main section');
    check(sections.length>0,'missing sections');
    // A narrow block can display every word and still leave half a wide section blank.
    const blocks=all('main section > p, main section > .bullets, .remaining-panel > h3, .remaining-summary, figure.diagram > figcaption');
    prose=blocks.filter(el=>el.clientWidth).length;
    for (const el of blocks) {
      if (!el.clientWidth) continue;
      const parent=el.parentElement;
      const cs=getComputedStyle(parent);
      const available=parent.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);
      check(Math.abs(el.getBoundingClientRect().width-available)<2,'narrow prose '+label(el));
    }
    const section=document.querySelector('#kv');
    if (location.pathname.includes('llm-architecture-papers') || section) {
      check(sections.length>=10 && section,'missing report');
      const frame=document.querySelector('#kv > .table-wrap');
      const rect=frame.getBoundingClientRect();
      const paragraphs=all('#kv > p:not([class])').slice(0,3);
      check(paragraphs.length===3,'missing KV paragraphs');
      kv={table:Math.round(rect.width),paragraphs:[],lastGlyph:[]};
      for(const block of paragraphs){
        const box=block.getBoundingClientRect();
        const range=document.createRange();
        range.selectNodeContents(block);
        const end=Math.max(...[...range.getClientRects()].map(line=>line.right));
        kv.paragraphs.push(Math.round(box.width));
        kv.lastGlyph.push(Math.round(end-rect.left));
        check(Math.abs(box.left-rect.left)<1 && Math.abs(box.right-rect.right)<1,'KV paragraph and table edges differ');
        if (innerWidth>=1400) check(end>rect.right-100,'KV lines wrap too soon');
      }
      if(innerWidth<600) check(frame.scrollWidth>frame.clientWidth && getComputedStyle(frame).overflowX==='auto','mobile table scroll missing');
    }
  }
  // Hidden decorative hero circles intentionally overhang. Measure actual text instead.
  const right=document.documentElement.clientWidth;
  const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  const range=document.createRange();
  let count=0;
  while(walk.nextNode()){
    const t=walk.currentNode, el=t.parentElement;
    if(!t.data.trim()||el.closest('script,style,svg,noscript')) continue;
    range.selectNodeContents(t);
    const rects=[...range.getClientRects()];
    if(!rects.length) continue;
    count++;
    if(rects.some(r=>r.left < -2 || r.right > right+2)){
      let scroll=false;
      for(let n=el;n && n!==document.body;n=n.parentElement){
        if(['auto','scroll'].includes(getComputedStyle(n).overflowX) && n.scrollWidth>n.clientWidth){ scroll=true; break; }
      }
      check(scroll,'offscreen '+label(el));
    }
  }
  for(const el of all('body *')){
    if(!el.clientWidth || el.matches('header.hero')) continue;
    const cs=getComputedStyle(el);
    const hidden=val=>['hidden','clip'].includes(val);
    if((hidden(cs.overflowX)&&el.scrollWidth>el.clientWidth+2)||(hidden(cs.overflowY)&&el.scrollHeight>el.clientHeight+2))
      problems.add('clipping '+label(el));
  }
  for(const el of all('svg text')){
    // Rotated axis titles have a local bounding box before rotation. Compare both in viewport coordinates.
    const svg=el.ownerSVGElement.getBoundingClientRect(), b=el.getBoundingClientRect();
    if(svg.width) check(b.left>=svg.left-1 && b.top>=svg.top-1 && b.right<=svg.right+1 && b.bottom<=svg.bottom+1,
      'SVG '+el.closest('section')?.id+' '+el.textContent.slice(0,40));
  }
  check(count>10,'empty page');
  return {width:innerWidth,free,count,prose,kv,problems:[...problems].slice(0,12)};
}
try {
  await connect();
  await send('Page.enable');
  for(const file of files){
    const url=pathToFileURL(resolve(file)).href;
    const {errorText}=await send('Page.navigate',{url});
    if(errorText) throw Error(errorText);
    for(let n=0;n<100;n++){
      if(await evaluate('document.readyState==="complete" && location.href==='+JSON.stringify(url))) break;
      if(n===99) throw Error('Page did not load');
      await new Promise(ok=>setTimeout(ok,50));
    }
    const widths=[2000,1400,380,768,1024,2222,2560,320,2000];
    for(const width of widths){
      await send('Emulation.setDeviceMetricsOverride',{width,height:1100,deviceScaleFactor:1,mobile:false});
      await evaluate('document.fonts.ready.then(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true)))))');
      const result=await evaluate('('+inspect.toString()+')()');
      console.log(basename(file),JSON.stringify(result));
      if(result.problems.length) process.exitCode=1;
      if(process.env.CAPTURE && result.kv && [2000,380].includes(width)){
        await evaluate('document.querySelector("#kv").scrollIntoView({behavior:"instant"})');
        const {data}=await send('Page.captureScreenshot',{format:'png'});
        writeFileSync(join(here,'kv-'+width+'.png'),Buffer.from(data,'base64'));
      }
      if(process.env.CAPTURE && [1400,380].includes(width) && result.free.length){
        const clip=await evaluate('(()=>{const r=document.querySelector("article.card > .free").closest("section").getBoundingClientRect();return {x:0,y:r.top+scrollY,width:innerWidth,height:Math.min(2400,r.height),scale:1}})()');
        const {data}=await send('Page.captureScreenshot',{format:'png',clip,captureBeyondViewport:true});
        writeFileSync(join(here,basename(file)+'-'+width+'.png'), Buffer.from(data,'base64'));
      }
    }
  }
} finally {
  try {if(ws) await send('Browser.close'); else edge.kill()} catch {edge.kill()}
  ws?.close();
  await exited;
}
