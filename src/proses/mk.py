# Proses Kontrol programını üretir: src/proses/* -> apps/proses.html  (python3 src/proses/mk.py)
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'; ROOT = os.path.dirname(os.path.dirname(D[:-1])) + '/'
t = open(D + 'app2_tpl.html', encoding='utf-8').read(); f = open(D + 'forms.js', encoding='utf-8').read(); tp = json.load(open(D + 'tpl.json', encoding='utf-8'))
for k, v in tp.items():
    if k == 'FG-O-09.29' and not v['rev']: v['rev'] = '0'
tpl = 'const TPL=' + json.dumps(tp) + ';'
pl = open(ROOT + 'apps/plan.html', encoding='utf-8').read(); i = pl.index('<script>!function(t,e){"object"==typeof exports'); j = pl.index('</script>', pl.index('root.PDFW = W;')) + 9
t = t.replace('</style></head>', '</style>' + pl[i:j] + '</head>', 1)  # PDFLIB + fontlar + PDFW (plan.html'den)
open(ROOT + 'apps/proses.html', 'w', encoding='utf-8').write(t.replace('/*__FORMS__*/', f).replace('/*__TPL__*/', tpl))
print('ok')
