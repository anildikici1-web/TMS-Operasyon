const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1400,height:900}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 const base='http://127.0.0.1:8099';
 await pg.goto(base+'/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 // move admin back off HR card, add Seval on HR card
 await pg.evaluate(()=>{ const me=DATA.people.find(p=>p.id===SESSION.id); me.pos='gm'; DATA.org.ikv=1; });
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(1500);
 await pg.evaluate(async()=>{ const h=ORGP().find(x=>/^human resources manager$/i.test(x.en)); DATA.people.push({id:'u-seval',name:'Seval Test',user:'seval',pass:'s2:'+await (async()=>{const d=await crypto.subtle.digest('SHA-256',new TextEncoder().encode('tms-hub|1'));return [...new Uint8Array(d)].map(b=>b.toString(16).padStart(2,'0')).join('')})(),role:'tester',acct:'user',pos:h.id,active:true}); orgSave(); });
 await pg.waitForTimeout(1500);
 console.log('admin ik', await pg.evaluate(()=>permOf('ik')), await pg.evaluate(async()=>(await fetch('/api/kv/ik?map=1')).status));
 console.log('seval perms', await pg.evaluate(()=>{const S=sessionFrom('u-seval');return JSON.stringify({ik:permOf('ik',S),test:permOf('test',S),gorev:permOf('gorev',S),fat:permOf('fat',S)})}));
 // nav clicks inside ik
 await pg.evaluate(()=>showTab('ik')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-ik')).contentFrame();
 for(const t of ['Kayıt','Kişiler','Birimler','Pozisyonlar','Eşleştirme','Ayarlar','Genel bakış']){ await f.click('nav.tabs a:has-text("'+t+'")'); await pg.waitForTimeout(300); }
 console.log('frame url', f.url().slice(0,40), 'view visible:', await f.evaluate(()=>[...document.querySelectorAll('main.view')].filter(m=>!m.classList.contains('hidden')).map(m=>m.id).join()));
 await f.click('nav.tabs a:has-text("Kişiler")'); await pg.waitForTimeout(300); console.log('kisiler', await f.evaluate(()=>[...document.querySelectorAll('main.view')].filter(m=>!m.classList.contains('hidden')).map(m=>m.id).join()));
 console.log('ERR',E.slice(0,5)); await b.close(); })();
