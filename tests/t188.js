const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('proses')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-proses')).contentFrame();
 const sn=await f.evaluate(()=>{ const u=UNITS.find(x=>x.sn); return u&&u.sn; }); console.log('sn',sn);
 await f.fill('#dq',sn); await f.click('[data-act="dfind"]'); await pg.waitForTimeout(1500);
 await f.click('[data-act="dqr"]'); await pg.waitForTimeout(8000);
 const fr=await f.$('#qrPrintFr'); const lab=fr? await (await fr.contentFrame()).content():''; console.log('label', lab.length, /svg/.test(lab));
 if (fr) { require('fs').writeFileSync(S+'/lab.html', lab); const p2=await b.newPage({viewport:{width:189,height:189},deviceScaleFactor:4}); await p2.setContent(lab); await p2.screenshot({path:S+'/qrlab.png'}); }
 console.log('info', await f.locator('#qrInfo').innerText());
 const href=await f.locator('#qrInfo a').getAttribute('href'); console.log(href);
 const c2=await b.newContext(); const r=await c2.request.get(href); console.log('public', r.status(), r.headers()['content-type'], (await r.body()).length, r.headers()['content-disposition']);
 const r2=await c2.request.get('http://127.0.0.1:8099/q/AAAAAAAAAAAAAAA'); console.log('bad', r2.status());
 const r3=await c2.request.get('http://127.0.0.1:8099/api/kv/qr'); console.log('kv public', r3.status());
 console.log(E.slice(0,3)); await b.close(); })();
