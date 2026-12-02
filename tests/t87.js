const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1500,height:950}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 const r=await f.evaluate(()=>{ T.info.project='6782'; T.info.deviceName='VP3500H3 (I.M. - LEFT UNIT)'; T.systems[0].ref='R513A';
   CZ_LIB['X1']={coil:{kind:'ev',Q:35.4,V:8000,te:5,tin:24,tout:14,rhin:50,rhout:88,bf:12,coil:'EV'}}; CZ_LIB['X2']={coil:{kind:'cd',Q:47.84,V:18000,tc:50,tin:35,tout:42,rhin:40,rhout:25,bf:10,coil:'CD'}};
   T.cz={mat:{ev:{c:'X1'},cd:{c:'X2'}},coils:[]};
   const D={qCool:30,qSens:22}; const e=evOfSys(T,0).find(x=>evType(T,x)==='air'), k=cdOfSys(T,0).find(x=>cdType(T,x)==='air');
   if(e){D[evK(e,'tIn')]=24;D[evK(e,'rhIn')]=50;D[evK(e,'flow')]=7800;D[evK(e,'tOut')]=15;}
   if(k){D[cdK(k,'cIn')]=34;D[cdK(k,'cFlow')]=17000;D[cdK(k,'cOut')]=41;}
   showTab('monitor'); const calcs=[]; calcs[0]={tEvap:5,tCond:48,sh:6,sc:3,tRet:11,tLiq:45}; calcs[DEVI]=D; connected=true;
   czUpdate(calcs); document.getElementById('czDet').open=true; document.getElementById('czDet').scrollIntoView();
   const tb=document.querySelector('table.czcyc'); return [!!e,!!k,[...tb.querySelectorAll('th')].map(t=>t.dataset.czcol).join(','), [...tb.querySelectorAll('tbody tr')].map(t=>[...t.children].map(c=>c.textContent.trim()).join(' | '))]; });
 console.log(JSON.stringify(r,null,1)); console.log(await f.evaluate(()=>[...document.querySelectorAll('table.czbal tr')].map(t=>[...t.children].map(c=>c.textContent.trim()).join(' | ')).join('\n')));
 // resize: drag right edge of 'v' header
 const th=await f.$('table.czcyc th[data-czcol="v"]'); const bb=await th.boundingBox();
 await pg.mouse.move(bb.x+bb.width-3,bb.y+10); await pg.mouse.down(); await pg.mouse.move(bb.x+bb.width+80,bb.y+10,{steps:5}); await pg.mouse.up(); await pg.waitForTimeout(300);
 console.log(await f.evaluate(()=>JSON.stringify(czUi())+' '+document.querySelector('table.czcyc th[data-czcol="v"]').getBoundingClientRect().width));
 await f.evaluate(()=>{ czUiSet({o:['v','m','e','e2','d1','d2']}); czRerender(); });
 console.log(await f.evaluate(()=>[...document.querySelectorAll('table.czcyc th')].map(t=>t.dataset.czcol).join(',')+' open='+document.getElementById('czDet').open));
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/cz5.png'});
 await f.evaluate(()=>{ document.getElementById('czDet').open=false; }); await pg.waitForTimeout(200); console.log(await f.evaluate(()=>JSON.stringify(czUi().open)));
 console.log(E); await b.close(); })();
