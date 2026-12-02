const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:850}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>showTab('home')); await pg.waitForTimeout(600); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/r1.png'});
 await pg.click('#rail [data-rp="all"]'); await pg.waitForTimeout(300); await pg.fill('#rpQ','kl1'); await pg.waitForTimeout(200); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/r2.png'});
 await pg.click('#rpL [data-pg]'); await pg.waitForTimeout(1500); console.log(await pg.evaluate(()=>TAB+' '+document.getElementById('railP').hidden));
 await pg.click('#rail [data-rp="fav"]'); await pg.waitForTimeout(300); console.log(await pg.evaluate(()=>document.getElementById('rpL').innerText.replace(/\s+/g,' ').slice(0,200)));
 console.log(E.slice(0,3)); await b.close(); })();
