const { chromium } = require('playwright');
const D='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1500,height:950}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 const r=await f.evaluate(()=>{ T.info.project='6782'; T.info.deviceName='VP3500H3 (I.M.)'; T.systems[0].ref='R513A';
   const t0=Date.now()-3000*2000; rec.samples.length=0; for(let j=0;j<3000;j++){ const te=2+Math.sin(j/50), c={tEvap:te,tCond:45+Math.cos(j/70),sh:6+Math.sin(j/30),sc:3,tRet:te+6,tLiq:42}; const a=[]; a[0]=c; a[DEVI]={}; rec.samples.push({t:t0+j*2000,run:1,c:a,p:{}}); }
   cfg.win='rec'; showTab('charts'); drawCharts(); const btns=[...document.querySelectorAll('.chartsys h3')].map(x=>x.textContent.slice(0,30)); 
   const czb=[...document.querySelectorAll('[data-chx]')].filter(x=>/soğutma kapasitesi/i.test(x.closest('figcaption').textContent)); return {btns, n:czb.length}; });
 console.log(JSON.stringify(r));
 await f.evaluate(()=>{ const b=[...document.querySelectorAll('[data-chx]')].find(x=>/Toplam soğutma kapasitesi/.test(x.closest('figcaption').textContent)&&x.closest('.chartsys').textContent.includes('CoolZone')); b.click(); });
 await pg.waitForTimeout(1500); await pg.screenshot({path:D+'fs1.png'});
 console.log(await f.evaluate(()=>[document.querySelector('#chfs')&&!document.querySelector('#chfs').hidden, (document.querySelector('#fsBody path[stroke]')||{getAttribute:()=>''}).getAttribute('d').split('M').length-1, document.querySelector('#fsLeg').textContent]));
 console.log(await f.evaluate(()=>{ const r=e=>{const b=document.querySelector(e).getBoundingClientRect(); return [Math.round(b.top),Math.round(b.bottom)];}; return {body:r('#fsBody'),svg:r('#fsBody svg'),stat:r('#fsStat'),win:innerHeight}; })); console.log(E); await b.close(); })();
