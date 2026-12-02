const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(6000);

 await pg.waitForTimeout(1500); await pg.evaluate(()=>location.reload()); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(9000);
 console.log(await pg.evaluate(async()=>{ const o=await TMSHUB.store('punchm').all(); return ['pmlegacy1','pmlegacy2'].map(k=>k+':'+JSON.stringify((o[k].sns||[]).map(z=>z.sn+'|'+z.raw+'|'+z.open+'|'+(z.cby||'')))).join('\n'); }));
 const f=await (await pg.$('#f-plan')).contentFrame();
 await f.fill('#pkq-qp','6782'); await pg.waitForTimeout(800); await f.click('[data-pkst="closed"]'); await pg.waitForTimeout(800);
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), f.click('[data-pkxl="list"]')]); if(dl){ await dl.saveAs('/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk.xlsx'); console.log('xlsx ok'); }
 console.log(E.slice(0,3)); await b.close(); })();
