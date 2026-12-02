const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1600,height:1000}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(8000);
 const tabs=await pg.$$eval('#nav button',x=>x.filter(b=>getComputedStyle(b).display!=='none').map(b=>b.dataset.t));
 for (const t of tabs){ if(t==='test'||t==='cz') continue; await pg.click(`#nav button[data-t="${t}"]`); await pg.waitForTimeout(5000);
  const fr=await pg.$('iframe.on'); if(!fr) continue; const f=await fr.contentFrame();
  const r=await f.evaluate(()=>{ const out=[], norm=x=>x.replace(/\s+/g,' ').trim().toLocaleLowerCase('tr');
    document.querySelectorAll('.card,article,details,section,.panel').forEach(c=>{ if(!c.offsetParent) return; const H=[...c.querySelectorAll('h1,h2,h3,h4,header b,summary b')].filter(h=>h.offsetParent); const seen={};
      H.forEach(h=>{ const k=norm(h.textContent); if(k.length<5||k.length>90) return; seen[k]=(seen[k]||0)+1; }); for(const k in seen) if(seen[k]>1) out.push('dup-head: '+k); });
    const P=[...document.querySelectorAll('p,.u,.note,.hint,.sub,.muted,small')].filter(e=>e.offsetParent&&!e.querySelector('p,.u,.note')).map(e=>norm(e.textContent)).filter(x=>x.length>40); const cnt={}; P.forEach(x=>cnt[x]=(cnt[x]||0)+1);
    for(const k in cnt) if(cnt[k]>1) out.push('dup-text x'+cnt[k]+': '+k.slice(0,110));
    P.filter(x=>x.length>300).forEach(x=>out.push('long('+x.length+'): '+x.slice(0,100)));
    return [...new Set(out)].slice(0,15); });
  if(r.length) console.log('## '+t+'\n  '+r.join('\n  ')); }
 console.log(E.slice(0,5)); await b.close(); })();
