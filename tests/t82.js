const { chromium } = require('playwright');
const D='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1500,height:950}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 const n=await f.evaluate(()=>{ T.info.project='6782'; T.info.deviceName='VP3500H3 (I.M.)'; T.systems[0].ref='R513A';
   const t0=Date.now()-1500*2000; const sm=[]; for(let j=0;j<1500;j++){ const te=2+Math.sin(j/50), c={tEvap:te,tCond:45+Math.cos(j/70),sh:6+Math.sin(j/30),sc:3,tRet:te+6,tLiq:42}; sm.push({t:t0+j*2000,c:{0:c,[DEVI]:{}}}); }
   const h=czChartsHTML(sm,sm[0].t,sm[sm.length-1].t,10000,[],false); document.body.innerHTML='<div id="x" style="width:1400px;background:#fff">'+h+'</div>';
   const p=document.querySelector('#x path[stroke]'); return (p.getAttribute('d').match(/M/g)||[]).length; });
 console.log('M sayısı (1 olmalı):', n); await (await f.$('#x')).screenshot({path:D+'cz3.png',clip:undefined}).catch(e=>console.log(e.message));
 console.log(E); await b.close(); })();
