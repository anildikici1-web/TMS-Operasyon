# İmalat Hattı: src/imalat/imalat_kaynak.html (Üretim'in programı, olduğu gibi) -> apps/imalat.html
# Operasyon Merkezi içinde açılınca: kullanıcılar/yetkiler bizim girişten, istasyon durumları sunucuda ortak, görünüm bizim programa uyumlu.
# Tek başına açılırsa (dosyadan) eskisi gibi çalışır.   Kullanım: python3 src/imalat/mk.py
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/'; ROOT = os.path.dirname(os.path.dirname(D[:-1])) + '/'
s = open(D + 'imalat_kaynak.html', encoding='utf-8').read()

def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: raise SystemExit('mk.py: kaynakta beklenen metin bulunamadı (%d): %s' % (c, a[:70]))
    s = s.replace(a, b)

# 1) yazı tipi ve renkler (Arial, Operasyon Merkezi mavisi); dış yazı tipi indirilmez
R('<link rel="preconnect" href="https://fonts.googleapis.com">\n', '')
i = s.index('<link rel="stylesheet" href="https://fonts.googleapis.com/'); j = s.index('>', i) + 1; s = s[:i] + s[j:]
CSS = """<style id="tms-host">
:root{--f-display:Arial,Helvetica,sans-serif;--f-body:Arial,Helvetica,sans-serif;--f-mono:Arial,Helvetica,sans-serif;--accent:#0064a8;--accent-soft:#e6f0f8;--ink:#0f1c2a;--muted:#46525e;--line:#d6dde5;--bg:#eef2f6}
html.tmshost header.top .brand{display:none}
html.tmshost body::before{display:none}html.tmshost #folderBtn{display:none!important}html.tmshost #folderInfo{display:none}#imBanner .imdir{display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:space-between;padding:8px 16px;background:#eef4fb;border-bottom:1px solid #cfdcea;font-size:13px}#imBanner .imdir.warn{background:#fff2d6;border-color:#e3b25c}#imBanner .imdb{display:flex;gap:6px;flex-wrap:wrap}#imBanner .imdb .btn{padding:4px 10px;font-size:13px}#imBanner .imw{color:#b26b00;font-weight:700}#imBanner .imh{color:#5b6b7b}html.tmshost .imbanner{margin:10px 16px 0;padding:9px 12px;border:1px solid #d98200;border-left:5px solid #d98200;background:#fff2d6;font-size:13px;display:flex;flex-direction:column;gap:3px}html.tmshost .impill{display:inline-block;font-size:11px;font-weight:600;padding:1px 7px;border-radius:9px;background:#eef2f6;color:#46525e}html.tmshost .impill.w{background:#fff2d6;color:#d98200}html.tmshost .impill.ok{background:#dcfce7;color:#166534}html.tmshost #ayarBtn{display:none}html.tmshost.imset body>*:not(#imSet):not(dialog):not(script):not(style){display:none!important}html.tmshost header.top,html.tmshost .panel,html.tmshost details{background:#fff;-webkit-backdrop-filter:none;backdrop-filter:none;border-color:var(--line)}
html.tmshost header.top{padding-top:10px;padding-bottom:10px}
html.tmshost .imwho{display:inline-flex;align-items:center;gap:6px;font-size:13px;padding:4px 10px;border-radius:8px;background:#e6f0f8;color:#0b2545;font-weight:700}
html.tmshost .imtbl{width:100%;border-collapse:collapse;font-size:14px}html.tmshost .imtbl td,html.tmshost .imtbl th{padding:6px 8px;border-bottom:1px solid #e3e8ee;text-align:left}
</style>
<script>try{ if(parent!==window && parent.TMSHUB) document.documentElement.classList.add('tmshost'); }catch(e){}</script>
"""
# kaynak bir artifact gövdesi (head yok): tam belgeye sarılır
HEAD = '<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>' + CSS + '</head><body>\n'

# 2) yetki: giriş/PIN yerine Operasyon Merkezi kullanıcısı
R('const authOn=()=>liveOps().length>0;', 'let authOn=()=>liveOps().length>0;')
R('const fsOK = typeof window.showDirectoryPicker==="function" && window.self===window.top;', 'const fsOK = typeof window.showDirectoryPicker==="function" && (window.self===window.top || (()=>{ try{ return !!parent.TMSHUB; }catch(e){ return false; } })());')

# 3) veri: parçalar ve ortak ayarlar sunucuda (resimler her bilgisayarda yerel kalır)
R('const kvSet=(k,v)=>IDB.put("kv",{k,v}).catch(()=>{});', r'''const kvSet=(k,v)=>IDB.put("kv",{k,v}).catch(()=>{});
/* ---- Operasyon Merkezi: ortak sunucu deposu 'imalat' ---- */
const IMH=(()=>{ let H=null; try{ H=parent!==window&&parent.TMSHUB; }catch(e){} if(!H||!H.store) return null;
  const ST=H.store("imalat"), SH=new Set(["plates","xls","takim","timer","ayar","xtick","imcfg","scaninfo"]), HEAVY=["img","imgs","dxf"]; let C=null, ld=null, rt=0;
  const load=()=>ld||(ld=ST.all().then(a=>(C=a||{})).catch(()=>(C={})));
  ST.watch(ch=>{ if(!C) return; let n=0; for(const x of ch){ if(x.local) continue; if(x.del) delete C[x.k]; else C[x.k]=x.v; n++; } if(n&&window.__imRemote){ clearTimeout(rt); rt=setTimeout(()=>window.__imRemote(),700); } });
  return {H, ST, SH, HEAVY, load, cache:()=>C}; })();
if(IMH){ window.__imNoFileWrite=true; kvSet("lastError",null);
 const L={get:IDB.get.bind(IDB), put:IDB.put.bind(IDB), all:IDB.all.bind(IDB), del:IDB.del.bind(IDB)};
  const key=(st,k)=>(st==="parts"?"p:":"kv:")+k, shared=(st,k)=>st==="parts"||IMH.SH.has(k);
  const lite=v=>{ const o=Object.assign({},v); for(const h of IMH.HEAVY) delete o[h]; return o; };
  const hasHeavy=v=>!!(v&&(v.img||(v.imgs&&v.imgs.length)||v.dxf)), heavyOf=v=>({img:v.img||null, imgs:v.imgs||[], dxf:v.dxf||null});
  /* sunucudaki resmi bu bilgisayara indir (yerel hafızaya yazar) */
  const HYD=new Set(); IMH.hydrate=async(list)=>{ const C=await IMH.load(); let n=0; const todo=list.filter(p=>p&&!p.rwOf&&!hasHeavy(p)&&!HYD.has(p.id)&&(C[key("parts",p.id)]||{}).hb);
    for(let i=0;i<todo.length;i+=4){ await Promise.all(todo.slice(i,i+4).map(async p=>{ HYD.add(p.id); try{ const sv=C[key("parts",p.id)], r=await fetch(await IMH.ST.blobUrl(sv.hb)); if(!r.ok) return; const h=await r.json();
      Object.assign(p,h); const loc=(await L.get("parts",p.id).catch(()=>null))||{}; await L.put("parts",Object.assign(loc,{id:p.id},h,{sig:sv.hsig||p.sig})).catch(()=>{}); n++; }catch(e){} })); }
    return n; };
  /* bu bilgisayarda resmi olup sunucuda olmayan parçaları arka planda yükle (önceden taranmış projeler) */
  IMH.backfill=async()=>{ const C=await IMH.load(), loc=((await L.all("parts").catch(()=>[]))||[]); let n=0;
    for(const p of loc){ const sv=C[key("parts",p.id)]; if(!sv||!hasHeavy(p)||(sv.hb&&sv.hsig===sv.sig)||(p.sig&&sv.sig&&p.sig!==sv.sig)) continue;
      try{ const hb=await IMH.ST.blobPut(new Blob([JSON.stringify(heavyOf(p))],{type:"application/json"})); const nv=Object.assign({},sv,{hb,hsig:sv.sig}); C[key("parts",p.id)]=nv; await IMH.ST.put(key("parts",p.id),nv); n++; }catch(e){ break; }
      await new Promise(r=>setTimeout(r,150)); }
    if(n) console.info("imalat: "+n+" parçanın resmi sunucuya yüklendi"); return n; };
  IDB.get=async(st,k)=>{ if(!shared(st,k)) return L.get(st,k); const C=await IMH.load(), v=C[key(st,k)]; if(st!=="parts") return v; const loc=await L.get(st,k).catch(()=>null); return v?Object.assign({},loc||{},v):loc; };
  IDB.put=async(st,val)=>{ const k=st==="parts"?val.id:val.k; if(!shared(st,k)) return L.put(st,val); const C=await IMH.load();
    if(st==="parts"){ await L.put(st,val).catch(()=>{}); const v=lite(val), old=C[key(st,k)]||{};
      /* resim / açınım: taranan bilgisayar sunucuya bir kez yükler (hb), diğer bilgisayarlar oradan indirir; klasörü her bilgisayarda okutmak gerekmez */
      if(hasHeavy(val) && (!old.hb || old.hsig!==val.sig)){ try{ v.hb=await IMH.ST.blobPut(new Blob([JSON.stringify(heavyOf(val))],{type:"application/json"})); v.hsig=val.sig; if(old.hb&&old.hb!==v.hb&&IMH.ST.blobDel) IMH.ST.blobDel(old.hb); }catch(e){ console.warn("heavy upload",e); } }
      else if(old.hb && !v.hb){ v.hb=old.hb; v.hsig=old.hsig; }
      C[key(st,k)]=v; await IMH.ST.put(key(st,k),v); } else { C[key(st,k)]=val; await IMH.ST.put(key(st,k),val); } };
  IDB.all=async st=>{ if(st!=="parts") return L.all(st); const C=await IMH.load(), loc=new Map(((await L.all(st).catch(()=>[]))||[]).map(p=>[p.id,p]));
    return Object.keys(C).filter(k=>k.startsWith("p:")).map(k=>Object.assign({},loc.get(C[k].id)||{},C[k])); };
  IDB.del=async(st,k)=>{ if(!shared(st,k)) return L.del(st,k); const C=await IMH.load(); delete C[key(st,k)]; await L.del(st,k).catch(()=>{}); await IMH.ST.del(key(st,k)); };
}''')

# 4) kullanıcılar ve yetkiler: ana IIFE'nin sonunda (fonksiyonlar burada yeniden tanımlanır)
ADAPT = r'''
/* ===== Operasyon Merkezi uyarlaması: kişi = programa giriş yapan kullanıcı; istasyon rolü Ayarlar'dan (yönetici) ===== */
if(IMH){
  const H=IMH.H, me=()=>H.user()||{}, X=()=>me().x||{}, isAdm=()=>{ const u=me(); return u.role==="admin" || !!X().imadm || ((CFG().admins||[]).includes(u.id)); };
  const CFG=()=>{ const C=IMH.cache()||{}; return (C["kv:imcfg"]&&C["kv:imcfg"].v)||{roles:{},admins:[]}; };
  const roleOf=id=>(id===me().id&&X().imr)||(CFG().roles||{})[id]||"";   /* istasyon rolü: Ayarlar › Organizasyon › pozisyon kartı › İmalat istasyon rolü */
  authOn=()=>true;
  curUser=function(){ const u=me(), r=roleOf(u.id); return u.id&&r?{id:u.id,name:u.name,st:r,until:Infinity}:null; };
  setUser=function(){ renderUserBox(); };
  renderUserBox=function(){ const b=$("userBox"), f=$("opFree"); if(f) f.hidden=true; if(!b) return; b.hidden=false; const u=me(), r=roleOf(u.id);
    b.innerHTML=`<span class="imwho">👤 ${esc(u.name||"")} · ${r?esc(stName(r)):"istasyon rolü yok"}${isAdm()?" · yönetici":""}</span>`; const a=$("ayarBtn"); if(a){ a.hidden=!isAdm(); a.title="İstasyon rolleri (yönetici)"; } };
  openLogin=function(st,msg){ const u=me(), r=roleOf(u.id);
    dlg(`<h2>Yetki gerekli${st&&STN[st]?` — ${STN[st].n}`:""}</h2>${msg?`<p class="hint">${esc(msg)}</p>`:""}<p>Sizin İmalat rolünüz: <b>${r?esc(stName(r)):"tanımlı değil"}</b>.</p>`); };
  askAdmin=function(msg){ return new Promise(res=>{ if(isAdm()) return res(true); dlg(`<h2>🔒 Yönetici yetkisi gerekli</h2><p class="hint">${esc(msg)}</p><p>Bu işlemi İmalat yöneticisi ya da program yöneticisi yapabilir.</p>`); res(false); }); };
  openSettings=function(){ try{ parent.showTab("ayar","kisi"); }catch(e){} };
  { const b=$("ayarBtn"); if(b){ const n=b.cloneNode(true); b.replaceWith(n); n.addEventListener("click",()=>openSettings()); } }
  /* Ayarlar › Üretim ayarları: proje klasörü (Planlama'daki "Plan kaynağı" kartıyla aynı düzen) */
  const DIRST={h:null,perm:"",last:""};
  const dirRead=async()=>{ DIRST.h=await kvGet("dir"); DIRST.last=await kvGet("lastSync")||""; DIRST.perm=""; if(DIRST.h){ try{ DIRST.perm=await DIRST.h.queryPermission({mode:"read"}); }catch(e){ DIRST.perm="prompt"; } } };
  /* sayfanın en üstünde proje klasörü çubuğu: herkes durumu görür; bağlama / okuma / bağlantıyı koparma yalnız yönetici */
  const bn=document.createElement("div"); bn.id="imBanner"; document.body.prepend(bn);
  const banner=async()=>{ await dirRead(); const h=DIRST.h, adm=isAdm(), si=await kvGet("scaninfo"), perm=DIRST.perm==="granted";
    const st=h?`📁 <b>Proje klasörü: ${esc(h.name)}</b>${DIRST.last?` · son okuma ${esc(DIRST.last)}`:""}${!perm?' · <span class="imw">bu açılışta izin bekliyor</span>':""}`
      : si?`📁 <b>Parçalar sunucudan</b> · son okuma ${esc(si.at)}${si.n?` · ${si.n} parça`:""} <span class="imh">(klasörü yönetici bağlar; bu bilgisayarda bağlamak gerekmez)</span>`
      : `📁 <b>Proje klasörü bağlı değil</b>${adm?"":' <span class="imh">(yönetici bağlar)</span>'}`;
    const bt=!adm||!fsOK?"":h?`${!perm?'<button class="btn pri" id="imGrant">İzin ver ve oku</button>':'<button class="btn" id="imScanT">Şimdi oku</button>'}<button class="btn" id="imPickT">Başka klasör seç</button><button class="btn" id="imDisc">Bağlantıyı kopar</button>`:'<button class="btn pri" id="imPickT">Klasöre bağlan</button>';
    bn.innerHTML=`<div class="imdir${h&&!perm&&adm?" warn":""}"><span>${st}</span><span class="imdb">${bt}</span></div>`;
    const on=(id,f)=>{ const b=bn.querySelector("#"+id); if(b) b.onclick=f; };
    on("imGrant",async()=>{ await scanFolder(true); banner(); }); on("imScanT",async()=>{ await scanFolder(true); banner(); }); on("imPickT",async()=>{ await pickFolder(); banner(); });
    on("imDisc",async e=>{ const b=e.target; if(b.dataset.c!=="1"){ b.dataset.c="1"; b.textContent="Emin misiniz? Tekrar basın"; return; } await kvSet("dir",null); await kvSet("lastSync",null); updateFolderInfo(); setBar("ok","Bu bilgisayarın klasör bağlantısı koparıldı; parçalar sunucudan gelmeye devam eder."); banner(); }); };
  { const sv=document.createElement("section"); sv.id="imSet"; sv.hidden=true; sv.className="panel"; sv.style.cssText="margin:16px;padding:16px"; document.body.appendChild(sv);
    const draw=async()=>{ await dirRead(); const h=DIRST.h, st=!fsOK?'<span class="impill w">Bu tarayıcı desteklemiyor</span>':!h?'<span class="impill">bağlı değil</span>':DIRST.perm!=="granted"?'<span class="impill w">izin bekliyor</span>':'<span class="impill ok">bağlı</span>';
      sv.innerHTML=`<h3 style="margin-top:0">Proje klasörü</h3><div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">${st}${h?`<b>${esc(h.name)}</b>`:""}</div>
        <p class="hint">PROJELER klasörünü bir kez seçin; teknik resimler, PDF/DXF ve parça listeleri buradan okunur.</p>
        <div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn pri" id="imPick">${h?"Başka klasör seç":"Klasöre bağlan"}</button>${h?'<button class="btn" id="imScan">Şimdi oku</button>':""}</div>
        <div class="hint" style="margin-top:6px">${DIRST.last?"Son okuma: "+esc(DIRST.last):""}</div>`;
      sv.querySelector("#imPick").onclick=async()=>{ await pickFolder(); draw(); banner(); }; const sc=sv.querySelector("#imScan"); if(sc) sc.onclick=async()=>{ await scanFolder(true); draw(); banner(); }; };
    window.__tmsView=v=>{ const set=v==="set"; document.documentElement.classList.toggle("imset",set); sv.hidden=!set; if(set) draw(); else banner(); return true; }; }
  new MutationObserver(()=>banner()).observe($("folderBtn"),{attributes:true,attributeFilter:["class"]}); setTimeout(banner,1500);
  window.__imRemote=async()=>{ if(document.querySelector("dialog[open]")){ window.__imPend=true; return; } const a=document.activeElement; if(a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)){ window.__imPend=true; return; } await loadParts(); renderProjects(); renderUserBox(); };
  document.addEventListener("close",()=>{ if(window.__imPend){ window.__imPend=false; setTimeout(()=>window.__imRemote(),200); } },true);
  /* ekranda görünen parçaların resmi bu bilgisayarda yoksa sunucudan indirilir, sonra ekran yenilenir */
  { const RP=renderProjects; let hT=0; renderProjects=function(){ const r=RP.apply(this,arguments); clearTimeout(hT); hT=setTimeout(async()=>{ const ids=new Set([...document.querySelectorAll(".pc[data-id]")].map(b=>b.dataset.id)); if(partSel) ids.add(partSel);
      const L0=PARTS.filter(p=>ids.has(p.id)); if(!L0.length) return; const n=await IMH.hydrate(L0); if(n) RP(); },300); return r; }; }
  IMH.load().then(async()=>{ await loadParts(); renderUserBox(); renderProjects(); setTimeout(()=>IMH.backfill(),5000); });
}
'''
k = s.rindex('\n})();\n</script>'); s = s[:k] + ADAPT + s[k:]
open(ROOT + 'apps/imalat.html', 'w', encoding='utf-8').write(HEAD + s + '\n</body></html>')
print('ok')
