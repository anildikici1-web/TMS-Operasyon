const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1400,height:900}}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 const base='http://127.0.0.1:8099';
 await pg.goto(base+'/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 // before permission: 403
 console.log('before', await pg.evaluate(async()=>(await fetch('/api/kv/ik?map=1')).status), 'tab', await pg.evaluate(()=>permOf('ik')));
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(1500);
 console.log('hrm', await pg.evaluate(()=>JSON.stringify(ORGP().filter(x=>x.tabs&&x.tabs.ik==='e').map(x=>x.en))));
 // place admin on HR manager card
 await pg.evaluate(()=>{const h=ORGP().find(x=>/^human resources manager$/i.test(x.en));const me=DATA.people.find(p=>p.id===SESSION.id);me.pos=h.id;orgSave();}); await pg.waitForTimeout(1500);
 console.log('after', await pg.evaluate(async()=>(await fetch('/api/kv/ik?map=1')).status), 'tab', await pg.evaluate(()=>permOf('ik')));
 await pg.evaluate(()=>showTab('ik')); await pg.waitForTimeout(3000);
 const f=await (await pg.$('#f-ik')).contentFrame();
 console.log('positions', await f.evaluate(async()=>Object.keys(await (await fetch('/api/kv/ik?map=1')).json()).length));
 await f.evaluate(()=>location.hash='kayit'); await pg.waitForTimeout(800);
 await f.fill('#rgAd','Deneme'); await f.fill('#rgSoyad','Aday'); await f.click('#rgSaveTest'); await pg.waitForTimeout(1500);
 const url=await f.inputValue('#qrUrl'); console.log('url',url); await pg.screenshot({path:S+'/ik_qr.png'});
 // candidate in fresh context (no login)
 const c2=await b.newContext({viewport:{width:400,height:850}}); const ap=await c2.newPage(); ap.on('pageerror',e=>E.push('aday:'+e.message));
 console.log('anon kv', (await ap.goto(base+'/api/kv/ik?map=1')).status());
 await ap.goto(url); await ap.waitForTimeout(1200);
 await ap.check('#fOk'); const bb=await (await ap.$('#sig')).boundingBox(); await ap.mouse.move(bb.x+20,bb.y+40); await ap.mouse.down(); await ap.mouse.move(bb.x+120,bb.y+90,{steps:5}); await ap.mouse.up();
 await ap.click('#go'); await ap.waitForTimeout(300);
 for(let i=0;i<28;i++){ const ps=await ap.$$('.pick.m'); await ps[i%4].click(); const ls=await ap.$$('.pick.l'); await ls[(i+1)%4].click(); await ap.click('#next'); await ap.waitForTimeout(80); }
 await ap.waitForTimeout(800); console.log('aday:', (await ap.textContent('#msg')).trim().slice(0,60));
 await ap.goto(url); await ap.waitForTimeout(800); console.log('again:', (await ap.textContent('#msg')).trim().slice(0,40));
 // notification poll
 await pg.evaluate(()=>ikPoll()); await pg.waitForTimeout(1000);
 console.log('badge', await pg.evaluate(()=>document.getElementById('bdg-ik')&&document.getElementById('bdg-ik').textContent), 'iknew', await pg.evaluate(async()=>(await (await fetch('/api/iknew')).text())));
 await f.evaluate(()=>{document.getElementById('qrX').click();location.hash='kisiler'}); await pg.waitForTimeout(25000);
 console.log('list', (await f.locator('#kBody').innerText()).slice(0,120).replace(/\n/g,' | '));
 await f.locator('#kBody tr.click').first().click(); await pg.waitForTimeout(2500);
 console.log('pages', await f.locator('#rBody .page').count());
 await pg.evaluate(()=>ikPoll()); await pg.waitForTimeout(800); console.log('iknew after open', await pg.evaluate(async()=>(await (await fetch('/api/iknew')).text())));
 // general QR
 await f.evaluate(()=>location.hash='kayit'); await pg.waitForTimeout(500); await f.click('#gQr'); await pg.waitForTimeout(800); const gurl=await f.inputValue('#qrUrl');
 await ap.goto(gurl); await ap.waitForTimeout(1000); console.log('genel pos options', await ap.locator('#fPos option').count());
 await ap.screenshot({path:S+'/aday.png',fullPage:false});
 console.log('ERR',E.slice(0,5)); await b.close(); })();
