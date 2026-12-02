const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1500,height:950},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message+' @ '+(e.stack||'').split('\n').slice(1,4).join(' | '))); pg.on('console',m=>{ if(m.type()==='error') E.push('c:'+m.text()); });
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.click('#nav button[data-t="fat"]'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 console.log(await f.$$eval('#projSel option',x=>x.map(o=>o.value+':'+o.textContent).slice(0,5)));
 const v=await f.$$eval('#projSel option',x=>x.map(o=>o.value).filter(Boolean)); if(v.length){ await f.selectOption('#projSel', v[0]); await f.waitForTimeout(1500); }
 await f.click('#modelAdd').catch(()=>{}); await f.waitForTimeout(1500); await f.click('button[data-tab="punch"]'); await f.waitForTimeout(1500);
 for (let i=0;i<3;i++){ const btn=await f.$('#dlPunchPdfAll'); if(!btn){console.log('no btn');break;} await btn.click(); await f.waitForTimeout(6000); console.log('all:', await f.$$eval('.mchip',x=>x.length), 'msg:', await f.$eval('#dlMsg',e=>e.textContent)); }
 console.log(E.slice(0,8)); await b.close(); })();
