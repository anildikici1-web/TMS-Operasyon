const { chromium } = require('playwright');
const D='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1500,height:950}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 const r=await f.evaluate(()=>{ const out=[];
   for(const [pr,dev,ref] of [['6782','VP3500H3 (I.M.)','R513A'],['6782','VC3503 (I.M.)','R513A'],['6782','VP3500H3 (I.M.) MASTER CONTROLLER PANEL','R513A'],['6782','VC3503 (I.M.)','']]){
     const t={info:{project:pr,deviceName:dev},systems:[{ref}],sysCount:1,cz:{}}; const m=czModelGuess(t); const A=czAutoCoils(t); const c=czCfg(t);
     out.push([pr,dev,ref,m&&m.mo, c&&c.src, A&&A.ev&&A.ev.name, A&&A.cd&&A.cd.name, A&&A.cd&&!!A.cd.row]); }
   return out; });
 console.log(JSON.stringify(r,null,0));
 // açık teste uygula ve kartı göster
 await f.evaluate(()=>{ T.info.project='6782'; T.info.deviceName='VP3500H3 (I.M.)'; T.systems[0].ref='R513A'; if(typeof showTab==='function') showTab('monitor'); else { curTab='monitor'; RENDER.monitor(); } });
 await pg.waitForTimeout(800);
 const h=await f.evaluate(()=>{ const e=document.querySelector('.czauto'); return e?e.innerText:'(kart yok) '+typeof czAutoHTML; }); console.log(h);
 const el=await f.$('.czc'); if(el){ await el.scrollIntoViewIfNeeded(); await el.screenshot({path:D+'cz1.png'}); }
 console.log(E); await b.close(); })();
