const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext()).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(800);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 for (const fn of process.argv.slice(2)) { const b64=fs.readFileSync(fn).toString('base64');
  const r=await f.evaluate(async b64=>{ const buf=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)); let lib; try{lib=await getPdfJs();}catch(e){lib=await HUB.pdfjs();} const doc=await lib.getDocument({data:buf}).promise; const lines=[];
   for (let p=1;p<=doc.numPages;p++){ const page=await doc.getPage(p), tc=await page.getTextContent(), rows=new Map(); pdfUnshift(tc.items);
    for (const it of tc.items){ if(!it.str||!it.str.trim()) continue; const y=Math.round(it.transform[5]/3)*3; (rows.get(y)||rows.set(y,[]).get(y)).push(it);}
    [...rows.entries()].sort((a,b)=>b[0]-a[0]).forEach(([,its])=>lines.push(its.sort((a,b)=>a.transform[4]-b.transform[4]).map(i=>i.str.trim()).join(' '))); }
   const c=czFriterm(lines.join('\n')); return JSON.stringify(c)+'\n'+lines.filter(l=>/Capacity|Dry bulb|Relative|Volumetric|temperature|Subcool|Superheat|coil/i.test(l)).join('\n'); }, b64);
  console.log('== '+fn.slice(-42)); console.log(r); }
 console.log(E); await b.close(); })();
