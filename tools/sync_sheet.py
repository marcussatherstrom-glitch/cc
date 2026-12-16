"""Hämtar korten, länkarna och guiden från Google Sheet och skriver data/*.csv.
Kräver miljövariabeln SHEET_ID. Arket måste vara delat som 'Alla med länken kan visa'.
Avbryter utan att ändra något om svaret ser fel ut."""
import csv,io,os,sys,urllib.parse,urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SID=os.environ.get('SHEET_ID','').strip()
if not SID: sys.exit('SHEET_ID saknas')
def fetch(tab):
    u='https://docs.google.com/spreadsheets/d/%s/gviz/tq?tqx=out:csv&sheet=%s'%(SID,urllib.parse.quote(tab))
    t=urllib.request.urlopen(u,timeout=60).read().decode('utf-8')
    if t.lstrip().lower().startswith('<!doctype') or '<html' in t[:200].lower(): sys.exit('Fick HTML i stället för CSV för fliken %s. Är arket delat med länk?'%tab)
    return list(csv.DictReader(io.StringIO(t)))
def clean(v): return (v or '').strip()
def write(name,cols,rows):
    with open(os.path.join(ROOT,'data',name),'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=cols,delimiter=';'); w.writeheader()
        for r in rows: w.writerow({c:r.get(c,'') for c in cols})
# Kort
kort=fetch('Kort'); out=[]
for r in kort:
    r={k.strip():clean(v) for k,v in r.items() if k}
    if not r.get('key'): continue
    r['fordelar']=' | '.join(r[k] for k in ('fordel_1','fordel_2','fordel_3','fordel_4') if r.get(k))
    r['fakta']=' | '.join(r[k] for k in ('fakta_1','fakta_2','fakta_3','fakta_4','fakta_5','fakta_6') if r.get(k))
    r['aktiv']=r.get('aktiv','ja').lower() or 'ja'
    if not r.get('betyg'): r['betyg']='5'
    out.append(r)
if len(out)<10: sys.exit('Bara %d kort i arket, avbryter (förväntade minst 10).'%len(out))
for r in out:
    if not r.get('namn'): sys.exit('Kortet %s saknar namn'%r['key'])
    if not r['betyg'].isdigit() or not 0<=int(r['betyg'])<=5: sys.exit('Kortet %s har ogiltigt betyg: %s'%(r['key'],r['betyg']))
# Länkar
lan=[{k.strip():clean(v) for k,v in r.items() if k} for r in fetch('Länkar')]
lan=[r for r in lan if r.get('slug')]
if len(lan)<10: sys.exit('Bara %d länkar i arket, avbryter.'%len(lan))
for r in lan:
    r['aktiv']=r.get('aktiv','ja').lower() or 'ja'
    if r['aktiv']=='ja' and not r['url'].startswith('http'): sys.exit('Länken %s har ingen giltig url'%r['slug'])
# Guide
gui=[{k.strip():clean(v) for k,v in r.items() if k} for r in fetch('Guide')]
gui=[r for r in gui if r.get('nyckel')]
if not any(r['nyckel']=='guide_lank' for r in gui): sys.exit('Fliken Guide saknar raden guide_lank')
write('kort.csv',['key','namn','bild','betyg','fordelar','fakta','knapptext','lank','direkt','recension','aktiv'],out)
write('lankar.csv',['slug','url','namn','aktiv'],lan)
write('guide.csv',['nyckel','varde'],gui)
print('OK: %d kort, %d länkar, %d guide-rader'%(len(out),len(lan),len(gui)))
