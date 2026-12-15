import json,re
o=json.load(open('items.json'))
x=o['FG-O-09.01'][4]; i=x['tr'].index(' (Verification'); en0=x['tr'][i+2:].strip(); x['tr']=x['tr'][:i].strip(); x['en']=en0+' ('+x['en']+')'
M=['VP','VS','VM','VC','SCU','IRA','IRW','ISWO','ISAO','ISCM','PKS','TKS','WMU','HSC','APU','DWE']
REF=set(M)-{'APU','DWE'}; ALL=set(M)-{'DWE'}
WATER={'IRW','ISWO','HSC'}; BELT={'SCU','IRA','IRW','ISCM','APU'}; DRIP={'SCU','IRA','IRW','ISCM','APU','TKS'}
SPLIT={'VS','ISWO','ISAO'}
F=[('mek','FG-O-09.01','20','Mekanik','Mechanical','Mekanik Montaj Proses Kontrol Formu','Mechanical Assembly Process Control Form',None,ALL),
('bor','FG-O-09.11','09','Borulama','Piping','Borulama Montaj Proses Kontrol Formu','Piping Assembly Process Control Form',None,REF),
('pano','FG-O-09.32','02','Elektrik','Electrical','Elektrik Pano Kontrol Formu','Electric Panel Control Form',None,ALL),
('elk','FG-O-09.33','05','Elektrik','Electrical','Elektrik Ürün Kontrol Formu','Electrical Product Control Form',None,ALL),
('vak','FG-O-09.29','00','Borulama','Piping','Azot, Vakum, Gaz Şarjı ve Kaçak Testi Kontrol Formu','Nitrogen, Vacuum, Refrigerant Charge and Leak Test Control Form',None,REF),
('atx','FG-O-09.25','00','ATEX','ATEX','Cihaz ATEX Uygunluk Kalite Kontrol Formu','Device ATEX Conformity Quality Control Form','atex',ALL),
('atxe','FG-O-09.26','02','ATEX','ATEX','Kompresör, Su Pompası, Fan ATEX Uygunluk Kalite Kontrol Formu','Compressor, Water Pump, Fan ATEX Conformity Quality Control Form','atex',ALL),
('atxp','FG-O-09.27','00','ATEX','ATEX','Pano, Buat ATEX Uygunluk Kalite Kontrol Formu','Panel, Junction Box ATEX Conformity Quality Control Form','atex',ALL),
('yag','FG-O-09.31','01','Yağmur testi','Rain test','Su Sızdırmazlık Testi Kontrol Formu','Water Tightness Test Control Form','out',ALL),
('dwe','FG-O-09.18','02','DWE','DWE','DWE Drenaj Suyu Buharlaştırıcısı Test ve Kontrol Formu','DWE Evaporator Test and Control Form',None,{'DWE'}),
('son','FG-O-09.05','16','Son kontrol','Final inspection','Paketleme Öncesi Son Kalite Kontrol Formu','Pre-Packaging Final Quality Control Form',None,set(M)),
('pak','FG-O-09.06','06','Paketleme','Packaging','Sevkiyat Öncesi Paketleme Kontrol Formu','Packaging Control Form Before Shipment',None,set(M)),
]
RULES=[(r'kompresör|rotalock|expansion|soğutucu akışkan|azot|yağ ayırıcı|dryer|kapiler|basınç switch|basınç otomati|yağ switch|alçak basınç|yüksek basınç|gümüş kaynağı|sıvı deposu|bakır boru|kondenser|vakum|gaz şarj|ünyon|p&id|pi&d|soğutma|yağ cebi|kapasite kontrol|regülasyon vanası|solenoid|hissedici',REF),
(r'su soğutmalı|su borular|pompa|flow switch|glikol|su tesisatı',WATER),
(r'kayış|kasnak|burç',BELT),(r'damla tutucu',DRIP),(r'bölünebilir|harici kondenser|iç ünite, dış ünite|takımlarının|ayrı kondenser',SPLIT)]
COND=[(r'ex-proof|ürün atex ise|atex veya spiralli',"atex"),(r'dış ortam',"out")]
out=[]
for fid,code,rev,proc,proce,tr,en,cond,base in F:
    its=[]
    if fid=='olc':
        pass
    for i,x in enumerate(o.get(code,[])):
        t=(x['tr']+' '+x['en']).lower(); ms=set(base)
        for rx,S in RULES:
            if fid in ('dwe','son','pak','vak') : break
            if re.search(rx,t): ms&=S
        # özel
        if fid=='son' and re.search(r'kompresör|rotalock|basınç|azot|gaz|bakır boru|kondenser|ünyon|motor koruma',t): ms&=REF|{'APU'} if 'motor koruma' in t else REF
        if fid=='son' and re.search(r'su soğutmalı|glikol',t): ms&=WATER|{'DWE'}
        if fid=='son' and 'takımları' in t: ms&=SPLIT
        if fid=='son' and 'harici kondenser' in t: ms&=SPLIT
        c=None
        if 'yağ switch' in t: t=t.replace('dış ortam','')
        for rx,cc in COND:
            if re.search(rx,t) and cond is None: c=cc
        if fid!='dwe' and not re.search(r'kompresör|kondenser|rotalock|yağ ayırıcı|sıvı deposu|yağ seviy|yağ cebi|harici kondenser|dış ünite', t): ms=ms|{'IC'}
        it={'id':f'{fid}{i+1}','tr':x['tr'],'en':x['en'] or x['tr'],'m':[m for m in M+['IC'] if m in ms]}
        if c: it['c']=c
        raw=[r for r in x['raw'] if isinstance(r,str) and r.strip()]
        if fid=='dwe' and raw: it['v']=[[raw[0],'Değer','Value']]
        if fid=='vak' and i<4: it['en']=['Has the oil in the vacuum pump been checked for cleanliness?','Are there gaskets on the hoses connected to the vacuum pump?','Are the hoses connected to the suction (return) line and the liquid line, and is the solenoid valve coil installed?','Are the compressor suction (return) and discharge line valves open?'][i]
        if fid=='vak' and i==4: it['tr'],it['en'],it['v']='Azot testi','Nitrogen Test',[['°C','Başlangıç sıcaklığı','Start temperature'],['bar','Başlangıç basıncı','Start pressure'],['°C','Bitiş sıcaklığı','Finish temperature'],['bar','Bitiş basıncı','Finish pressure'],['h','Süre','Time']]
        if fid=='vak' and i==5: it['tr'],it['en'],it['v']='Vakum testi','Vacuum Test',[['micron','Vakum','Micron'],['micron','Decay testi sonrası','After decay test'],['dk','Decay test süresi','Decay test time']]
        its.append(it)
        if fid=='vak' and i==5: its.append({'id':'vak7','tr':'Soğutucu akışkan şarjı','en':'Refrigerant Charge','m':list(it['m']),'v':[['','Akışkan tipi','Refrigerant type'],['kg','Şarj miktarı','Charge amount'],['h','Süre','Time']]})
    if fid=='vak':  # 15.12.2026: hortum basma + sıvı hattı, decay min 10 dk, özel vakum hortumu, sniffing (≥10 foto)
        for x in its:
            if x['id']=='vak3': x['tr'],x['en']='Hortumlar basma hattına ve dönüş hattına bağlanıp selenoid valf manyetiği takıldı mı ?','Are the hoses connected to the discharge line and the suction (return) line, and is the solenoid valve coil installed?'
            if x['id']=='vak6': x['v'][2]=['dk','Decay test süresi (min 10 dk)','Decay test time (min 10 min)']
        mm=list(its[0]['m']); its.append({'id':'vak8','tr':'Vakum işlemine özel vakum hortumu kullanıldı mı? (Soğutucu akışkan şarj hortumu kullanılmadı)','en':'Was a dedicated vacuum hose used for evacuation (not the refrigerant charging hose)?','m':mm}); its.append({'id':'vak9','tr':'Sniffing testi (kaçak dedektörü ile)','en':'Sniffing test (with leak detector)','m':mm,'ph':10})
    d={'id':fid,'code':code,'rev':rev,'proc':proc,'procE':proce,'tr':tr,'en':en,'base':[m for m in M if m in base],'items':its}
    if cond: d['c']=cond
    if fid in ('pak','yag'): d['foto']=1
    if fid=='olc': d['meas']=1
    out.append(d)
js='const PK_MODELS='+json.dumps(M+['IC'])+';\nconst FORMS='+json.dumps(out,ensure_ascii=False)+';\n'
open('forms.js','w').write(js)
for f in out: print(f['id'],len(f['items']),{m:sum(m in it['m'] for it in f['items']) for m in ['VP','SCU','HSC','APU','DWE']}, [it['id'] for it in f['items'] if it.get('c')])
print(len(js))
