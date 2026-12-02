# Proses Kontrol: orijinal Excel formlarının yapısını çıkarır (madde satırları, onay sütunları, not alanı) ve şablonları base64 olarak gömer
import openpyxl, glob, re, json, base64, zipfile, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'apps', 'proses_tpl')
out = {}
for f in sorted(glob.glob(os.path.join(D, 'FG-O-09.*.xlsx'))):
    code = re.search(r'FG-O-09\.\d+', os.path.basename(f)).group(0)
    wb = openpyxl.load_workbook(f); ws = wb.worksheets[0]
    z = zipfile.ZipFile(f)
    wbx = z.read('xl/workbook.xml').decode('utf-8'); rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8')
    rid = re.search(r'<sheet [^>]*r:id="([^"]+)"', wbx).group(1)
    tgt = re.search(r'<Relationship [^>]*Id="%s"[^>]*Target="([^"]+)"' % rid, rels) or re.search(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="%s"' % rid, rels)
    sheet = 'xl/' + tgt.group(1).lstrip('/').replace('xl/', '')
    items = []; lst = []; vals = []; inList = False
    hdr = {}
    for r in range(1, ws.max_row + 1):
        a = ws.cell(r, 1).value; b = ws.cell(r, 2).value
        if isinstance(a, str) and 'EKSİK LİSTESİ' in a.upper(): inList = True; continue
        if isinstance(a, (int, float)) or (isinstance(a, str) and re.match(r'^\d+$', a.strip())):
            if inList: lst.append(r); continue
            bools = [ws.cell(r, c).column_letter for c in range(3, 8) if isinstance(ws.cell(r, c).value, bool)]
            if isinstance(b, str) and len(b) > 8: items.append({'r': r, 'cb': bools})
    # ölçü satırları (DWE: C24 Değer, E24 Birim)
    for r in range(1, ws.max_row + 1):
        for c in range(1, 8):
            v = ws.cell(r, c).value
            if isinstance(v, str) and v.startswith('Değer'): hdr['valRow'] = r
    merges = [str(m) for m in ws.merged_cells.ranges]
    last = max(x['r'] for x in items) if items else 7
    notes = None
    for m in merges:
        a, b = m.split(':'); ra = int(re.sub(r'\D', '', a)); rb = int(re.sub(r'\D', '', b))
        if a.startswith('A') and ra > last and rb - ra >= 3 and (notes is None or ra < notes[0]): notes = (ra, rb, m)
    out[code] = {'sheet': sheet, 'items': items, 'list': lst, 'notes': notes, 'max': ws.max_row, 'b64': base64.b64encode(open(f, 'rb').read()).decode()}
    print(code, sheet, len(items), 'cb', items[0]['cb'] if items else None, 'list', len(lst), 'notes', notes, 'max', ws.max_row, file=sys.stderr)
json.dump(out, sys.stdout)
