const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(2500); const f=await (await pg.$('#f-test')).contentFrame();
 const r=await f.evaluate(async()=>{ T.info.serial='S-1'; const x=JSON.parse(JSON.stringify(T)); x.id='zz_o2'; x.info.serial='VKS-OTHER-9'; await DB.put('tests',x.id,x);
   const h=await buildMultiReport({type:'tms',lang:'en',sec:repDefaults('tms'),hide:new Set(),ro:{},id:'r1',ids:[T.id,'zz_o2'],rmap:{}}); await DB.del('tests','zz_o2'); return h; });
 console.log('len',r.length,'unit line:', (r.match(/Unit: [^<]*/)||[''])[0], 'tests:', (r.match(/This report contains[^<]*/)||[''])[0]);
 console.log('ERR',E.slice(0,5)); await b.close(); })();
