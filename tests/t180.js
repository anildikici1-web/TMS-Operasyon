const { chromium } = require('playwright'); const fs=require('fs'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message)); let nav=0; pg.on('framenavigated',f=>{ if(f===pg.mainFrame()) nav++; });
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000); console.log('nav after load', nav, await pg.evaluate(()=>TMSVER.BUILD));
 let h=fs.readFileSync(S+'/v.html','utf8').replace(/tms-build" content="\d+"/,'tms-build" content="29990101000000"'); fs.writeFileSync(S+'/v.html',h);
 await pg.evaluate(()=>TMSVER.chk(true)); await pg.waitForTimeout(5000); console.log('nav after upd', nav, pg.url(), await pg.evaluate(()=>TMSVER.BUILD));
 await pg.waitForTimeout(3000); console.log('final nav', nav, E.slice(0,2)); await b.close(); })();
