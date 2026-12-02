const { chromium } = require('playwright');
const D='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1500,height:950}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 const r=await f.evaluate(()=>{ T.info.project='6782'; T.info.deviceName='VP3500H3 (I.M.)'; T.systems[0].ref='R513A';
   const t0=Date.now()-3*86400000; rec.samples.length=0; rec.on=false;
   for(let j=0;j<1800;j++){ const idle=j>600&&j<800; const te=2+Math.sin(j/50), c={tEvap:te,tCond:45+Math.cos(j/70),sh:6+Math.sin(j/30),sc:3,tRet:te+6,tLiq:42}; const a=[]; if(!idle){a[0]=c; a[DEVI]={};} rec.samples.push({t:t0+j*2000,run:idle?0:1,c:a,p:{}}); }
   T.rec.start=t0; T.rec.end=null; cfg.win='test'; cfg.showIdle=false; showTab('charts'); drawCharts();
   const fig=[...document.querySelectorAll('.chartsys')].find(x=>x.textContent.includes('CoolZone kıyaslaması')); const svg=fig.querySelector('svg');
   const lab=[...svg.querySelectorAll('text')].map(t=>t.textContent).filter(t=>/:\\d\\d/.test(t)); const d=svg.querySelector('path[stroke]').getAttribute('d');
   return {labels:lab.slice(0,12), M:(d.match(/M/g)||[]).length}; });
 console.log(JSON.stringify(r)); const fig=await f.$('.chartsys:has-text("CoolZone kıyaslaması")'); if(fig) await fig.screenshot({path:D+'cz4.png'});
 console.log(E); await b.close(); })();
