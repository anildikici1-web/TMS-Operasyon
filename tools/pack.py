# Tek HTML paketini aç / yeniden paketle.  python3 tools/pack.py unpack base.html   |   python3 tools/pack.py pack base.html out.html
import json,sys,os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def split(s):
    i=s.index('const APPS = ')+len('const APPS = '); obj,n=json.JSONDecoder().raw_decode(s,i); return s[:i],obj,s[n:]
if sys.argv[1]=='unpack':
    s=open(sys.argv[2],encoding='utf8').read(); a,obj,b=split(s)
    open(B+'/shell_pre.html','w',encoding='utf8').write(a); open(B+'/shell_post.html','w',encoding='utf8').write(b)
    meta={}
    for k,v in obj.items():
        open(B+'/apps/'+k+'.html','w',encoding='utf8').write(v['html']); meta[k]={x:y for x,y in v.items() if x!='html'}
    json.dump(meta,open(B+'/apps/_meta.json','w'),ensure_ascii=False,indent=1); print({k:len(v['html']) for k,v in obj.items()})
else:
    meta=json.load(open(B+'/apps/_meta.json')); obj={}
    for k,m in meta.items(): obj[k]=dict(m); obj[k]['html']=open(B+'/apps/'+k+'.html',encoding='utf8').read()
    j=json.dumps(obj,ensure_ascii=False).replace('<','\\u003c')
    s=open(B+'/shell_pre.html',encoding='utf8').read()+j+open(B+'/shell_post.html',encoding='utf8').read()
    open(sys.argv[3],'w',encoding='utf8').write(s); print(len(s))
