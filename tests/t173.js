const { chromium } = require('playwright');
const S='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1300,height:950}}); await ctx.grantPermissions(['notifications'],{origin:'http://127.0.0.1:8099'}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 console.log('home card', (await pg.locator('#hmGv').innerText()).slice(0,120));
 await pg.evaluate(()=>showTab('gorev')); await pg.waitForTimeout(2500); const f=await (await pg.$('#f-gorev')).contentFrame();
 console.log('tabs', await f.locator('.tab').allInnerTexts());
 await f.click('[data-tab="org"]'); await pg.waitForTimeout(400);
 const me=await pg.evaluate(()=>SESSION.id); const others=await pg.evaluate(()=>DATA.people.filter(p=>p.id!==SESSION.id).slice(0,2).map(p=>p.id)); console.log('people',others);
 await f.locator('details').first().evaluate(d=>d.open=true); await f.locator('[data-pos="qcm"][data-pid="'+me+'"]').check(); await pg.waitForTimeout(600);
 await f.locator('details').nth(1).evaluate(d=>d.open=true); await f.locator('[data-pos="qce"][data-pid="'+others[0]+'"]').check(); await pg.waitForTimeout(600);
 console.log('org', (await f.locator('.card').first().innerText()).replace(/\n/g,' | '));
 await f.click('[data-tab="ata"]'); await pg.waitForTimeout(400); await f.selectOption('#a-to', others[0]); await f.selectOption('#a-fr','daily'); await f.fill('#a-ti','Giriş kalite numune ölçümü'); await f.fill('#a-ds','Gelen 3 numuneyi ölç'); await f.click('[data-act="save"]'); await pg.waitForTimeout(800);
 await f.click('[data-tab="ekip"]'); await pg.waitForTimeout(600); await pg.screenshot({path:S+'gv_ekip.png'});
 // complete as other via direct store (simulate) 
 await pg.evaluate(async(o)=>{ const G=TMSGOREV, t=Object.values(G.data().t)[0]; await G.put(G.dKey(t,G.iso(Date.now())),{tid:t.id,day:G.iso(Date.now()),who:o,ok:true,note:'3 numune ölçüldü, uygun',ph:[],at:Date.now()}); await G.tick(); }, others[0]);
 await pg.waitForTimeout(1500); await pg.evaluate(()=>showTab('home')); await pg.waitForTimeout(1500); console.log('home', (await pg.locator('#hmGv').innerText()).replace(/\n/g,' | ').slice(0,300));
 console.log('ver', await pg.evaluate(async()=>(await (await fetch('/api/version')).json()).v));
 console.log(E.slice(0,5)); await b.close(); })();
