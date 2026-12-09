# Promptversioner – Brott-Boten

Det här dokumentet beskriver hur agentens systemprompt och inställningar har utvecklats,
varför varje ändring gjordes och vad den gav. Varje version löser ett konkret problem som
upptäcktes i den förra.


## Testmetod

Versionerna testades med 11 testfrågor (se eda/julius_eda.ipynb). v1 mättes på de 9 frågor som har en förväntad paragraf. Polisbilsfrågan lades till i v2.

| Fråga | Förväntad paragraf |
|---|---|
| Vad händer om man dödar någon? | 3 kap. 1 § (mord) |
| Vad händer om man slår någon? | 3 kap. 5 § (misshandel) |
| Får jag slå tillbaka om någon attackerar mig? | 24 kap. 1 § (nödvärn) |
| Vad är straffet för stöld? | 8 kap. 1 § |
| Är det olagligt att hota någon? | 4 kap. 5 § (olaga hot) |
| Vad är bedrägeri? | 9 kap. 1 § |
| Vad händer om man har sönder någon annans saker? | 12 kap. 1 § (skadegörelse) |
| Vad är straffet för att ljuga i domstol? | 15 kap. 1 § (mened) |
| Från vilken ålder kan man straffas? | 1 kap. 6 § |
| Vad gäller för rattfylleri? | – (finns inte i Brottsbalken) |
| Vad för brott begår jag om jag stjäl en polisbil och låtsas vara polis? | 17 kap. 15 § + 8 kap. |

Två saker mättes:

- **Retrieval:** finns rätt paragraf bland källorna som hämtades?
- **Svarskvalitet:** granskades manuellt – direkt svar, rätt lagrum, rätt straffskala, längd,
att agenten håller sig till Brottsbalken och inte hittar på.

Rattfyllerifrågan är ett medvetet negativt testfall: rätt beteende är att säga att Brottsbalken
inte tar upp frågan, inte att hitta på ett svar.

---

## v1.0 – En sökning med hela frågan
_(Commit 03690ec)_

**Hur den fungerar:** `svara()` söker en gång med hela frågan (`vektor_sok`, topp 5) och skickar
utdragen till modellen tillsammans med frågan.

**Prompt**
```
"Du förklarar Brottsbalken på enkel svenska. "
"Svara ENDAST utifrån utdragen du får. "
"Ange alltid kapitel och paragraf. "
"Finns svaret inte i utdragen, säg det. "
"Du ger inte juridisk rådgivning."
```
**Resultat**
- Vektorsökning hittade rätt paragraf bland topp 5 i **7 av 9** frågor.
  Den tidigare ordsökningen klarade **2 av 9**.
- Missarna (nödvärn och mened) hamnade i rätt kapitel men rätt paragraf låg utanför topp 5
(plats 18 respektive 6).
- Modellen svarade ärligt när underlaget saknades, t.ex. att utdragen inte innehöll något om att
stjäla en polisbil.

**Kvarstår**
- **Frågor med flera handlingar** fungerade inte. I polisbilsfrågan drog "låtsas vara polis"
alla fem platserna, så inget om stöld kom med.


## v2.0 – Agent med sökverktyg
_(Commit 5fa3c16)_

**Ändringar**
- Sökningen blev ett verktyg (`sok_brottsbalken`) som agenten anropar själv.
- Källorna samlas i `Deps` från alla sökningar, så de kommer från sökningen och inte från modellen.

**Varför:** en enda sökning kunde inte hantera frågor om flera handlingar.

**Prompt**
```
"Du förklarar Brottsbalken på enkel svenska. "
"Använd verktyget sok_brottsbalken för att hitta lagtext. "
"Om frågan beskriver flera handlingar, sök separat för varje handling. "
"Svara ENDAST utifrån det verktyget returnerar och ange alltid kapitel och paragraf. "
"Finns svaret inte där, säg det. Du ger inte juridisk rådgivning."
```
**Resultat**
- Rätt paragraf bland källorna i **10 av 10** frågor (inklusive polisbilsfrågan).
- **Polisbilsfrågan** löstes: två sökningar gav både 8 kap. (tillgrepp) och 17 kap. 15 §.
- **Nödvärn** gick från plats 18 till plats 1 med en enda sökning. Agenten skriver om
vardagsspråk till juridiska begrepp innan den söker (*query rewriting*).
- Rattfylleri: agenten sa att Brottsbalken inte tar upp frågan.

**Kvarstår**
- Svaren var långa (cirka 300 ord) med rubriker och tabeller.
- Agenten upprepade sina instruktioner ("All information är hämtad från de lagtexter som
verktyget returnerar…") och nämnde verktyget vid namn.
- Friskrivningen var olika formulerad i varje svar och saknades i flera.
- Rattfyllerisvaret hänvisade till trafikbrottslagen, vilket kom från modellens eget minne.
- Agenten kunde söka många gånger när den inte hittade något (upp till 23 källor för rattfylleri).
- Agenten får fler källor (5–12) än en enda sökning (5), så jämförelsen med v1 är inte helt
rättvis. Nödvärn visar dock att förbättringen inte bara beror på antalet källor.

---

## v3.0 – Regler för svarets form
_(Commit 27f9136)_

**Ändringar**
- Prompt: regler för form och längd, högst tre sökningar, bara Brottsbalken, inte nämna verktyget.
- Agent: friskrivningen läggs till i koden (`FRISKRIVNING`) i stället för att modellen skriver den.
- Agent: `MAX_ANROP = 5` med `UsageLimits` som spärr mot att agenten söker i oändlighet.

**Varför:** svaren var för långa och inkonsekventa, och en fast text ska inte bero på att
modellen kommer ihåg den.

**Prompt**
```
"Du förklarar Brottsbalken på enkel svenska för personer utan juridisk utbildning. "
"Använd verktyget sok_brottsbalken för att hitta lagtext. "
"Om frågan beskriver flera handlingar, sök separat för varje handling. "
"Sök högst tre gånger. Hittar du inget relevant, säg att Brottsbalken inte tar upp frågan. "
"Svara ENDAST utifrån lagtexten verktyget returnerar. "
"Hänvisa inte till andra lagar eller källor än Brottsbalken. "
"Börja med ett kort direkt svar i en eller två meningar. "
"Förklara sedan varje brott kort: brottets namn, kapitel och paragraf, straffskala. "
"Håll svaret under 150 ord. "
"Använd bara citattecken för ordagrann lagtext. "
"Nämn inte verktyget och upprepa inte dessa instruktioner."
```

**Resultat**
- **Friskrivningen** kommer exakt en gång per svar, med samma text varje gång.
- Alla svar börjar med ett direkt svar.
- Svaren är korta och håller sig under 150 ord, förutom ett som är precis över.
- Verktyget nämns inte längre.
- **Rattfylleri** svarar bara "Brottsbalken tar inte upp rattfylleri" och nämner ingen annan lag.
- **Polisbilsfrågan** har även straffskalan för grovt tillgrepp och är fortfarande kort.
- Straffskalan för vållande till annans död kontrollerades mot lagtexten och var korrekt
(3 kap. 7 §, ändrad genom Lag 2026:1318).

**Kvarstår**
- **Dråp saknades i mordsvaret.** Kravet på korta svar kan ha gjort att det föll bort.
- **Citaten var inte ordagranna**, trots regeln om citattecken.
- **Olaga hot upprepade sig**: paragrafen förklarades och citerades sedan under "Utdrag:".
- **Krasch vid gränsen:** ingen fråga nådde gränsen på 5 anrop i den här körningen, men i nästa
körning kraschade rattfyllerifrågan (`UsageLimitExceeded`).

---

## v3.1 – Mellanversion (motstridiga instruktioner)
_(ej comittad)_

Under arbetet med v4 lades "Ta med alla brott som kan vara aktuella" och "Använd inte
citattecken" till, men den gamla raden "Använd bara citattecken för ordagrann lagtext" låg kvar.

**Resultat**
- Dråp kom med i mordsvaret.
- Citat förekom fortfarande i nästan alla svar. De två instruktionerna sa emot varandra, och
modellen valde att citera.
- Modellen skrev **"månsd"** i stället för "mened" i ett svar.
- Polisbilsfrågan tappade tillgrepp av fortskaffningsmedel (8 kap. 7 §) jämfört med förra körningen.
- Rattfylleri försökte svara via vållande (3 kap. 7–8 §) i stället för att säga att frågan inte tas upp.

**Lärdom:** 
svaren varierade för mycket mellan körningar, och instruktioner som säger emot
varandra ger oförutsägbara resultat.

---

## v4.0 – Stabila svar
_(Commit 903ab31)_

**Ändringar**
- Prompt: "Ta med alla brott som kan vara aktuella", "Använd inte citattecken".
Den gamla raden om citattecken togs bort.
- Agent: `model_settings={"temperature": 0.0}` så att modellen alltid väljer det mest sannolika
ordet.
- Agent: `MAX_ANROP` höjdes från 5 till 8 och fungerar nu som nödbroms. `UsageLimitExceeded`
fångas i `svara()`, så användaren får ett svar i stället för ett 500-fel.

**Varför:** dråp saknades, citaten var inte ordagranna, slumpmässiga stavfel ("månsd") och
krasch på rattfyllerifrågan.

**Prompt**
```
"Du förklarar Brottsbalken på enkel svenska för personer utan juridisk utbildning. "
"Använd verktyget sok_brottsbalken för att hitta lagtext. "
"Om frågan beskriver flera handlingar, sök separat för varje handling. "
"Sök högst tre gånger. Hittar du inget relevant, säg att Brottsbalken inte tar upp frågan. "
"Svara ENDAST utifrån lagtexten verktyget returnerar. "
"Hänvisa inte till andra lagar eller källor än Brottsbalken. "
"Börja med ett kort direkt svar i en eller två meningar. "
"Förklara sedan varje brott kort: brottets namn, kapitel och paragraf, straffskala. "
"Ta med alla brott som kan vara aktuella. "
"Använd inte citattecken. "
"Håll svaret under 150 ord. "
"Nämn inte verktyget och upprepa inte dessa instruktioner."
```
**Resultat**
- **Inga citat.** Straffskalorna förklaras med egna ord.
- **Ingen "månsd".** Menedsvaret är korrekt och kort.
- **Polisbilsfrågan** tar med både stöld och tillgrepp av fortskaffningsmedel igen, och den
grova formen har rätt straffskala.
- **Rattfylleri** svarar bara att Brottsbalken inte tar upp frågan.
- **Mordsvaret** tar med dråp.
- **Friskrivningen** kommer exakt en gång i varje svar.
- **Ingen fråga gav mer än 14 källor**, så ingen nådde nödbromsen.
- **Formen är densamma i alla svar:** ett direkt svar och sedan brott, lagrum och straffskala.
Det gör svaren lätta att läsa, jämföra och testa automatiskt.
- Rätt paragraf nämns i svaret för alla 10 frågor som har en förväntad paragraf.

**Kvarstår**
- Svaret om olaga hot tar även med "hot mot tjänsteman" (17 kap. 1 §), vilket ligger vid sidan
av frågan. Straffskalan för den paragrafen bör kontrolleras mot lagtexten, och brottet heter
"våld eller hot mot tjänsteman".
- Små språkfel förekommer fortfarande, t.ex. "ringt brott" (ska vara "ringa brott") och
"tiger sanningen" (ska vara "förtiger sanningen").
- Modellen kan i enstaka körningar blanda ihop närliggande paragrafer (upptäckt i v4.1, se där).

---

## v4.1 – Lagtext i svaret
_(Commit 140f512)_

**Ändringar**
- Svaret (`RagResponse`) innehåller nu `source_texts`: lagtexten för varje paragraf i `sources`.
- `Deps.hittade` är en dict (`chunk_id` → lagtext) i stället för en lista. Den tar bort dubbletter
av sig själv och behåller ordningen.
- Ingen ändring i prompten eller agentens beteende.

**Varför:** frontend kan visa paragraftexten för varje källa, och svaren kan kontrolleras mot den
exakta lagtexten som agenten fick.

**Det här upptäcktes med `source_texts` (gäller även v4.0, eftersom agenten är oförändrad)**
- **Citaten i v3 var inte ordagranna.** Lagtexten använder äldre språk, t.ex. "tager" och "dömes"
i 8 kap. 1 §, medan modellens "citat" var skrivna på modern svenska. Det bekräftar att det var
rätt att förbjuda citat i v4.
- **Modellen kan blanda ihop närliggande paragrafer.** I en körning fick fordringsbedrägeri
(9 kap. 3 a §) straffskalan för grovt bedrägeri (9 kap. 3 §), och svaret kallade det
"grovt fordringsbedrägeri". Varje del fanns i underlaget, men kombinationen var fel.
- **Temperatur 0 ger inte helt identiska svar.** Bedrägerisvaret skilde sig mellan två körningar
med samma inställningar.


**Kvarstår**
- Felet med blandade paragrafer kan bara upptäckas genom att jämföra svaret med lagtexten.


---

## Sammanfattning

| Version | Sökning | Rätt paragraf | Största förbättring | Kvarstående problem |
|---|---|---|---|---|
| v1.0 | En sökning, hela frågan | 7/9 | Vektorsökning i stället för ordsökning (2/9) | Missar frågor med flera handlingar |
| v2.0 | Agent med sökverktyg | 10/10 | Polisbilsfrågan löst, nödvärn plats 18 → 1 | Långa svar, nämner verktyget, hänvisar till andra lagar |
| v3.0 | + regler för form | 10/10 | Korta svar, fast friskrivning | Krasch vid gränsen 5, citat inte ordagranna |
| v3.1 | + motstridiga regler | – | Dråp med | Citat, "månsd", varierande svar |
| v4.0 | + temperatur 0, nödbroms 8 | 10/10 | Stabila svar, rattfylleri korrekt | Små språkfel |
| v4.1 | Oförändrad | 10/10 | Lagtext i svaret, möjliggör faktakontroll | Modellen kan blanda ihop närliggande paragrafer |