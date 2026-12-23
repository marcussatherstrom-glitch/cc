import re,csv,json,html,os,shutil
from urllib.parse import unquote
# Bygger hela sajten från data/*.csv och content/*.json. Körs: python3 tools/build.py
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DOM='https://brakreditkort.se'
def rd(p): return list(csv.DictReader(open(OUT+'/data/'+p,encoding='utf-8'),delimiter=';'))
CARDS={d['key']:d for d in rd('kort.csv') if d['aktiv']=='ja'}
LINKS={d['slug']:d for d in rd('lankar.csv')}
GUIDE={d['nyckel']:d['varde'] for d in rd('guide.csv')}
TABLES=json.load(open(OUT+'/data/tabeller.json'))
used_imgs=set()
def esc(x): return html.escape(x,quote=True)
def write(path,h):
    from urllib.parse import unquote
    path=unquote(path)
    h=re.sub(r'<p>\s*</p>\s*','',h)
    if path.endswith('/'):
        for k in CARDS:  # varje kort bara en gång per sida
            c=card(k)
            if c and h.count(c)>1:
                i=h.index(c)+len(c); h=h[:i]+h[i:].replace(c,'')
    p=OUT+path+('index.html' if path.endswith('/') else '')
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(h)
def img(u):
    u=u.replace(DOM,'')
    if u.startswith('/wp-content/uploads/'): used_imgs.add(u)
    return u
def lank(slug):
    return '/till/%s'%slug
AFF='rel="sponsored nofollow noopener" target="_blank"'
ROT=set()
def card(k):
    d=CARDS.get(k)
    if not d: return ''
    href=d['direkt'] or (lank(d['lank']) if d['lank'] else '')
    stars='⭐️'*int(d['betyg'] or 0)
    pros=''.join('<li>%s</li>'%esc(re.sub(r'\s*Till [Rr]ecensionen\s*$','',x)) for x in d['fordelar'].split(' | ') if x)
    facts=''
    for x in d['fakta'].split(' | '):
        if not x: continue
        if ': ' in x: a,b=x.split(': ',1); facts+='<li><span>%s</span><b>%s</b></li>'%(esc(a),esc(b))
        else: facts+='<li class="plain">%s</li>'%esc(x)
    rev='<a class="rev" href="%s">Till recensionen</a>'%d['recension'] if d['recension'] else ''
    btn='<a class="btn" href="%s" %s>%s</a>'%(href,AFF,esc(d['knapptext'] or 'Läs mer och ansök här')) if href else ''
    im='<img src="%s" alt="%s" loading="lazy">'%(img(d['bild']),esc(d['namn'])) if d['bild'] else ''
    if im and href: im='<a href="%s" %s>%s</a>'%(href,AFF,im)
    return ('<div class="card"><div class="c-img%s">%s</div><div class="c-info"><h4>%s</h4><div class="stars">%s</div><ul class="pros">%s</ul></div>'
            '<div class="c-facts"><ul>%s</ul></div><div class="c-btn">%s%s</div></div>')%(' rot' if k in ROT else '',im,esc(d['namn']),stars,pros,facts,btn,rev)
def cards_for_table(tid): return ''.join(card(k) for k in TABLES.get(str(tid),[]))
def cards_html(keys): return '<div class="cards">%s</div>'%''.join(card(k) for k in keys)

BLKT=r'(?:h[1-6]|ul|ol|li|p|hr|table|thead|tbody|tr|td|th|div|blockquote|figure)'
def tidy(c):
    # städar WordPress-autop-rester: <br> mellan block, <p> runt block, överblivna </p>
    for _ in range(4):
        c=c.replace('\t',' ')
        c=re.sub(r'(?:<br\s*/?>\s*)+(?=</?%s\b)'%BLKT,'',c)
        c=re.sub(r'(</%s>|<hr[^>]*>)\s*(?:<br\s*/?>\s*)+'%BLKT,r'\1',c)
        c=re.sub(r'<p(?:\s[^>]*)?>\s*(?=<(?:h[1-6]|ul|ol|hr|table|div|blockquote|figure)\b)','',c)
        c=re.sub(r'(</(?:h[1-6]|ul|ol|table|div|blockquote|figure)>|<hr[^>]*>)\s*</p>',r'\1',c)
        c=re.sub(r'</p>\s*</p>','</p>',c)
        c=re.sub(r'<p(?:\s[^>]*)?>\s*(?:<br\s*/?>)?\s*</p>','',c)
    return c
def reparse(c):
    # låter en riktig HTML-parser rätta nästling (p i p, block i p, överblivna </p>) och tar bort tomma stycken
    import lxml.html as LH
    if not c.strip(): return c
    root=LH.fragment_fromstring(c,create_parent='div')
    for p in list(root.iter('p')):
        if not (p.text or '').strip() and not len(p) and not (p.tail or '').strip() is None and False: pass
        if not (p.text_content() or '').strip() and not p.xpath('.//img|.//iframe|.//svg|.//a'):
            par=p.getparent()
            if par is not None:
                if p.tail:
                    prev=p.getprevious()
                    if prev is not None: prev.tail=(prev.tail or '')+p.tail
                    else: par.text=(par.text or '')+p.tail
                par.remove(p)
    out=(root.text or '')+''.join(LH.tostring(e,encoding='unicode') for e in root)
    return out
def render(c):
    c=tidy(c)
    c=re.sub(r'(@@T:\d+@@)(?:\s*\1)+',r'\1',c)  # samma tabell två gånger i rad i WP-exporten
    return reparse(tidy(re.sub(r'@@T:(\d+)@@',lambda m:cards_for_table(m.group(1)),c)))

SIDOR=json.load(open(OUT+'/content/sidor.json',encoding='utf-8'))
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nya_sidor, nya_lan, nya_sambla, nya_amex
SIDOR+=nya_sidor.NEW+nya_lan.NEW+nya_sambla.NEW+nya_amex.NEW
for p in SIDOR: p['content']=p['body']
PAGES=[p for p in SIDOR if p['typ']=='page']
POSTS=sorted([p for p in SIDOR if p['typ']=='post'],key=lambda p:p['date'],reverse=True)
FAQ=[(f['q'],f['a'],f['slug']) for f in json.load(open(OUT+'/content/faq.json',encoding='utf-8'))]
FAQMAP={'/kreditkort-med-cashback/':['cashback'],'/basta-bensinkorten/':['tanka','bensin'],'/betala-med-mobilen/':['mobil','blippa'],'/kort/gekaskortet/':['gekas','gekåskortet'],'/kreditkort-utan-uc/':['uc']}
def faq_for(path):
    kws=FAQMAP.get(path)
    if path=='/': return [f for f in FAQ if not any(k in (f[0]+f[2]).lower() for ks in FAQMAP.values() for k in ks) or f[2] in('vad-ar-blippa','vilket-kreditkort-ar-bast')][:10]
    if not kws: return []
    return [f for f in FAQ if any(k in (f[0]+' '+f[2]).lower() for k in kws)]
def faq_html(fs):
    if not fs: return ''
    d=''.join('<details><summary>%s</summary><div>%s</div></details>'%(esc(q),render(a)) for q,a,_ in fs)
    sch={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub(r'<[^>]+>','',a).strip()}} for q,a,_ in fs]}
    return '<section class="faq"><h2>Vanliga frågor</h2>%s</section><script type="application/ld+json">%s</script>'%(d,json.dumps(sch,ensure_ascii=False))

NAV=[('/','Brakreditkort.se'),('/kort/','Alla kreditkort')]
DROP=[('/bra-kreditkort-med-bonus/','Kreditkort med bonus'),('/kreditkort-utan-avgift/','Kreditkort utan avgift'),('/kreditkort-med-cashback/','Kreditkort med cashback'),('/kreditkort-med-lag-ranta/','Kreditkort med låg ränta'),('/kreditkort-utan-uc/','Kreditkort utan UC'),('/kreditkort-utan-inkomst/','Kreditkort utan inkomst'),('/kreditkort-utan-valutapaslag/','Kreditkort utan valutapåslag'),('/basta-kreditkortet-pa-resan/','Bästa kreditkortet på resan'),('/kreditkort-student-basta/','Kreditkort för studenter'),('/basta-kreditkortet-for-rabatter/','Kreditkort för rabatter'),('/basta-bensinkorten/','Bensinkort'),('/foretagskort/','Företagskort'),('/betalkort/','Betalkort'),('/bankkort-barn/','Bankkort till barn'),('/betala-med-mobilen/','Betala med mobilen')]
RECS=[('/klarna-kreditkort/','Klarna'),('/forex-kreditkort/','Forex'),('/seb-kreditkort/','SEB'),('/swedbank-kreditkort/','Swedbank'),('/sas-eurobonus-kreditkort/','SAS EuroBonus'),('/nordea-kreditkort/','Nordea')]
GUIDER=[('/kreditkort-med-betalningsanmarkning/','Kreditkort med betalningsanmärkning'),('/kreditkort-med-lounge-access/','Kreditkort med lounge access'),('/amex-kort/','Amex-kort: vilket ska du välja?'),('/ta-ut-pengar-med-kreditkort/','Ta ut pengar med kreditkort'),('/virtuellt-kreditkort/','Virtuellt kreditkort')]
REVS=[('/kort/norwegian-kreditkort/','Norwegian Kreditkort'),('/kort/remember-kreditkort/','Re:member kreditkort'),('/kort/marginalen-traveller-kreditkort/','Marginalen Traveller'),('/kort/revolut-standard/','Revolut Standard'),('/kort/collector-easycard-kreditkort/','Collector Easycard'),('/kort/gekaskortet/','Gekåskortet')]
LOGO='<svg width="34" height="26" viewBox="0 0 34 26" aria-hidden="true"><rect width="34" height="26" rx="4" fill="#38b24a"/><rect y="5" width="34" height="5" fill="#1d2a2f"/><rect x="4" y="16" width="14" height="3" rx="1.5" fill="#fff"/></svg>'
def head(title,desc,path,schema=None,ogimg='',noindex=False):
    sc='<script type="application/ld+json">%s</script>'%json.dumps(schema,ensure_ascii=False) if schema else ''
    return ('<!DOCTYPE html><html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s%s">%s'
      '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="website"><meta property="og:url" content="%s%s">%s'
      '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="stylesheet" href="/css/style.css">%s</head><body>')%(
      esc(title),esc(desc),DOM,path,'<meta name="robots" content="noindex,follow">' if noindex else '',esc(title),esc(desc),DOM,path,
      '<meta property="og:image" content="%s%s">'%(DOM,ogimg) if ogimg else '',sc)
def header(cur):
    n=''.join('<a href="%s"%s>%s</a>'%(u,' class="on"' if u==cur else '',t) for u,t in NAV)
    dd='<div class="dd"><button type="button" class="ddb" aria-expanded="false">Kreditkort <span>▾</span></button><div class="ddm">%s</div></div>'%''.join('<a href="%s">%s</a>'%(u,t) for u,t in DROP)
    dd+='<div class="dd"><button type="button" class="ddb" aria-expanded="false">Recensioner <span>▾</span></button><div class="ddm">%s</div></div>'%''.join('<a href="%s">%s</a>'%(u,t) for u,t in RECS+GUIDER)
    n+=dd+'<a href="/lana-pengar/">Låna pengar</a><a href="/nyheter/">Nyheter</a><a href="/om-oss/">Om oss</a>'
    return ('<a class="skip" href="#main">Hoppa till innehållet</a><header class="top"><div class="wrap hd"><a class="logo" href="/">%s<span>Brakreditkort.se</span></a>'
            '<button class="burger" type="button" aria-label="Meny" aria-expanded="false">☰</button><nav class="nav">%s</nav></div></header>')%(LOGO,n)
def footer():
    nw=''.join('<li><a href="%s">%s</a></li>'%(p['path'],esc(p['title'])) for p in POSTS[:6])
    rv=''.join('<li><a href="%s">%s</a></li>'%(u,t) for u,t in REVS[:5])
    ds=''.join('<li><a href="%s">%s</a></li>'%(u,t) for u,t in DROP[:12])
    return ('<footer class="foot"><div class="wrap fg"><div><a class="logo" href="/">%s<span>Brakreditkort.se</span></a><p>Alla bra kreditkort på en plats. Hitta det perfekta kortet för dig och spara tusentals kronor.</p></div>'
      '<div><h5>Nyheter</h5><ul>%s</ul></div><div><h5>Populära kreditkort</h5><ul>%s</ul></div><div><h5>Brakreditkort.se</h5><ul>%s</ul></div></div>'
      '<div class="wrap disc"><p><strong>Att låna kostar pengar.</strong> Betalar du inte tillbaka i tid kan du få ränta, avgifter och en betalningsanmärkning.</p><p><strong>Annonslänkar:</strong> Brakreditkort.se kan få ersättning om du ansöker om ett kort eller köper en produkt via våra länkar. Det kostar dig inget extra och påverkar inte vilket pris eller vilka villkor du får. Uppgifter om ränta, avgifter och villkor kan ändras, kontrollera alltid hos kortutgivaren. Representativt exempel för kreditkort finns hos respektive kortutgivare.</p>'
      '<p>© %s Brakreditkort.se · <a href="/om-oss/">Om oss</a></p></div></footer>'
      '<dialog id="guide" aria-labelledby="gt"><form method="dialog" class="gf" id="gform"><button type="button" class="gx" aria-label="Stäng">✕</button><h2 id="gt">Hitta rätt kreditkort för dig</h2><p>Fyll i informationen för att ta fram rätt kreditkort för dig.</p>'
      '<label>💰 Månadslön före skatt<input type="range" name="lon" min="0" max="80000" step="1000" value="0" data-out="o1"></label><output id="o1">0 kr</output>'
      '<fieldset><legend>🚗 Till bilen</legend><label class="ck"><input type="checkbox" name="bil"> Jag vill samla bonus när jag tankar</label></fieldset>'
      '<fieldset><legend>🌴 Utlandsbetalningar</legend><label class="ck"><input type="checkbox" name="utland"> Jag vill använda kortet utomlands</label></fieldset>'
      '<label>Antal resdagar per år<input type="range" name="dagar" min="0" max="100" step="1" value="0" data-out="o2"></label><output id="o2">0</output>'
      '<fieldset><legend>🥇 Viktigast för mig när jag väljer kreditkort</legend><label class="ck"><input type="radio" name="prio" value="avgift"> Låg avgift</label><label class="ck"><input type="radio" name="prio" value="kredit"> Hög kredit</label><label class="ck"><input type="radio" name="prio" value="bonus"> Bra bonusprogram</label></fieldset>'
      '<button class="btn" type="submit" id="gsub">Ta fram mitt kreditkort</button><p class="gn">Du skickas vidare till kortutgivaren. Annonslänk.</p></form></dialog>'
      '<script>window.GUIDE_LINK="/till/%s";</script><script src="/js/main.js" defer></script></body></html>')%(LOGO,nw,rv,ds,'2019–2026',GUIDE['guide_lank'])
NOTICE='<div class="kostar" role="note"><div class="wrap"><strong>Att låna kostar pengar.</strong> Använder du kredit och inte betalar tillbaka i tid kan du få ränta, avgifter och i värsta fall en betalningsanmärkning. Ta bara en kredit du är säker på att kunna betala tillbaka.</div></div>'
def page(path,title,desc,body,cur=None,schema=None,ogimg='',crumbs=None,noindex=False):
    if 'class="hero"' in body and path not in ('/','/404.html','/om-oss/','/nyheter/') and not noindex:
        body=body+NOTICE  # längst ned i innehållet, aldrig överst
    cr=''
    if crumbs: cr='<nav class="crumbs wrap" aria-label="Brödsmulor"><a href="/">Brakreditkort.se</a> › %s</nav>'%' › '.join(crumbs)
    write(path,head(title,desc,path,schema,ogimg,noindex)+header(cur or path)+'<main id="main">%s%s</main>'%(cr,body)+footer())
def post_card(p):
    th='<img src="%s" alt="" loading="lazy">'%img(p['thumb']) if p['thumb'] else '<div class="ph"></div>'
    ex=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>|\[[^\]]+\]','',p['content']))).strip()[:150]
    return '<article class="pc"><a href="%s" class="pci">%s</a><h3><a href="%s">%s</a></h3><p class="meta">%s</p><p>%s…</p></article>'%(p['path'],th,p['path'],esc(p['title']),p['date'],esc(ex))

# ---------- sidor ----------
REVKEY={d['recension']:k for k,d in CARDS.items() if d['recension']}
SKIP={'/nyheter/','/','/om-oss/'}
def strip_title(c,title):
    c=re.sub(r'^\s*<h1[^>]*>.*?</h1>','',c,count=1,flags=re.S)
    return c
def hero(h1,sub=''):
    return '<section class="hero"><div class="wrap"><h1>%s</h1>%s</div></section>'%(h1,'<p>%s</p>'%sub if sub else '')
def schema_art(p,t):
    return {"@context":"https://schema.org","@type":"Article","headline":t,"datePublished":p['date'],"author":{"@type":"Organization","name":"Brakreditkort.se"},"publisher":{"@type":"Organization","name":"Brakreditkort.se","url":DOM}}
for p in PAGES:
    path=p['path']
    if path in SKIP or '?' in path: continue
    body=render(p['body'])
    top=''; 
    if path in REVKEY:
        top=cards_html([REVKEY[path]])
        body=re.sub(r'<img [^>]*>','',body,count=1)
        body=re.sub(r'<a class="btn btn-inline"[^>]*>Ansök nu</a>','',body,count=1)
    if path=='/kort/': top=''
    if path in nya_sambla.BOXPATHS: body+=nya_sambla.BOX
    fq=faq_html(faq_for(path))
    h1=esc(p['title'])
    page(path,p['mtitle'],p['mdesc'] or re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',body))[:155],
         hero(h1)+'<div class="wrap content">%s%s%s</div>'%(top,body,fq),schema=schema_art(p,p['title']),crumbs=[esc(p['title'])])
for p in POSTS:
    body=render(p['body'])
    th='<img class="feat" src="%s" alt="" loading="lazy">'%img(p['thumb']) if p['thumb'] else ''
    rel=''.join(post_card(q) for q in POSTS[:3] if q['path']!=p['path'])
    page(p['path'],p['mtitle'],p['mdesc'] or re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',body))[:155],
         hero(esc(p['title']))+'<article class="wrap content post">%s<p class="meta">Publicerad %s</p>%s</article><section class="wrap"><h2>Fler artiklar</h2><div class="pgrid">%s</div></section>'%(th,p['date'],body,rel),
         cur='/nyheter/',schema=schema_art(p,p['title']),crumbs=['<a href="/nyheter/">Nyheter</a>',esc(p['title'])])
# nyheter
page('/nyheter/','Nyheter om kreditkort | Brakreditkort.se','Senaste nyheterna, guiderna och artiklarna om kreditkort.',hero('Nyheter','Guider och nyheter om kreditkort')+'<div class="wrap"><div class="pgrid">%s</div></div>'%''.join(post_card(p) for p in POSTS),crumbs=['Nyheter'])
# om oss
om=[p for p in PAGES if p['path']=='/om-oss/'][0]
omb=render(om['body'])
page('/om-oss/',om['mtitle'],om['mdesc'] or 'Om Brakreditkort.se',hero('Om oss')+'<div class="wrap content">%s</div>'%omb,crumbs=['Om oss'])

# startsida
def sec(t,inner,cls=''): return '<section class="sec %s"><div class="wrap">%s%s</div></section>'%(cls,'<h2>%s</h2>'%t if t else '',inner)
GL='<button type="button" class="btn btn-alt" data-open="guide">Till Kreditkortsguiden</button>'
reasons=[('BONUSAR','Bra kreditkort kommer att ge dig de bästa bonusarna du kan få på marknaden. Bonusar fungerar på så vis att kreditkortet har ett bonussystem där du får poäng varje gång du använder kortet. Bra va? Med bra kreditkort kan du sen använda bonuspoängen för att göra inköp, resa eller bo på hotell.'),
('FÖR UTLANDSRESAN','Med ett bra kreditkort på semestern får du väldigt bra förmåner bara av att boka resan med ditt kreditkort. Bokar du din resa med ett bra kreditkort får du försäkringar som reseförsäkring och avbeställningsskydd. Ingen anledning till att betala dyra pengar för detta, det ingår i ett bra kreditkort.'),
('RÄNTEFRI KREDIT','De bästa kreditkorten ger dig räntefri kredit i upp till 45 dagar, vilket gör kreditkortet helt gratis. Betala tillbaka din kredit inom dessa dagarna för att slippa räntan.'),
('FÖRSÄKRINGAR','Genom att använda ett bra kreditkort får du försäkringar på allt som du köper med ditt kreditkort. Direkt när du köper en resa med ditt kreditkort så ingår försäkringar som förenad ankomst och försenat bagage. Det är inte bara på resor som du får utökade försäkringar med ditt kreditkort, utan även på varor.'),
('PRISVÄRT','De flesta kreditkort kostar ingenting årsvis och har väldigt bra poängsystem som gör att du tjänar poäng på alla dina inköp. På så vis tjänar du pengar med ditt kreditkort, samtidigt som du får bra försäkringar och är skyddad.'),
('BEDRÄGERISKYDD','Ett bra kreditkort har ett bra bedrägeriskydd online. Vad detta innebär är att det inte går att handla utan att legitimera dig online. Skulle någon försöka använda dina uppgifter får du reda på detta och kan direkt avbryta köpet och kontakta din kortutgivare.')]
cats=[('/bra-kreditkort-med-bonus/','Kreditkort med bonus'),('/kreditkort-utan-avgift/','Kreditkort utan avgift'),('/basta-kreditkortet-pa-resan/','Kreditkort till resan'),('/basta-bensinkorten/','Kreditkort till bensin'),('/kreditkort-student-basta/','Kreditkort till student'),('/kreditkort-med-cashback/','Kreditkort med cashback')]
why=(
'<h2>Därför ska du använda Brakreditkort.se</h2>'
'<p class="lede">Hos oss på Brakreditkort.se hittar du all information som du behöver för att kunna välja det bästa kreditkortet för dig och dina inköp - vår vision är att erbjuda dig de <a href="https://kreditkortguiden.se/" target="_blank" rel="noopener">högst rankade kreditkorten</a> i Sverige just nu.</p>'
'<p>Vi är en helt oberoende och opartisk webbplats som rankar, listar och jämför de bästa kreditkorten för att du som användare ska kunna ta ett så säkert val som möjligt och hitta det kreditkortet som är bäst för just dig. Vi har själva varit i kreditkorts-djungeln och vill med våra erfarenheter, helt opartiskt, göra det så smidigt och enkelt som möjligt för dig att kunna fatta ett beslut om vilket kreditkort som är bäst för dig och din plånbok.</p>'
'<div class="feat">'
'<div><h3>Överskådlighet</h3><p>Med <strong>Brakreditkort.se</strong> är vår tanke att på ett väldigt <strong>överskådligt</strong> sätt helt opartiskt visa upp vilka kreditkort som finns på marknaden, vad det är för skillnad på dessa och vilka för- och nackdelar det finns med de olika kreditkorten när det kommer till bonusar, krediter, årsavgifter och räntor.</p><p>Med <strong>tydliga</strong> och <strong>överskådliga</strong> listor och recensioner vill vi hjälpa dig att hitta det kreditkortet som är bäst för dig.</p></div>'
'<div><h3>Klarhet</h3><p><strong>Brakreditkort.se</strong> bringar klarhet i vad ett bra kreditkort egentligen är och varför du bör ha ett bra kreditkort. Vi har själva varit där, när man inte riktigt förstår varför man bör ha ett riktigt bra kreditkort.</p><p>Med hjälp av våra artiklar, listor och recensioner av de olika aktörerna bland kreditkort så kommer vi bringa klarhet i varför du inte bara bör, utan ska ha ett bra kreditkort.</p></div>'
'<div><h3>Praktiskt</h3><p>Vi som driver <strong>Brakreditkort.se</strong> har som mål att du ska hitta det kreditkortet som är mest <strong>praktiskt</strong> för dig att ha i plånboken.</p><p>Vi hjälper dig att hitta det kreditkort som är mest <strong>praktiskt</strong> och bäst för dig och din livsstil!</p></div>'
'</div>'
'<h3>Vilket kort passar dig?</h3>'
'<ul class="pick">'
'<li><strong>Reser du mycket?</strong> Då ska du ha ett bra kreditkort som ger dig mest poäng per flugen mil och som ger dig en trygg och bra reseförsäkring.</li>'
'<li><strong>Handlar du mycket mat i samma butik?</strong> Då ska du självklart ha det bästa kreditkortet där du får mest poäng per handlad krona.</li>'
'<li><strong>Använder du varje månad stora summor pengar?</strong> Då ska du satsa på ett kreditkort där du kan få en stor kredit räntefritt.</li>'
'</ul>'
'<div class="ctabox"><div><h3>Fortfarande inte säker på vad ett bra kreditkort är?</h3><p>Ingen fara! Vi har skapat guiden "Kreditkortsguiden" som helt utifrån dig och vad du fyller i genererar fram det bästa kreditkortet för just dig. På så vis får du ett oberoende svar om vilket kreditkort som passar dig bäst.</p><p><strong>Jämför kreditkort med Kreditkortsguiden:</strong> genom kreditkortsguiden kan du jämföra flera bra kreditkort och hitta det bästa kortet för dig. Du jämför smidigt korten och ansöker sedan direkt hos kortleverantörens hemsida.</p></div><button type="button" class="btn btn-alt" data-open="guide">Till Kreditkortsguiden</button></div>'
)
home=(hero('Bästa kreditkortet 2026 – jämför och hitta rätt kort','Så hittar du det bästa kreditkortet: jämför effektiv ränta, årsavgift, räntefria dagar, valutapåslag och bonus')
 +sec('Bästa kreditkortet 2026 - Bank Norwegian',cards_html(['norwegian-kreditkort'])+'<p class="c"><a class="btn btn-out" href="#topplista">Visa topplistan</a></p>','best')
 +'<section class="sec"><div class="wrap two"><div><h2>Alla bra kreditkort för 2026 på Brakreditkort.se</h2><p>Välkommen till <strong>Brakreditkort</strong>! Den här sidan skapade vi för att vi själva gick vilse i kreditkort-djungeln och sökte hjälp med att hitta ett <strong>bra kreditkort</strong> för våra behov. Så därför har vi här samlat allt vi lärt oss om kreditkort med recensioner av alla bra kreditkort, tillsammans med senaste informationen och nyheterna om kreditkort. Så innan du bestämmer dig för ett kreditkort se till att läsa vår recension och se till att <strong>hitta det bästa kreditkortet för dig.</strong></p><p>Vi på Brakreditkort har tagit fram Kreditkortsguiden där du fyller i dina uppgifter och får ett kort föreslaget. Testa den genom att klicka på Kreditkortsguiden.</p>'+GL+'</div>'
 '<div><img src="%s" alt="Brakreditkort illustration" loading="lazy"></div></div></section>'%img('/wp-content/uploads/2019/05/brakreditkort-illustration-1024x768.png')
 +'<section class="sec grey" id="topplista"><div class="wrap"><h2>Bra kreditkort just nu - jämför kreditkort med oss</h2>'+cards_html(['norwegian-kreditkort','coop-kreditkort','marginalen-traveller'])
 +'<div class="cats">%s</div>'%''.join('<a href="%s">%s</a>'%(u,t) for u,t in cats)+nya_sambla.BOX+'</div></section>'
 +'<section class="sec dark"><div class="wrap"><h2 class="c">Med ett bra kreditkort kan du spara tusenlappar</h2><p class="c big">Här är topp 6 anledningar varför du borde skaffa ett bra kreditkort idag</p><div class="reasons">%s</div></div></section>'%''.join('<div><h3>%s</h3><p>%s</p></div>'%r for r in reasons)
 +sec('Så väljer du det bästa kreditkortet','<ul class="check pickl"><li><strong>Betalar du fakturan i sin helhet?</strong> Då spelar räntan mindre roll. Titta istället på årsavgift, bonus och räntefria dagar.</li><li><strong>Delbetalar du ibland?</strong> Då är den effektiva räntan viktigast. Se <a href="/kreditkort-med-lag-ranta/">kreditkort med låg ränta</a>.</li><li><strong>Reser du?</strong> Kolla valutapåslag, uttagsavgift och försäkringar, se <a href="/kreditkort-utan-valutapaslag/">utan valutapåslag</a> och <a href="/basta-kreditkortet-pa-resan/">resan</a>.</li><li><strong>Vill du ha bonus eller cashback?</strong> Räkna ut vad den är värd mot årsavgiften, se <a href="/bra-kreditkort-med-bonus/">bonus</a> och <a href="/kreditkort-med-cashback/">cashback</a>.</li></ul>')
 +sec('Recensioner och guider','<div class="cats">%s</div>'%''.join('<a href="%s">%s</a>'%(u,t if u in [g[0] for g in GUIDER] else t+" kreditkort") for u,t in RECS+GUIDER),'grey')
 +sec('3 bästa kreditkorten för 2026','<p class="c">Det kan vara svårt att själv veta vad som är ett bra kreditkort. Här har vi tagit fram de 3 kreditkort som vi anser är de bästa kreditkorten för 2026. Självklart beror detta på vad du är ute efter. Det dessa 3 kreditkorten har gemensamt som är bra är att de alla är utan årsavgift.</p>'+cards_html(['norwegian-kreditkort','coop-kreditkort','marginalen-traveller']))
 +'<section class="sec"><div class="wrap content">%s</div></section>'%why+NOTICE
 +faq_html(faq_for('/')).replace('<section class="faq">','<section class="faq wrap">')
 +sec('Bra kreditkortstips!','<div class="pgrid">%s</div>'%''.join(post_card(p) for p in [q for q in POSTS if q['path'] in('/vad-ar-kreditkort/','/apple-card-sverige-nar-kommer-det/','/skaffa-kreditkort-sa-gor-du/')]))
 +sec('Senaste nyheterna','<div class="pgrid">%s</div>'%''.join(post_card(p) for p in POSTS[:6])))
page('/','Bästa kreditkortet 2026 – jämför kreditkort | Brakreditkort.se','Vilket är det bästa kreditkortet 2026? Jämför ränta, årsavgift, bonus, valutapåslag och räntefria dagar, och läs våra recensioner av kreditkorten.',home,schema={"@context":"https://schema.org","@type":"WebSite","name":"Brakreditkort.se","url":DOM})
# 404
page('/404.html','Sidan hittades inte | Brakreditkort.se','',hero('Sidan hittades inte')+'<div class="wrap content"><p>Sidan finns inte längre. Gå till <a href="/">startsidan</a> eller <a href="/kort/">alla kreditkort</a>.</p></div>',noindex=True)
os.rename(OUT+'/404.html/index.html',OUT+'/404x') if os.path.isdir(OUT+'/404.html') else None
if os.path.isdir(OUT+'/404.html'): shutil.move(OUT+'/404x',OUT+'/404tmp.html'); shutil.rmtree(OUT+'/404.html'); os.rename(OUT+'/404tmp.html',OUT+'/404.html')

# ---------- /till/ omdirigeringar ----------
ht=['ErrorDocument 404 /404.html','Options -Indexes','RewriteEngine On',
    'RewriteCond %{HTTP_HOST} ^www\\.(.+)$ [NC]','RewriteRule ^ https://%1%{REQUEST_URI} [L,R=301]',
    'RewriteCond %{HTTPS} !=on','RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]','',
    '# gamla WordPress-adresser','Redirect 301 /sitemap_index.xml /sitemap.xml','Redirect 301 /wp-sitemap.xml /sitemap.xml','Redirect 301 /post-sitemap.xml /sitemap.xml','Redirect 301 /page-sitemap.xml /sitemap.xml','Redirect 301 /feed /nyheter/','']
for r in rd('extra.csv'):
    if r['aktiv']=='ja' and r['url']: ht.append('Redirect %s %s %s'%(r['kod'],r['path'],r['url']))
for s,d in LINKS.items():
    if d['aktiv']!='ja' or not d['url']: continue
    u=d['url'].replace('http://','https://') if 'revolut.ngih' in d['url'] else d['url']
    ht.append('Redirect 302 /till/%s %s'%(s,u))
    write('/till/%s/'%s,'<!DOCTYPE html><html lang="sv"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta http-equiv="refresh" content="0;url=%s"><title>Vidarebefordrar…</title></head><body><p>Du skickas vidare. <a href="%s" rel="sponsored nofollow">Klicka här om inget händer</a>.</p></body></html>'%(esc(u),esc(u)))
open(OUT+'/.htaccess','w').write('\n'.join(ht)+'\n')
write('/till/','<!DOCTYPE html><html lang="sv"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=/"></head><body></body></html>')
# ---------- sitemap, robots ----------
urls=['/']+[p['path'] for p in PAGES if p['path'] not in SKIP and '?' not in p['path']]+['/nyheter/','/om-oss/']+[p['path'] for p in POSTS]
sm='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>'%''.join('<url><loc>%s%s</loc></url>'%(DOM,u) for u in sorted(set(urls)))
open(OUT+'/sitemap.xml','w').write(sm)
open(OUT+'/robots.txt','w').write('User-agent: *\nDisallow: /till/\nSitemap: %s/sitemap.xml\n'%DOM)
for _f in ('favicon.svg','favicon.ico','favicon-32.png','apple-touch-icon.png'):
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets',_f),OUT+'/'+_f)
# ---------- css/js ----------
os.makedirs(OUT+'/css',exist_ok=True); os.makedirs(OUT+'/js',exist_ok=True)
A=os.path.dirname(os.path.abspath(__file__))+'/assets/'
shutil.copy(A+'style.css',OUT+'/css/style.css'); shutil.copy(A+'main.js',OUT+'/js/main.js')
miss=[u for u in sorted(used_imgs) if not os.path.exists(OUT+unquote(u))]
print('sidor',len(PAGES),'inlagg',len(POSTS),'kort',len(CARDS),'lankar',len(LINKS),'saknade bilder',len(miss))
