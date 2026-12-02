const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({reducedMotion:'reduce'}); const pg=await ctx.newPage({viewport:{width:1200,height:700}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1200);
 const snow=await pg.evaluate(()=>{ const c=document.getElementById('snow'); const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; let n=0; for(let i=3;i<d.length;i+=40) if(d[i]>0) n++; return n; }); console.log('snow px', snow);
 await pg.fill('#u','adikici'); await pg.fill('#p','1'); const t0=Date.now(); await pg.click('button[type=submit]');
 await pg.waitForTimeout(300); console.log('msg', await pg.locator('#m').innerText().catch(()=>'-'));
 let sawLogin=false; for(let i=0;i<60;i++){ await pg.waitForTimeout(150); const st=await pg.evaluate(()=>({srv:document.documentElement.classList.contains('srvload'), login:!!document.getElementById('login')&&getComputedStyle(document.getElementById('login')).display!=='none'&&!document.getElementById('login').hidden, app:!!document.getElementById('app')&&!document.getElementById('app').hidden})).catch(()=>null); if(st&&st.login&&!st.srv&&!st.app) sawLogin=true; if(st&&st.app){ console.log('app after', Date.now()-t0,'ms'); break; } if(i==3) await pg.screenshot({path:S+'/boot.png'}); }
 console.log('old login visible?', sawLogin, E.slice(0,3)); await b.close(); })();
