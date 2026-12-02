const { chromium } = require('playwright');
const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1300,height:850},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(5000);
 await pg.screenshot({path:SP+'home.png'}); console.log('nav', await pg.$eval('#nav',x=>x.innerText.replace(/\n/g,' ')));
 await pg.click('[data-home="punch"]'); await pg.waitForTimeout(3000); console.log('nav punch', await pg.$eval('#nav',x=>x.innerText.replace(/\n/g,' ')), await pg.$eval('#brandT',x=>x.innerText));
 const f=await (await pg.$('iframe.on')).contentFrame(); await f.click('[data-pkst="all"]'); await f.waitForTimeout(600); await f.click('[data-pkxlang="tr"]'); await f.waitForTimeout(300);
 await pg.screenshot({path:SP+'pall.png'});
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), f.click('[data-pkxl="list"]')]); if(dl){ await dl.saveAs(SP+'pk6.xlsx'); console.log('saved', dl.suggestedFilename()); }
 await pg.click('#nav button[data-t="home"]'); await pg.waitForTimeout(800); await pg.click('[data-home="km"]'); await pg.waitForTimeout(1500); console.log('nav km', await pg.$eval('#nav',x=>x.innerText.replace(/\n/g,' ')), await pg.$eval('#brandT',x=>x.innerText));
 await pg.evaluate(async()=>{ DATA.people.push({id:'pu1',name:'Punch Deneme',title:'',user:'pt',role:'punch',pass:await hashPw('1')}); saveUsers(); });
 await pg.click('#logout'); await pg.waitForTimeout(1500); await pg.fill('#lu','pt'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(5000);
 console.log('punch user nav', await pg.$eval('#nav',x=>x.innerText.replace(/\n/g,' ')), await pg.$eval('#brandT',x=>x.innerText));
 console.log(E.slice(0,3)); await b.close(); })();
