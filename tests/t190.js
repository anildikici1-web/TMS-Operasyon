const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('proses')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-proses')).contentFrame();
 const sn=await f.evaluate(()=>{ const c={}; for(const r of Object.values(R)) if(r.status==='done') c[r.k]=(c[r.k]||0)+1; const k=Object.keys(c).sort((a,b)=>c[b]-c[a])[0]; const u=UNITS.find(x=>x.k===k); return u&&u.sn; }); console.log('sn',sn);
 await f.fill('#dq',sn); await f.click('[data-act="dfind"]'); await pg.waitForTimeout(1500);
 await f.click('[data-act="dqr"]'); await f.waitForFunction(()=>!document.querySelector('[data-act="dqr"]').disabled,{timeout:120000}); await pg.waitForTimeout(1000);
 const href=await f.locator('#qrInfo a').getAttribute('href'); console.log(href);
 const c2=await b.newContext({viewport:{width:390,height:844}}); const p2=await c2.newPage(); await p2.goto(href); console.log((await p2.locator('body').innerText()).slice(0,700)); await p2.screenshot({path:S+'/qrpage.png',fullPage:true});
 const links=await p2.locator('a.b').evaluateAll(a=>a.map(x=>x.href)); for (const l of links.slice(0,3)) { const r=await c2.request.get(l); console.log(l.split('/').slice(-2).join('/'), r.status(), r.headers()['content-type'], (await r.body()).length); }
 console.log(E.slice(0,3)); await b.close(); })();
