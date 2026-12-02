const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const E=[];
 for(const [w,h,nm] of [[1180,820,'ipad'],[820,1180,'ipadp'],[1600,900,'pc'],[390,844,'tel']]){
 const pg=await b.newPage({viewport:{width:w,height:h}}); pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(5000);
 console.log(nm, await pg.evaluate(()=>{ const n=document.getElementById('nav'); return 'hdr='+document.querySelector('.hb').offsetHeight+' scroll='+(n.scrollWidth>n.clientWidth)+' tabs='+[...n.querySelectorAll('button')].filter(b=>b.offsetParent).length; }));
 if(nm==='ipad'){ const f=await (await pg.$('iframe.on')).contentFrame(); console.log('sel', await f.evaluate(()=>{const s=document.querySelector('.chref'); return s? s.value+' opts='+s.options.length:'yok';}));
   await f.selectOption('.chref','R32'); await pg.waitForTimeout(500); console.log('after', await f.evaluate(()=>T.systems[0].ref+' '+document.querySelector('.chref').value)); }
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/hdr_'+nm+'.png'}); await pg.close(); }
 console.log(E.slice(0,3)); await b.close(); })();
