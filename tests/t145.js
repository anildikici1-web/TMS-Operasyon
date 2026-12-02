const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1280,height:900},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('proses')); await pg.waitForTimeout(9000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 console.log('units', await f.evaluate(()=>UNITS.length+' first='+JSON.stringify(UNITS[0])+' models='+UNITS.filter(u=>modelOf(u)).length));
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk1.png'});
 await f.fill('#uq','VP'); await pg.waitForTimeout(400);
 await f.locator('[data-unit]').first().click(); await pg.waitForTimeout(600);
 await f.click('.modal [data-o="0"]'); await f.click('.modal [data-x="1"]'); await f.selectOption('#zs','Zone 1'); await f.click('.modal [data-c="1"]'); await pg.waitForTimeout(500);
 console.log('forms', await f.evaluate(()=>[...document.querySelectorAll('[data-form]')].map(x=>x.dataset.form).join(',')));
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk2.png'});
 await f.click('[data-form="mek"]'); await pg.waitForTimeout(600);
 const n=await f.locator('[data-ans][data-v="ok"]').count(); console.log('items',n);
 for(let i=0;i<n;i++){ await f.locator('[data-ans][data-v="ok"]').nth(i).click(); }
 await f.click('[data-act="noteAdd"]'); await f.locator('[data-note][data-k=t]').last().fill('Test notu: kapak contası eksik'); 
 await f.click('[data-res="eksik"]'); await pg.waitForTimeout(300); await f.locator('[data-miss="Kondenser fanı"]').check(); await pg.waitForTimeout(300);
 await f.locator('[data-mi="0"][data-k="q"]').fill('2'); await pg.waitForTimeout(700);
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk3.png',fullPage:true});
 await f.click('[data-act="done"]'); await pg.waitForTimeout(5000);
 console.log('rec', await f.evaluate(()=>JSON.stringify({st:CUR.status,res:CUR.res,start:hm(CUR.start),end:hm(CUR.end),by:CUR.by,notes:CUR.notes.map(n=>n.pm),miss:CUR.miss.map(x=>x.pm)})));
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:8000}).catch(()=>null), f.click('[data-act="xlsx"]')]); if(dl){ await dl.saveAs('/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk.xlsx'); console.log('xlsx',dl.suggestedFilename()); }
 await f.click('[data-lang="en"]'); await pg.waitForTimeout(300); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk4.png'});
 await f.click('[data-act="back"]'); await f.click('[data-tab="mx"]'); await pg.waitForTimeout(500); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk5.png'});
 

 console.log(E.slice(0,5)); await b.close(); })();
