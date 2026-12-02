const { chromium } = require('playwright');
const D='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1500,height:950}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 const r=await f.evaluate(()=>{ T.info.project='6782'; T.info.deviceName='VP3500H3 (I.M.)'; T.systems[0].ref='R513A';
   const R=czCycle(T,i=>({tEvap:2,tCond:45,sh:6,sc:3,tRet:8,tLiq:42}),{}); const o=R.rows[0];
   const k=czShScK(R.comp,'R513A',2,45,11,8), k2=czShScK(R.comp,'R513A',2,45,6,3), raw=czPoly(R.comp.Q,2,45);
   const kNoM=czShScK(Object.assign({},R.comp,{M:null}),'R513A',2,45,11,8);
   return {key:R.C.key, raw, k, k2, kNoM, E:[o.E.qCool,o.E.mflow,o.E.sh,o.E.sc], E2:o.E2&&[o.E2.qCool,o.E2.mflow,o.E2.sh,o.E2.sc]}; });
 console.log(JSON.stringify(r,null,1));
 await f.evaluate(()=>{ czUpdate([{tEvap:2,tCond:45,sh:6,sc:3,tRet:8,tLiq:42}]); });
 await f.evaluate(()=>showTab('monitor')); await pg.waitForTimeout(800);
 await f.evaluate(()=>{ czUpdate([{tEvap:2,tCond:45,sh:6,sc:3,tRet:8,tLiq:42}]); });
 const el=await f.$('#czBody'); if(el){ await el.scrollIntoViewIfNeeded(); await el.screenshot({path:D+'cz2.png'}); }
 console.log(await f.evaluate(()=>{ const c={tEvap:2,tCond:45,sh:6,sc:3,tRet:8,tLiq:42}; const sm=[0,1,2].map(j=>({t:Date.now()+j*60000,c:{0:c,[DEVI]:{}}})); const h=czChartsHTML(sm,sm[0].t,sm[2].t,0,[],false); return [h.length, (h.match(/ölçülen SH\/SC/g)||[]).length, (h.match(/sabit SH\/SC/g)||[]).length]; }).catch(e=>'ERR '+e.message));
 console.log(E); await b.close(); })();
