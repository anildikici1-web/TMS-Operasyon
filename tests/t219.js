const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1500,height:1000}}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(2000); const f=await (await pg.$('#f-test')).contentFrame();
 await f.evaluate(()=>{ T.kind='cool'; const P={ 'P1':{dev:'549',role:'lowP',loc:'s1',sys:1}, 'T1':{dev:'115',role:'retT',loc:'s1',sys:1}, 'A1':{dev:'605',role:'airIn',loc:'e1',sys:1}, 'A2':{dev:'605',role:'airOut',loc:'e1',sys:1} };
   for(const s in P) cfg.probes[s]=Object.assign({name:s},P[s]); T.evaps[0].flow=3000;
   const t0=Date.now()-1200e3; rec.samples=[]; for(let i=0;i<240;i++){ const n=()=>(Math.random()-.5); rec.samples.push({t:t0+i*5000,run:1,m:'cool',c:[],p:{P1:{Pressure:7.8+0.05*n()},T1:{LineTemperature:12+0.2*n()},A1:{AirTemperature:27+0.1*n(),Humidity:47+0.5*n()},A2:{AirTemperature:17+0.1*n(),Humidity:80+0.5*n()}}}); }
   T.rec.start=t0; T.rec.end=t0+239*5000; });
 await f.evaluate(async()=>{ rec.samples=await recalcCompute(); });
 const h=await f.evaluate(async()=>await buildReport({type:'tms',lang:'en',sec:repDefaults('tms'),hide:new Set(),ro:{},id:'r1',ids:[T.id],rmap:{}}));
 const i=h.indexOf('Measurement Uncertainty'); console.log('found',i>0, h.slice(i,i+200).replace(/<[^>]+>/g,' ').replace(/\s+/g,' '));
 console.log('ERR',E.slice(0,5)); await b.close(); })();
