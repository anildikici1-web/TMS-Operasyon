const { chromium } = require('playwright');
const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1400,height:1000},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>{ const P=(id,fp,uid,sn,model,no,open,grp)=>({id:id+'|'+uid,pr:'6782',sn,model,no,text:'Ortak deneme punch',cat:'A',by:'adikici',mob:'',grp,pid:id,fp,uid,ph:[],phA:[],cby:open?'':'Ali Veli',cat2:open?null:Date.now(),dept:'Production',status:open?'Open':'Closed',open,at:Date.now()});
   TMSHUB.publish('punch',[P('pA','F1','u1','251160','VC350','PL-001',true,'pA'),P('pA','F1','u2','251161','VC350','PL-001',false,'pA'),P('pB','F2','u3','251170','VP3500','PL-004',true,'pA'),P('pC','F1','u1','251160','VC350','PL-009',true,''),P('pC','F1','u2','251161','VC350','PL-009',true,'')],true); });
 await pg.click('#nav button[data-t="punch"]'); await pg.waitForTimeout(5000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), f.click('text=Excel: listelenenler (fotolu)')]); if(dl){ await dl.saveAs(SP+'pk5.xlsx'); console.log('saved', dl.suggestedFilename()); }
 console.log(E.slice(0,3)); await b.close(); })();
