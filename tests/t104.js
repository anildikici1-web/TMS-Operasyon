const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1500,height:950},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.click('#nav button[data-t="fat"]'); await pg.waitForTimeout(6000);
 let f=await (await pg.$('iframe.on')).contentFrame();
 await f.click('#projNew2'); await f.waitForTimeout(800); await f.fill('#f_no','77777'); await f.press('#f_no','Tab'); await f.waitForTimeout(1500);
 const r=await f.evaluate(async()=>{ const c=document.createElement('canvas'); c.width=300;c.height=200; const g=c.getContext('2d'); g.fillStyle='#c33'; g.fillRect(0,0,300,200);
   const P=await window.__tmsFatProjects(); const p=P[0]; window.__P=p;
   const a=await window.__tmsPunchAdd({pr:p.pr||p.no,pid:p.pid||p.id,text:'Deneme punch',photoUrls:[c.toDataURL('image/png')]}); return JSON.stringify([P.length,p,a]); });
 console.log('add',r);
 await pg.waitForTimeout(1500);
 const tabs=await pg.$$eval('#nav button',x=>x.map(y=>y.dataset.t)); console.log(tabs.join(','));
 await pg.click('#nav button[data-t="punch"]'); await pg.waitForTimeout(5000);
 f=await (await pg.$('iframe.on')).contentFrame();
 console.log(JSON.stringify(await pg.evaluate(()=>TMSHUB.lookup().filter(x=>x.pr==='77777').map(x=>({by:x.by,ph:x.ph}))))); await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk.png'});
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:30000}).catch(()=>null), f.click('[data-pkxlp^="77777"]')]);
 if(dl){ await dl.saveAs('/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk.xlsx'); console.log('saved'); }
 console.log(E.slice(0,3)); await b.close(); })();
