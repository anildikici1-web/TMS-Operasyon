const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(1500);
 console.log('card', await pg.locator('text=Punch direkt onay yetkisi').count(), 'deptcols', await pg.locator('th.pkh').count());
 const me=await pg.evaluate(()=>SESSION.id); await pg.check(`[data-pkdir="${me}"]`); await pg.waitForTimeout(500);
 console.log('dir', await pg.evaluate(()=>SESSION.pk&&SESSION.pk.dir));
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-plan')).contentFrame();
 const id='pk_tdir'+Date.now(); await pg.evaluate(async(id)=>{ const nm=SESSION.name, t=Date.now(); const v={id,no:'P-T1',pr:'6782',mo:'VP3500H3',text:'Direkt onay testi',dept:'Production',status:'open',at:t,sns:[{sn:'251162',mo:'VP3500H3',open:false,cby:nm,cat:t,act:'Düzeltildi'},{sn:'251163',mo:'VP3500H3',open:false,cby:'Başkası',cat:t,act:'Düzeltildi'}]}; await TMSSTORE('punchm').put(id,v); }, id);
 await pg.waitForTimeout(3000);
 console.log(await pg.evaluate(async id=>JSON.stringify((await TMSSTORE('punchm').all())['ap_ic_'+id]||null),id));
 // red dialog list
 await f.evaluate(id=>{ const x=pkAll().find(r=>r.id===id); return x&&x.ap&&[x.ap.wq.map(u=>u.k),x.ap.wd.map(u=>u.k)]; },id).then(v=>console.log('wait',JSON.stringify(v))).catch(e=>console.log('pkAll n/a'));
 await pg.evaluate(async id=>{ await TMSSTORE('punchm').del(id); await TMSSTORE('punchm').del('ap_ic_'+id); },id);
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(800); await pg.uncheck(`[data-pkdir="${me}"]`);
 console.log(E.slice(0,3)); await b.close(); })();
