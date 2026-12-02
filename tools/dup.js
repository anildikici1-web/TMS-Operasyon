// her sekmede: aynı kart içinde tekrar eden başlık/yazılar ve kart başlığını tekrar eden iç başlıklar
const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1600,height:1000}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 await f.evaluate(()=>{ T.multi=true; T.info.project='6782'; T.systems[0].ref='R513A'; T.evaps[0].flow=8000; CZ_LIB['X1']={coil:{kind:'ev',Q:35.4,Qs:27,V:8000,te:6,tin:24,tout:13.8,rhin:50,rhout:82,coil:'EVC'}}; T.cz={mat:{ev:{c:'X1'}},coils:[]}; });
 await f.check('#simOn'); await f.click('#btnConn'); await f.waitForTimeout(2500);
 const tabs=await f.$$eval('#tabs button',x=>x.map(b=>b.dataset.tab));
 for (const t of tabs){ await f.click(`#tabs button[data-tab="${t}"]`); await f.waitForTimeout(1500);
  const r=await f.evaluate(t=>{ const sec=document.getElementById('tab-'+t); if(!sec) return []; const out=[];
    const norm=x=>x.replace(/\s+/g,' ').trim().toLocaleLowerCase('tr');
    sec.querySelectorAll('.card,article,details,section').forEach(c=>{ const H=[...c.querySelectorAll('h2,h3,h4,header b,summary b,.czsys>b,th')].filter(h=>h.offsetParent); const seen={};
      H.forEach(h=>{ const k=norm(h.textContent); if(k.length<4||k.length>90) return; if(/^(değer|value|birim|fark|ölçülen|giriş|çıkış|evaporatör|kondenser|sistem \d)/.test(k)) return; seen[k]=(seen[k]||0)+1; });
      for(const k in seen) if(seen[k]>1) out.push('dup-head: '+k);
    });
    const P=[...sec.querySelectorAll('p,.u,.note,.hint')].filter(e=>e.offsetParent).map(e=>norm(e.textContent)).filter(x=>x.length>40); const cnt={}; P.forEach(x=>cnt[x]=(cnt[x]||0)+1);
    for(const k in cnt) if(cnt[k]>1) out.push('dup-text x'+cnt[k]+': '+k.slice(0,110));
    const long=P.filter(x=>x.length>260).map(x=>'long('+x.length+'): '+x.slice(0,90)); return [...new Set(out)].concat(long.slice(0,8)); }, t);
  if(r.length) console.log('## '+t+'\n  '+r.join('\n  ')); }
 console.log(E); await b.close(); })();
