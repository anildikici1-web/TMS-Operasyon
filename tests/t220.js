const { chromium } = require('playwright'); const S='/home/claude/work/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1500,height:1100}}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(2000); const f=await (await pg.$('#f-test')).contentFrame();
 await f.evaluate(()=>{ window.liveVelocity=()=>({v:1.4+Math.random()*0.3,s:'V1'}); T.air.points=[]; showTab('airflow'); });
 await pg.waitForTimeout(500);
 await f.click('#addPt'); await pg.waitForTimeout(300);
 await f.evaluate(()=>{ const p=T.air.points[0]; p.w=600; p.h=500; p.nPer=3; RENDER.airflow(); });
 await f.click('[data-meas]'); await pg.waitForTimeout(300);
 for(let i=0;i<40;i++){ await f.evaluate(()=>{ onSample(); updateAirflow(); }); }
 await pg.waitForTimeout(1000);
 await (await f.$('#tab-airflow .card')).screenshot({path:S+'trav1.png'});
 console.log(await f.evaluate(()=>{const c=pointCalc(T.air.points[0]);return [c.R.total,c.R.N,c.n,c.avg&&c.avg.toFixed(3),c.flow&&c.flow.toFixed(0),c.Uf&&c.Uf.toFixed(0),T.air.points[0].cur,airActive]}));
 for(let i=0;i<60;i++){ await f.evaluate(()=>{ onSample(); updateAirflow(); }); }
 console.log(await f.evaluate(()=>{const c=pointCalc(T.air.points[0]);return [c.R.complete,c.n,airActive]}));
 // round
 await f.click('#addPt'); await f.evaluate(()=>{ const p=T.air.points[1]; p.shape='round'; p.d=400; p.dia=3; RENDER.airflow(); });
 await pg.waitForTimeout(500); await (await f.$$('#tab-airflow .card'))[1].screenshot({path:S+'trav2.png'});
 console.log('ERR',E.slice(0,5)); await b.close(); })();
