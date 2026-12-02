const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1280,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('ayar')); await pg.waitForTimeout(3000);
 console.log(await pg.evaluate(()=>{const c=[...document.querySelectorAll('.cardA')].find(x=>/Sunucu diski/.test(x.textContent)); return c?c.innerText.replace(/\s+/g,' '):'yok';}));
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/disk.png',clip:{x:0,y:0,width:1280,height:400}});
 console.log(E.slice(0,3)); await b.close(); })();
