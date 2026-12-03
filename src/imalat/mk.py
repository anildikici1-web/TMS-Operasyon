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
html.tmshost body::before{display:none}html.tmshost #folderBtn:not(.needperm){display:none}html.tmshost #ayarBtn{display:none}html.tmshost.imset body>*:not(#imSet):not(dialog):not(script):not(style){display:none!important}html.tmshost header.top,html.tmshost .panel,html.tmshost details{background:#fff;-webkit-backdrop-filter:none;backdrop-filter:none;border-color:var(--line)}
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
  const ST=H.store("imalat"), SH=new Set(["plates","xls","takim","timer","ayar","xtick","imcfg"]), HEAVY=["img","imgs","dxf"]; let C=null, ld=null, rt=0;
  const load=()=>ld||(ld=ST.all().then(a=>(C=a||{})).catch(()=>(C={})));
  ST.watch(ch=>{ if(!C) return; let n=0; for(const x of ch){ if(x.local) continue; if(x.del) delete C[x.k]; else C[x.k]=x.v; n++; } if(n&&window.__imRemote){ clearTimeout(rt); rt=setTimeout(()=>window.__imRemote(),700); } });
  return {H, ST, SH, HEAVY, load, cache:()=>C}; })();
if(IMH){ const L={get:IDB.get.bind(IDB), put:IDB.put.bind(IDB), all:IDB.all.bind(IDB), del:IDB.del.bind(IDB)};
  const key=(st,k)=>(st==="parts"?"p:":"kv:")+k, shared=(st,k)=>st==="parts"||IMH.SH.has(k);
  const lite=v=>{ const o=Object.assign({},v); for(const h of IMH.HEAVY) delete o[h]; return o; };
  IDB.get=async(st,k)=>{ if(!shared(st,k)) return L.get(st,k); const C=await IMH.load(), v=C[key(st,k)]; if(st!=="parts") return v; const loc=await L.get(st,k).catch(()=>null); return v?Object.assign({},loc||{},v):loc; };
  IDB.put=async(st,val)=>{ const k=st==="parts"?val.id:val.k; if(!shared(st,k)) return L.put(st,val); const C=await IMH.load();
    if(st==="parts"){ await L.put(st,val).catch(()=>{}); const v=lite(val); C[key(st,k)]=v; await IMH.ST.put(key(st,k),v); } else { C[key(st,k)]=val; await IMH.ST.put(key(st,k),val); } };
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
    dlg(`<h2>Yetki gerekli${st&&STN[st]?` — ${STN[st].n}`:""}</h2>${msg?`<p class="hint">${esc(msg)}</p>`:""}<p>Sizin İmalat rolünüz: <b>${r?esc(stName(r)):"tanımlı değil"}</b>.</p><p class="hint">İstasyon rolü, Ayarlar › Organizasyon ve yetkiler'de pozisyon kartından verilir.</p>`); };
  askAdmin=function(msg){ return new Promise(res=>{ if(isAdm()) return res(true); dlg(`<h2>🔒 Yönetici yetkisi gerekli</h2><p class="hint">${esc(msg)}</p><p>Bu işlemi İmalat yöneticisi ya da program yöneticisi yapabilir.</p>`); res(false); }); };
  openSettings=function(){ try{ parent.showTab("ayar","kisi"); }catch(e){} };
  { const b=$("ayarBtn"); if(b){ const n=b.cloneNode(true); b.replaceWith(n); n.addEventListener("click",()=>openSettings()); } }
  /* Ayarlar › Üretim ayarları: proje klasörü burada seçilir; istasyon rolleri Organizasyon'da */
  { const sv=document.createElement("section"); sv.id="imSet"; sv.hidden=true; sv.className="panel"; sv.style.cssText="margin:16px;padding:16px";
    sv.innerHTML=`<h2 style="margin-top:0">Üretim (İmalat Hattı) ayarları</h2><h3>Proje klasörü</h3><p class="hint">PROJELER klasörü (teknik resimler, PDF/DXF ve parça listeleri). Seçim bu bilgisayarda saklanır; tarayıcı her açılışta bir kez izin ister.</p>
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><button class="btn pri" id="imPick">📁 Klasör seç / değiştir</button><button class="btn" id="imScan">⟳ Şimdi tara</button><span class="hint" id="imFi"></span></div>
      <h3 style="margin-top:22px">İstasyon rolleri ve yetkiler</h3><p class="hint">Kimin hangi istasyonda (CNC Lazer, Abkant, Kaynak, Takım/Grup lideri) onay verdiği ve İmalat yöneticisi: <b>Ayarlar › Organizasyon ve yetkiler</b> › pozisyon kartı › “İmalat istasyon rolü”. Sekmeyi kimin gördüğü de aynı kartta.</p><button class="btn" id="imOrg">Organizasyon ve yetkilere git</button>`;
    document.body.appendChild(sv);
    const fi=async()=>{ const h=await kvGet("dir"), last=await kvGet("lastSync"); $("imFi").textContent=h?`Bağlı: ${h.name}${last?` · son tarama ${last}`:""}`:"Klasör bağlı değil"; };
    sv.querySelector("#imPick").onclick=async()=>{ await pickFolder(); fi(); }; sv.querySelector("#imScan").onclick=async()=>{ await scanFolder(true); fi(); }; sv.querySelector("#imOrg").onclick=()=>openSettings();
    window.__tmsView=v=>{ const set=v==="set"; document.documentElement.classList.toggle("imset",set); sv.hidden=!set; if(set) fi(); return true; }; }
  window.__imRemote=async()=>{ if(document.querySelector("dialog[open]")){ window.__imPend=true; return; } const a=document.activeElement; if(a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)){ window.__imPend=true; return; } await loadParts(); renderProjects(); renderUserBox(); };
  document.addEventListener("close",()=>{ if(window.__imPend){ window.__imPend=false; setTimeout(()=>window.__imRemote(),200); } },true);
  IMH.load().then(async()=>{ await loadParts(); renderUserBox(); renderProjects(); });
}
'''
k = s.rindex('\n})();\n</script>'); s = s[:k] + ADAPT + s[k:]
open(ROOT + 'apps/imalat.html', 'w', encoding='utf-8').write(HEAD + s + '\n</body></html>')
print('ok')
