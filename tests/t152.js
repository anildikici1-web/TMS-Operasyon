const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:850}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>{ sessionStorage.removeItem('tms-open'); OPEN=[]; showTab('home'); }); await pg.waitForTimeout(500);
 await pg.fill('#hmQ','kl'); await pg.waitForTimeout(300); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/n1.png'});
 for (const c of ['KL05','KL06','KL11','AY01']) { await pg.click('#pgQ'); await pg.keyboard.type(c); await pg.keyboard.press('Enter'); await pg.waitForTimeout(1500); }
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/n2.png'});
 await pg.click('[data-wt="cal"]'); await pg.waitForTimeout(1200); console.log('tab', await pg.evaluate(()=>TAB+' '+OPEN.join(',')));
 await pg.click('[data-wx="proses"]'); await pg.waitForTimeout(500); console.log('tab', await pg.evaluate(()=>TAB+' '+OPEN.join(',')));
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/n3.png',clip:{x:0,y:0,width:1500,height:200}});
 console.log(E.slice(0,3)); await b.close(); })();
