const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1280,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 const login=async()=>{ await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); if(await pg.$('#u')){ await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); } await pg.waitForTimeout(8000); await pg.evaluate(()=>showTab('mobil')); await pg.waitForTimeout(5000); return (await pg.$('iframe.on')).contentFrame(); };
 let f=await login();
 console.log(await f.evaluate(async()=>{ const r=Object.values(PH).find(x=>x.kind==='pak'&&x.ph.length); if(!r) return 'yok'; r.done={at:Date.now()-7*864e5,by:'t'}; r.up={at:Date.now()-6*864e5,by:'t'}; await PS.put(r.key,r); const r2=Object.values(PH).find(x=>x.kind==='yag'&&x.ph.length); r2.done={at:Date.now(),by:'t'}; r2.up={at:Date.now()-2*864e5,by:'t'}; await PS.put(r2.key,r2); return r.key+' / '+r2.key; }));
 f=await login(); await pg.waitForTimeout(3000);
 console.log(await f.evaluate(()=>Object.values(PH).filter(x=>x.up).map(x=>x.kind+' ph='+x.ph.length+' purged='+JSON.stringify(x.purged||null)).join(' | ')));
 console.log(E.slice(0,3)); await b.close(); })();
