const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1200,height:700}});
 for (let k=0;k<3;k++){ await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(800); if(!(await pg.locator('#u').count())) { await pg.evaluate(()=>fetch('/api/logout',{method:'POST'})); await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(800); }
 await pg.fill('#u','adikici'); await pg.fill('#p','1'); const t0=Date.now(); await pg.click('button[type=submit]');
 await pg.waitForURL(/./,{waitUntil:'commit'}); await pg.waitForSelector('#app:not([hidden])',{timeout:90000}); const t1=Date.now()-t0;
 const pt=await pg.evaluate(()=>{ const n=performance.getEntriesByType('navigation')[0]; return {resp:Math.round(n.responseEnd), dcl:Math.round(n.domContentLoadedEventEnd), size:n.transferSize}; });
 console.log('run',k,'app visible',t1,'ms', JSON.stringify(pt)); await pg.evaluate(()=>fetch('/api/logout',{method:'POST'})); }
 await b.close(); })();
