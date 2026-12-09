const { chromium, devices } = require('playwright'); const S='/home/claude/work/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({...devices['Pixel 7']}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.evaluate(()=>showTab('tmm')); await pg.waitForTimeout(1500); const fr=await pg.$('#f-tmm'); const f=await fr.contentFrame();
 await f.evaluate(()=>{ const G=TRAV.grid({shape:'rect',w:600,h:500}); const pts=G.map((g,i)=>[g.n, i<9?10:i==9?4:0, i<10?1.5+i*0.01:null, i<10?0.31:null]);
   STS={k1:{at:Date.now(),testId:'t1',serial:'10114/260465',project:'VKS',device:'VM350',v410:1.53,fu:'m³/h',air:[{id:'p1',name:'Evaporatör üfleme',n:94,avg:1.55,flow:1674,A:0.3,active:true,tm:'std',shape:'rect',w:600,h:500,dia:2,ppd:6,nPer:10,cur:'B5',Uv:0.07,Uf:76,complete:false,pts}]},
       k2:{at:Date.now(),testId:'t2',serial:'9969/2601',project:'VC',air:[]}};
   const X=STS; LV.all=async()=>X; SEL='k1'; lastH=''; draw(); });
 await pg.waitForTimeout(800); await f.evaluate(()=>document.querySelector('[data-tsv]').scrollIntoView()); await pg.waitForTimeout(300); await pg.screenshot({path:S+'mob1.png',fullPage:false});
 await f.evaluate(()=>{ SEL=null; lastH=''; draw(); }); await f.fill('#sq','9969'); await pg.waitForTimeout(300);
 console.log('filtered', await f.locator('[data-st]').count());
 console.log('ERR',E.slice(0,5)); await b.close(); })();
