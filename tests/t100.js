const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1500,height:950}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.click('#nav button[data-t="fat"]'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 const r=await f.evaluate(async()=>JSON.stringify([await window.__tmsPunchAdd({pr:'99999',text:'x'}), (await window.__tmsFatProjects()).length]));
 console.log(r, E.slice(0,3)); await b.close(); })();
