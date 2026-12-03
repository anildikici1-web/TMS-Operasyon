const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:1000}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(2500); const f=await (await pg.$('#f-test')).contentFrame(); f.on && 0;
 const r=await f.evaluate(()=>{ const h='<html><body><div id="rb"><td>Evaporatör 1</td><h3>EVAPORATÖR · AIR</h3><td>Test 2 – Isıtma modu testi</td><td>Sistem 1</td><td>İç ünite içindeki kanal sıcaklığı</td><td>Ömer Polat</td><td>'+COMPANY+'</td><div>Aynı cihazın ısıtma performans testi</div><div>Cihaz ısıtma modunda çalıştırıldı; ısıtma kapasitesi ölçülüyor.</div><td>Ölçüm noktası 1</td><script>var a="Evaporatör"</script></div></body></html>';
   const o=enApply(h,{}); return [o, enLeft(o), enApply(o,{[enLeft(o)[0]]:'Duct temp. in indoor unit'})]; });
 console.log(r[0]); console.log('LEFT',JSON.stringify(r[1])); console.log(r[2].match(/Duct[^<]*/)[0]);
 // başka cihaz testi oluştur
 await f.evaluate(async()=>{ T.info.serial=T.info.serial||'S-1'; const x=JSON.parse(JSON.stringify(T)); x.id='zz_other'; x.info.serial='VKS-OTHER-9'; x.info.project='P9'; await DB.put('tests',x.id,x); });
 await f.evaluate(()=>showTab('compare')); await pg.waitForTimeout(2500);
 console.log('X list:', (await f.locator('#cmpXL').innerText()).replace(/\n/g,'|').slice(0,200));
 await f.locator('[data-cmpx="zz_other"]').click(); await pg.waitForTimeout(2500);
 console.log('on:', await f.locator('[data-cmpx="zz_other"].on').count(), 'bars labels:', (await f.locator('.cbl').allInnerTexts()).slice(0,4));
 await f.fill('#cmpQ','P9'); await pg.waitForTimeout(400); console.log('search:', (await f.locator('#cmpXL').innerText()).replace(/\n/g,'|'));
 await f.locator('#tab-compare fieldset').screenshot({path:S+'/cmpx.png'});
 await f.evaluate(async()=>{ await DB.del('tests','zz_other'); });
 console.log('ERR',E.slice(0,5)); await b.close(); })();
