const { chromium } = require('playwright');
const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1500,height:1000}}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 await f.evaluate(()=>{ T.kind='cool'; T.systems[0].ref='R513A'; T.evaps[0].flow=8000; if(T.conds[0]) T.conds[0].flow=18000; });
 await f.check('#simOn'); await f.click('#btnConn'); await f.waitForTimeout(2500);
 await f.evaluate(()=>{ const t0=Date.now()-1800e3; const p=JSON.parse(JSON.stringify(Object.fromEntries(Object.entries(live).map(([k,v])=>[k,Object.fromEntries(Object.entries(v.vals).map(([a,b])=>[a,b.v]))]))));
   rec.samples=[]; for(let i=0;i<300;i++){ rec.samples.push({t:t0+i*5000,p,c:[],m:'cool',run:1}); } T.rec.start=t0; T.rec.end=t0+299*5000; });
 await f.evaluate(()=>recalcCompute().then(o=>{ rec.samples=o; }));   // eski kayıt
 await f.evaluate(()=>{ T.evaps[0].flow=10000; });
 await f.evaluate(()=>recalcDialog()); await f.waitForTimeout(3000);
 await f.waitForSelector('#rcGo:not([disabled])',{timeout:20000});
 console.log(await f.$eval('#rcB',x=>x.innerText.split('\n').filter(l=>/capacity|kapasite|Debi|flow/i.test(l)).slice(0,6).join(' | ')));
 await pg.screenshot({path:SP+'rc.png'});
 const [pop]=await Promise.all([ctx.waitForEvent('page'), f.click('#rcRep')]); await pop.waitForTimeout(3000); console.log('preview', (await pop.evaluate(()=>document.body.innerText)).slice(0,120).replace(/\n/g,' '));
 const q0=await f.evaluate(()=>rec.samples[10].c[DEVI].qCool); await f.click('#rcGo'); await f.waitForTimeout(2000); console.log('q', q0, await f.evaluate(()=>rec.samples[10].c[DEVI].qCool));
 console.log(E.slice(0,3)); await b.close(); })();
