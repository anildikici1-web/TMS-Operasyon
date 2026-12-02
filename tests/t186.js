const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:1000}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 const info=await pg.evaluate(async()=>{ const P=DATA.people.filter(p=>p.id!==SESSION.id); const a=P[0], b2=P[1]; TMSHUB.setTitle(a.id,'Quality Control Team Leader'); TMSHUB.setTitle(b2.id,'Mechanical Testing Technician');
   const d=new Date(), iso=x=>x.toISOString().slice(0,10); const G=TMSGOREV;
   await G.put('t_x1',{id:'x1',to:b2.id,title:'Test cihazı kontrolü',freq:'daily',start:iso(new Date(Date.now()-864e5*2)),by:a.id,byName:a.name,at:Date.now()});
   await G.put('t_x2',{id:'x2',to:a.id,title:'Haftalık rapor',freq:'once',start:iso(new Date(Date.now()+864e5*3)),by:SESSION.id,byName:SESSION.name,at:Date.now()});
   await TMSSTORE('s5').put('a:zz1',{id:'zz1',src:'manual',area:'GKK Alanı',desc:'Priz eklenmesi',status:'open',due:iso(new Date(Date.now()+864e5*5)),assignee:b2.id,asgBy:a.id,before:[],after:[]});
   await G.load(true); return {a:a.name,b:b2.name, subsA:G.subsOf(a.id).length, posA:G.posOf(a.id)}; });
 console.log(JSON.stringify(info));
 await pg.evaluate(()=>showTab('home')); await pg.waitForTimeout(2500); console.log((await pg.locator('#hmGv').innerText()).slice(0,800));
 // sub-leader view
 const h2=await pg.evaluate(async(n)=>{ const a=DATA.people.find(p=>p.name===n); const old=SESSION; SESSION=Object.assign({},old,{id:a.id,role:'tester'}); const h=await TMSGOREV.homeHtml(); SESSION=old; const d=document.createElement('div'); d.innerHTML=h; return d.innerText; }, info.a); console.log('--- LEADER ---\n'+h2.slice(0,700));
 await pg.evaluate(()=>{ showTab('home'); }); await pg.waitForTimeout(500); await pg.screenshot({path:S+'/home.png'});
 await pg.evaluate(async()=>{ await TMSGOREV.del('t_x1'); await TMSGOREV.del('t_x2'); await TMSSTORE('s5').del('a:zz1'); });
 console.log(E); await b.close(); })();
