const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(4000);
 const nav=async()=>pg.evaluate(()=>[...document.querySelectorAll('#nav button')].map(b=>b.textContent.trim()).join(' ')+' | '+document.getElementById('brandT').textContent);
 console.log('home', await nav()); await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(1500); console.log('punch', await nav());
 await pg.evaluate(()=>showTab('ayar')); await pg.waitForTimeout(1500); console.log('ayar', await nav());
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(1500); console.log('km', await nav()); console.log(E.slice(0,3)); await b.close(); })();
