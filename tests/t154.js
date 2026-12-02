const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:700}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>showTab('cal')); await pg.waitForTimeout(1500); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/o1.png',clip:{x:0,y:0,width:1500,height:150}});
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(1500); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/o2.png',clip:{x:0,y:0,width:1500,height:150}});
 console.log(await pg.evaluate(()=>[document.body.className, document.getElementById('rail').hidden, document.getElementById('wtabs').hidden].join(' ')));
 console.log(E.slice(0,3)); await b.close(); })();
