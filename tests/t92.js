const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext()).newPage();
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(800);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 const f=await (await pg.$('#f-test')).contentFrame();
 for (const fn of process.argv.slice(2)) { const b64=fs.readFileSync(fn).toString('base64');
  const r=await f.evaluate(async b64=>{ const buf=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)); let lib; try{lib=await getPdfJs();}catch(e){lib=await HUB.pdfjs();} const doc=await lib.getDocument({data:buf}).promise; const page=await doc.getPage(1), tc=await page.getTextContent();
   return tc.items.filter(i=>i.str).slice(0,400).map(i=>i.fontName+'|'+JSON.stringify(i.str)+'|'+[...i.str].slice(0,4).map(c=>c.charCodeAt(0)).join(',')).filter(x=>/Capac|DSDF|\\u00|N:|kW/.test(x)).slice(0,12); }, b64);
  console.log(fn.slice(-40)); console.log(r.join('\n')); }
 await b.close(); })();
