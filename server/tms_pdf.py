# -*- coding: utf-8 -*-
"""Word / Excel → PDF (LibreOffice). Biçim bozulmaz: belgenin kendisi PDF'e basılır.
Word'de içindekiler ve alanlar (sayfa numaraları) PDF'ten önce güncellenir.
Gerekli: sudo apt install libreoffice-writer libreoffice-calc python3-uno"""
import os, shutil, subprocess, tempfile, time, socket

def _soffice():
    for c in ('soffice', 'libreoffice', '/usr/bin/soffice', '/usr/lib/libreoffice/program/soffice', '/opt/libreoffice/program/soffice'):
        p = shutil.which(c) or (c if os.path.isfile(c) else None)
        if p: return p
    return None

def available():
    return bool(_soffice())

def _free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def _uno_convert(src, dst, ext, prof):
    """LibreOffice'i dinleyici olarak açar; Word'de dizinleri (içindekiler) ve alanları günceller, PDF yazar."""
    import uno
    from com.sun.star.beans import PropertyValue
    port = _free_port()
    proc = subprocess.Popen([_soffice(), '--headless', '--invisible', '--nologo', '--norestore', '--nodefault', '-env:UserInstallation=file://' + prof,
                             '--accept=socket,host=127.0.0.1,port=%d;urp;' % port], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ctx = None; res = uno.getComponentContext().ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', uno.getComponentContext())
        for _ in range(60):
            try: ctx = res.resolve('uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext' % port); break
            except Exception: time.sleep(0.5)
        if ctx is None: raise RuntimeError('LibreOffice başlatılamadı')
        desk = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
        def P(n, v): x = PropertyValue(); x.Name = n; x.Value = v; return x
        doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(src), '_blank', 0, (P('Hidden', True),))
        if ext == 'docx':
            try:
                for _ in range(2):   # içindekiler → sayfa numaraları değişebilir; iki tur
                    ix = doc.getDocumentIndexes()
                    for i in range(ix.getCount()): ix.getByIndex(i).update()
                    doc.getTextFields().refresh(); doc.refresh()
            except Exception: pass
        flt = 'writer_pdf_Export' if ext == 'docx' else 'calc_pdf_Export'
        doc.storeToURL(uno.systemPathToFileUrl(dst), (P('FilterName', flt),))
        doc.close(True)
        try: desk.terminate()
        except Exception: pass
    finally:
        try: proc.wait(timeout=15)
        except Exception: proc.kill()

def convert(data, ext):
    """data: dosya baytları, ext: 'docx' | 'xlsx' → PDF baytları"""
    if ext not in ('docx', 'xlsx'): raise ValueError('docx ya da xlsx')
    so = _soffice()
    if not so: raise RuntimeError('Sunucuda LibreOffice yok. Kurulum: sudo apt install libreoffice-writer libreoffice-calc python3-uno')
    d = tempfile.mkdtemp(prefix='tmspdf_')
    try:
        src = os.path.join(d, 'belge.' + ext); dst = os.path.join(d, 'belge.pdf'); prof = os.path.join(d, 'profil')
        with open(src, 'wb') as f: f.write(data)
        try: _uno_convert(src, dst, ext, prof)
        except Exception:
            if os.path.exists(dst): os.remove(dst)
        if not os.path.exists(dst):   # uno yoksa: düz dönüştürme
            subprocess.run([so, '--headless', '--norestore', '-env:UserInstallation=file://' + prof, '--convert-to', 'pdf', '--outdir', d, src],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
        if not os.path.exists(dst): raise RuntimeError('PDF oluşturulamadı')
        return open(dst, 'rb').read()
    finally:
        shutil.rmtree(d, ignore_errors=True)
