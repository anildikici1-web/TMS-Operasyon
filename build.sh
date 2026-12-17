#!/bin/sh
# Programı derler: src/proses → apps/proses.html, apps/*.html + çekirdek (shell_pre/post) → dist/TMS_Kalite_Merkezi.html, sunucu klasörü + zip
set -e
cd "$(dirname "$0")"
python3 src/proses/mk.py
python3 src/imalat/mk.py
python3 - <<'PY'
t=open("tools/trav.js").read()
for p in ("apps/test.html","apps/tmm.html"):
    s=open(p).read(); i=s.index("/*@TRAV@*/\n")+11; j=s.index("/*@/TRAV@*/"); s=s[:i]+t+s[j:]; open(p,"w").write(s)
PY
mkdir -p dist/TMS_Kalite_Sunucu
python3 tools/pack.py pack - dist/TMS_Kalite_Merkezi.html
python3 -c "import time;p='dist/TMS_Kalite_Merkezi.html';s=open(p,encoding='utf-8').read();s=s.replace('<meta charset=\"utf-8\">','<meta charset=\"utf-8\"><meta name=\"tms-build\" content=\"'+time.strftime('%Y%m%d%H%M%S')+'\">',1);open(p,'w',encoding='utf-8').write(s)"
cp dist/TMS_Kalite_Merkezi.html dist/TMS_Kalite_Sunucu/
cp server/*.py server/tms_aday.html server/KURULUM.txt server/baslat.bat server/icon-*.png dist/TMS_Kalite_Sunucu/
mkdir -p dist/TMS_Kalite_Sunucu/lib && cp server/lib/* dist/TMS_Kalite_Sunucu/lib/
rm -rf dist/TMS_Kalite_Sunucu/__pycache__
cd dist && rm -f TMS_Kalite_Sunucu.zip && zip -qr TMS_Kalite_Sunucu.zip TMS_Kalite_Sunucu && echo ok
