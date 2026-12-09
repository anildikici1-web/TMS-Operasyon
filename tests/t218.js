const { chromium } = require('playwright'); const S='/home/claude/work/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1500,height:1000}}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(2000);
 const f=await (await pg.$('#f-test')).contentFrame();
 const r=await f.evaluate(()=>{ T.kind='cool'; T.refrigerant=T.refrigerant||'R410A';
   const P={ 'P1':{dev:'549',role:'lowP',loc:'s1',sys:1}, 'P2':{dev:'549',role:'highP',loc:'s1',sys:1}, 'T1':{dev:'115',role:'retT',loc:'s1',sys:1}, 'T2':{dev:'115',role:'liqT',loc:'s1',sys:1}, 'A1':{dev:'605',role:'airIn',loc:'e1',sys:1}, 'A2':{dev:'605',role:'airOut',loc:'e1',sys:1} };
   for(const s in P) cfg.probes[s]=Object.assign({name:s},P[s]);
   T.units=Object.assign(T.units||{},{'P1|Pressure':'bar','P2|Pressure':'bar','T1|LineTemperature':'°C','T2|LineTemperature':'°C','A1|AirTemperature':'°C','A1|Humidity':'%RH','A2|AirTemperature':'°C','A2|Humidity':'%RH'});
   try{ T.evaps[0].flow = 3000; }catch(e){}
   const t0=Date.now()-1200e3, smp=[]; for(let i=0;i<240;i++){ const n=()=> (Math.random()-.5); smp.push({t:t0+i*5000,run:1,m:'cool',c:[],p:{P1:{Pressure:7.8+0.05*n()},P2:{Pressure:27.5+0.1*n()},T1:{LineTemperature:12+0.2*n()},T2:{LineTemperature:38+0.2*n()},A1:{AirTemperature:27+0.1*n(),Humidity:47+0.5*n()},A2:{AirTemperature:17+0.1*n(),Humidity:80+0.5*n()}}}); }
   window.__smp=smp; const P2=uncProbes(smp); const R=uncResults(smp,null,P2);
   return {probes:P2.map(p=>[p.s,p.q,+p.mean.toFixed(2),+p.A.toFixed(3),+(p.B||0).toFixed(3),+(p.U||0).toFixed(3)]), res:(R||[]).filter(x=>x.U>0).map(x=>[x.i,x.k,+x.v.toFixed(2),+x.U.toFixed(3),x.top.map(t=>t.n+' '+Math.round(t.f*100)).join('/')]).filter(x=>/q|eer/i.test(x[1]))}; });
 console.log(JSON.stringify(r.probes)); console.log(JSON.stringify(r.res));
 await f.evaluate(()=>{ document.body.insertAdjacentHTML('beforeend','<div id="uncT" style="background:#fff;padding:10px;max-width:1100px">'+uncHTML(window.__smp,null,false)+'</div>'); });
 await (await f.$('#uncT')).screenshot({path:S+'unc.png'});
 console.log('ERR',E.slice(0,5)); await b.close(); })();
