const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const p2=await b.newPage({viewport:{width:1400,height:800}});
 await p2.goto('http://127.0.0.1:8099/'); await p2.waitForTimeout(1200); await p2.fill('#u','sgulbas'); await p2.fill('#p','s1'); await p2.click('button[type=submit]'); await p2.waitForTimeout(8000);
 console.log('tab', await p2.evaluate(()=>TAB), 'home', (await p2.locator('#pg-home').innerText()).slice(0,200).replace(/\n/g,'|'));
 await p2.evaluate(()=>showTab('test')); await p2.waitForTimeout(1500); console.log('nav', (await p2.locator('#nav').innerText()).replace(/\n/g,'|'));
 await b.close(); })();
