import re,json,sys
sys.path.insert(0,'tools');from lead_tags import T,R,FUNDREGION
s=open('./index.html').read()
F=json.loads(re.search(r'const FUNDS=(\[.*?\]);\n',s,re.S).group(1))
TL=json.loads(re.search(r'const TL=(\{.*?\});\n',s,re.S).group(1))
REG={c:r for r,v in R.items() for c in v.split('|')}
def amount(t):
    m=re.search(r'(A\$|\$|€|£)\s?([\d.]+)\s?(B|M|K)?',t)
    if not m: return None
    v=float(m.group(2));v*={'B':1000,'M':1,'K':.001,None:1}[m.group(3)]
    v*={'$':1,'€':1.1,'£':1.3,'A$':.66}[m.group(1)];return round(v,2)
def stage(t,amt):
    if re.search(r'pre-seed',t,re.I):return 'pre',False
    if re.search(r'series [c-g]',t,re.I):return 'c',False
    if re.search(r'series b',t,re.I):return 'b',False
    if re.search(r'series a',t,re.I):return 'a',False
    if re.search(r'\bseed\b',t,re.I):return 'seed',False
    if amt is None:return None,True
    return ('seed' if amt<8 else 'a' if amt<30 else 'b' if amt<80 else 'c'),True
out=[]
for f in F:
    deals=[]
    for y in f['years']:
        for d in y['deals']:
            a=amount(d['round']);st,inf=stage(d['round'],a)
            deals.append({"co":d['co'],"yr":y['year'],"rd":d['round'],"st":st,"inf":inf,"amt":a,"sec":T[d['co']].split(),"rg":REG.get(d['co'],FUNDREGION.get(f['id'],'US')),"src":d['src'],"note":d['note']})
    sc=[sum(x['rate'] for x in y['deals'])/len(y['deals']) for y in f['years'] if y['deals']]
    tl=TL.get(f['id'],{});lab=tl[max(tl,key=int)] if tl else None
    out.append({"id":f['id'],"name":f['name'],"hq":FUNDREGION.get(f['id'],'US'),"tax":round(sum(sc)/len(sc),1) if sc else None,"lab":lab,"deals":deals})
n=sum(len(f['deals']) for f in out)
print('funds',len(out),'deals',n,'inferred stage',sum(d['inf'] for f in out for d in f['deals']),'no stage',sum(d['st'] is None for f in out for d in f['deals']))
html=open('tools/template.html').read().replace('__DATA__',json.dumps(out,ensure_ascii=False,separators=(',',':'))).replace('__NDEALS__',str(n)).replace('__NFUNDS__',str(sum(1 for f in out if f['deals'])))
import os;os.makedirs('./lead',exist_ok=True)
open('./lead/index.html','w').write(html);print('written')
