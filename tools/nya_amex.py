# Amex-sida. Uppgifter hämtade från American Express egna svenska webbplats 2026-12-23.
import html
from nya_sidor import facts,srcs,rel,esc,amexbox
CH='23 december 2026'
def lite(): return '<p class="small">Länkarna till övriga Amex-kort går till American Express egen webbplats. Endast SAS Amex Premium har en inbjudningslänk från Brakreditkort.se.</p>'
AX='https://www.americanexpress.com/se/kreditkort/'
rows=lambda L:'<table class="facts"><thead><tr><th>Kort</th><th>Medlemsavgift</th><th>Poäng och förmåner</th></tr></thead><tbody>%s</tbody></table>'%''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>'%r for r in L)
body=('<p class="lede">American Express (Amex) har flera kort i Sverige, från ett enkelt cashbackkort för vardagen till dyra premiumkort för resenärer. Här är en översikt över de vanligaste korten, vad de kostar och vem de passar.</p>'
 '<p class="small">Uppgifterna är hämtade från American Express svenska webbplats och kontrollerades %s.</p>'%CH
 +'<h2>Amex-korten i korthet</h2>'
 +rows([
 ('Blue Cashback','35 kr/månad (420 kr/år)','1,25 % cashback på alla köp, kompletterande reseförsäkring'),
 ('SAS Amex Classic','30 kr/månad (360 kr/år)','EuroBonus-poäng på dina köp'),
 ('SAS Amex Premium','150 kr/månad (1 800 kr/år)','15 EuroBonus Bonuspoäng per 100 kr, en 2-för-1-resa per år, reseförsäkring för hela familjen'),
 ('Gold Card','175 kr/månad (2 100 kr/år)','Amex-poäng (Membership Rewards), metallkort'),
 ('SAS Amex Elite','575 kr/månad (6 900 kr/år)','20 EuroBonus Bonuspoäng per 100 kr, två 2-för-1-resor per år, uppgraderingar och reseförsäkring'),
 ('Platinum Card','750 kr/månad (9 000 kr/år)','Amex-poäng, tillgång till över 1 550 flygplatslounger, Fast Track, Dining by Amex sex gånger per år, extra omfattande reseförsäkring'),
 ('Platinum Points Plus','850 kr/månad (10 200 kr/år)','Poäng värda till exempel 17 EuroBonus Bonuspoäng eller 24 Avios per 100 kr, tillgång till över 1 550 lounger')])
 +'<p class="small">Årsbeloppen är månadsavgiften gånger tolv. Amex har även Green Card och Gold Rewards Card, men vi går inte in på dem här.</p>'
 +'<h2>Vilket Amex-kort passar dig?</h2>'
 '<h3>Du handlar mest i Sverige och vill ha enkelt värde: Blue Cashback</h3>'
 '<p>Kortet ger 1,25 % cashback på alla köp. Eftersom avgiften är 420 kr per år behöver du handla för 33 600 kr per år (420 / 0,0125) för att cashbacken ska täcka avgiften. Allt över det är en vinst.</p>'
 '<h3>Du flyger med SAS: SAS Amex Classic, Premium eller Elite</h3>'
 '<p>SAS-korten ger EuroBonus-poäng på varje köp, och ju dyrare kort, desto fler poäng per 100 kr och fler förmåner. Premium har en 2-för-1-resa per år och Elite två. Räkna på hur många poäng du faktiskt skulle tjäna på ett år och vad de är värda för dig. Läs mer i vår guide om <a href="/sas-eurobonus-kreditkort/">SAS EuroBonus kreditkort</a>.</p>'
 +amexbox()+
 '<h3>Du reser mycket och vill ha lounge: Platinum</h3>'
 '<p>Platinum Card kostar 9 000 kr per år, men ger tillgång till över 1 550 flygplatslounger, Fast Track och en omfattande reseförsäkring för hela familjen. Det lönar sig bara om du verkligen använder förmånerna. Jämför med <a href="/kreditkort-med-lounge-access/">andra kort med lounge access</a>.</p>'
 '<h3>Du vill samla flexibla poäng: Gold Card</h3>'
 '<p>Gold Card är ett mellanläge med Amex-poäng och en avgift på 2 100 kr per år. Läs villkoren hos American Express för att se vilka förmåner som ingår i dag.</p>'
 '<h2>Ränta och kostnader</h2>'
 '<p>American Express anger en nominell kreditränta på 17,99 % på de kort där de visar ett exempel. Den effektiva räntan beror på hur mycket du använder och hur länge. American Express exempel är 22,43 % för SAS Amex Premium (130 000 kr i 12 månader), 27,10 % för SAS Amex Elite (170 000 kr), 31,04 % för Platinum (145 000 kr) och 32,16 % för Platinum Points Plus (150 000 kr). Du kan betala utan ränta i upp till 55 dagar om du betalar hela fakturan i tid. Läs mer om <a href="/kreditkorts-rantor/">hur kreditkortsräntor fungerar</a>.</p>'
 '<h2>Bra att veta innan du ansöker</h2>'
 '<ul class="check"><li>American Express gör en kreditupplysning när du ansöker, och den kan påverka dina möjligheter att få andra krediter.</li><li>Amex accepteras inte överallt. Kontrollera att butikerna du använder tar emot kortet, och ha gärna ett reservkort från Visa eller Mastercard. Se <a href="/ha-alltid-ett-reservkort-med-dig/">varför du alltid bör ha ett reservkort</a>.</li><li>Avgifter, poäng och förmåner ändras. Kontrollera alltid aktuella villkor hos American Express innan du ansöker.</li></ul>'
 +lite()+rel([('/sas-eurobonus-kreditkort/','SAS EuroBonus kreditkort'),('/kreditkort-med-lounge-access/','Kreditkort med lounge access'),('/basta-kreditkortet-pa-resan/','Bästa kreditkortet på resan'),('/kreditkort-med-cashback/','Kreditkort med cashback')])
 +srcs([(AX+'alla-kort/','American Express – Alla kort'),(AX+'blue-cashback/','American Express – Blue Cashback'),(AX+'gold-card/','American Express – Gold Card'),(AX+'platinum-card/','American Express – Platinum Card'),('https://www.americanexpress.com/content/dam/amex/se/documents/medlemsvillkor/kreditkort.pdf','American Express – Allmänna villkor kreditkort')]))
NEW=[{'typ':'page','path':'/amex-kort/','title':'Amex-kort: vilket American Express-kort ska du välja?','mtitle':'Amex-kort 2026 – vilket American Express-kort ska du välja? | Brakreditkort.se','mdesc':'Jämför Amex-korten i Sverige: Blue Cashback, SAS Amex, Gold och Platinum. Medlemsavgift, poäng och vem som passar vilket kort.','date':'2026-12-23','thumb':'','body':body}]
