# Sambla-sidan och jämförelserutan. Uppgifter från sambla.se/kreditkort, kontrollerade 21 december 2026.
import html
from nya_sidor import facts, rel
CHECKED='21 december 2026'
L='/till/sambla'
AFF='rel="sponsored nofollow noopener" target="_blank"'
BOX=('<section class="sambla-box"><h2>Vill du jämföra flera kreditkort på en gång?</h2>'
 '<p>Hos Sambla fyller du i en ansökan och får erbjudanden från flera kortutgivare. Du jämför avgift, effektiv ränta och kreditlimit och väljer själv, eller tackar nej till alla. Ansökan leder till en kreditupplysning. '
 '<a href="/jamfor-kreditkort/">Så fungerar det</a></p>'
 '<p><a class="btn" href="%s" %s>Jämför kreditkort hos Sambla</a></p>'
 '<p class="small">Annonslänk: Brakreditkort.se får ersättning om du ansöker via länken.</p></section>')%(L,AFF)
BOXPATHS={'/kort/','/kreditkort-utan-avgift/','/bra-kreditkort-med-bonus/','/kreditkort-med-lag-ranta/','/kreditkort-med-cashback/','/kreditkort-utan-valutapaslag/'}
body=('<p class="lede">Sambla är en tjänst där du skickar in en ansökan och får förslag på de kreditkort du kan bli godkänd för. Det sparar tid om du vill jämföra flera utgivare utan att ansöka hos var och en.</p>'
 '<p><a class="btn" href="%s" %s>Jämför kreditkort hos Sambla</a></p>'%(L,AFF)
 +'<p class="small">Annonslänk: Brakreditkort.se får ersättning om du ansöker via länken. Det påverkar inte vad korten kostar för dig.</p>'
 +'<h2>Så fungerar det</h2><ol><li>Du fyller i inkomst, boende och utgifter i Samblas formulär.</li><li>Du bekräftar ansökan med BankID. Sambla skickar den vidare till kortutgivarna.</li><li>Du jämför de erbjudanden som kommer tillbaka (årsavgift, effektiv ränta och kreditlimit) och väljer ett kort, eller tackar nej till alla.</li><li>Du skriver på hos den utgivare du valt. Den gör sin slutgiltiga kreditprövning och skickar kortet.</li></ol>'
 +'<div class="kostar"><strong>Viktigt att veta:</strong> en ansökan leder till en kreditupplysning som andra långivare kan se en tid framöver. Utgivarens kreditprövning är det slutliga beslutet, så du vet inte i förväg vilka kort du blir godkänd för. Att låna kostar pengar.</div>'
 +'<h2>Vilka kort ingår?</h2><p>Enligt Samblas sida ingår i dag dessa kort. Vilka du får erbjudande om beror på din ansökan, och utbudet kan ändras.</p>'
 +facts([('Resurs','Classic, Gold och Woman'),('Collector','Purple och Black'),('Bank Norwegian','Kreditkort'),('re:member','flex')])
 +'<h2>Villkor och kostnader enligt Sambla</h2>'
 +facts([('Ålder','Minst 18 år, vissa utgivare kräver 20 år'),('Krav','Folkbokförd i Sverige, svenskt personnummer och BankID'),('Inkomst','Regelbunden inkomst, vissa utgivare har en lägsta årsinkomst'),('Betalningsanmärkningar','Du får inte ha några'),('Årsavgift','0–295 kr'),('Effektiv ränta','Cirka 12,6–31,12 %'),('Räntefria dagar','45–60'),('Kreditlimit','50 000–150 000 kr'),('Valutapåslag','0–2 %')])
 +'<p>Bank Norwegian, re:member och Resurs har rörlig ränta, och utgivaren sätter limit och ränta efter sin bedömning. Samblas representativa exempel: 20 000 kr i kredit, 18,41 % nominell ränta, 160 kr i årsavgift och 12 månaders löptid ger 21,9 % effektiv ränta och 22 210 kr att betala tillbaka. Faktiska villkor varierar.</p>'
 +'<h2>Passar det dig?</h2><p>Tjänsten passar dig som vill se flera erbjudanden på en gång. Vill du i stället läsa om ett särskilt kort först, finns våra recensioner och jämförelser nedan. Har du betalningsanmärkningar fungerar inte Samblas tjänst, läs då <a href="/kreditkort-med-betalningsanmarkning/">kreditkort med betalningsanmärkning</a>.</p>'
 +rel([('/kort/','Alla kreditkort'),('/kreditkorts-rantor/','Så fungerar kreditkortsräntor'),('/kreditkort-med-lag-ranta/','Kreditkort med låg ränta')])
 +'<div class="srcbox"><h2>Källor och uppdatering</h2><p>Uppgifterna är hämtade från <a href="https://www.sambla.se/kreditkort/" rel="nofollow noopener" target="_blank">Samblas kreditkortssida</a> och kontrollerades %s. Villkor ändras, kontrollera alltid aktuella uppgifter hos Sambla och kortutgivaren innan du ansöker.</p></div>'%CHECKED)
NEW=[{'typ':'page','path':'/jamfor-kreditkort/','title':'Jämför kreditkort och ansök hos flera – så fungerar Sambla','mtitle':'Jämför kreditkort och få erbjudanden från flera utgivare | Brakreditkort.se','mdesc':'Så fungerar Sambla: en ansökan, flera kreditkortserbjudanden. Vilka kort som ingår, vad det kostar och vad kreditupplysningen betyder.','date':'2026-12-21','thumb':'','body':body}]
