# Vacatureverzameling

Elke maand een lijst met relevante vacatures en inhuuropdrachten, om te controleren.
Eén bestand per maand: `JJJJ-MM.md` (bijv. `2026-10.md`).

## Criteria

**Functies** – projectleider / projectmanager (ook technisch projectmanager, procesregisseur)
en technische rollen (engineer, netarchitect, adviseur, toezichthouder).

**Domeinen** – energie (warmtenetten, energietransitie, zon, energie-infrastructuur),
afval & grondstoffen, bouwkunde / civiele techniek.

**Regio** – **Zuid-Holland + Amsterdam** (o.a. Delft, Rotterdam, Den Haag, Rijswijk, Leiden, Gouda, Dordrecht). Niet: Arnhem, Duiven, Almere, Utrecht, Goes, Friesland e.d. Zowel vast als interim/zzp.
Vacatures in Delft krijgen in de lijst een 📍. **Goes** wordt niet opgenomen.

**Stedin: alle vacatures in schaal C09 en C10** (€ 5.208 – 8.501 bij 40 uur) worden gemeld, ongeacht functie of plaats – behalve **Goes** (uitgesloten).
Controle: `python3 vacatures/tools/stedin_schalen.py` (leest werkenbij.stedin.net en leidt de schaal af uit het salaris).

**Freep (interim/zzp):** projectleiding in Zuid-Holland en Amsterdam, vooral infra, openbare ruimte, gebiedsontwikkeling, energie en water. Controle: `python3 vacatures/tools/freep.py` (`breed` voor alle projectleiding).
Voorkeur: veel vrijheid, aan opdrachtgeverszijde, grote eigen verantwoordelijkheid, klein team.

**Zzp-opdrachten bijhouden:** `python3 vacatures/tools/zzp.py` voegt Freep, MiPublic en De Publieke Partner samen in `vacatures/data/zzp-opdrachten.csv` (één rij per opdracht, met week, maand, uren, maximumtarief, sluitingsdatum, platforms en link). Staat ook in het dashboard, sectie 'Zzp- en interimopdrachten per week'.

**Andere zzp-platforms:** MiPublic (`python3 vacatures/tools/mipublic.py`, met sluitingsdatum en tarief), De Publieke Partner (dagelijkse lijst op depubliekepartner.nl/nieuwste-opdrachten, veel detachering). Niet automatisch: overheidzzp.nl (blokkeert; aanvullen via schermafbeeldingen van de gebruiker), Striive en Flexspot (alleen met account/JavaScript). Freelance.nl (civiele techniek): `node vacatures/tools/freelance_nl.mjs` leest de 15 nieuwste opdrachten via een browserweergave; alleen status 'Gepubliceerd' en niet ouder dan 30 dagen tellen mee (zoekresultaten elders tonen vaak gearchiveerde opdrachten). Sluitingsdatum en tarief zijn alleen na inloggen zichtbaar.

**Firan (warmtenetten, Alliander):** vacatures via werkenbij.alliander.com (werkgever = Firan) en melding op www.firan.nl/werken-bij. Controle: `python3 vacatures/tools/firan.py`. Op 18-11-2026: geen openstaande vacatures.

## Favoriet (09-12-2026)

- **Waternet – Projectmanager Rioolgemalen en Complexe Projecten** (vast schaal 12, max € 7.417 + 21% IKB; sluit 13-12-2026; interim alleen detachering via MiPublic max € 130/u) – [waternet.nl](https://www.waternet.nl/werken-bij/vacatures/projectmanager-rioolgemalen-en-complexe-projecten/). Vergelijkbare functies (projectmanager riool/gemalen/complexe projecten bij Waternet of waterschappen) altijd melden; ook als deze vacature opnieuw verschijnt.
- **Waternet – Senior Projectmanager Drinkwaterinstallaties** (inhuur, max € 130/u, 36 u, 2027, alleen detachering; reageren t/m 13-12-2026) – [mipublic.nl](https://mipublic.nl/vacature/senior-projectmanager-drinkwaterinstallaties)
- **Waternet – Technisch Manager IPM Drinkwater** (inhuur, max € 125/u, 36 u, 2027, alleen detachering; reageren t/m 13-12-2026) – [mipublic.nl](https://mipublic.nl/vacature/technisch-manager-ipm-drinkwater)
- **Waternet/AGV – Senior projectleider innovatie aquathermie** (freelance/zzp, max € 135/u, 16–24 u, 2027; gesloten 08-12-2026) – [freep.nl](https://www.freep.nl/opdracht/senior-projectleider-innovatie-aquathermie). Bij heropening of een vergelijkbare aquathermie-/warmteopdracht altijd melden.
- Soortgelijke Waternet-opdrachten (projectmanager/technisch manager drinkwater, riool, aquathermie) altijd melden, met zzp of alleen detachering.

## Doelprofiel (07-12-2026): Projectmanager Realisatie warmtenetten bij een publiek warmtebedrijf

Voorbeeld: [Eindhoven Energie – Projectmanager Realisatie](https://eindhovenenergie.nl/vacatures/projectmanager-realisatie/) (buiten de regio; alleen referentie). Zo'n functie verwacht de gebruiker in de toekomst in de regio Leiden (Warmte Leidse Regio, oprichting Q2 2027; aandeelhouders o.a. NDW en Alliander Warmte/Firan).

- Inhoud: vanaf definitief ontwerp en investeringsbesluit de realisatie van warmtenetten in wijken regisseren; aannemers en leveranciers aansturen (UAV/UAV-gc, meer- en minderwerk), planning/budget/kwaliteit/veiligheid; testen, inbedrijfstelling en overdracht naar beheer; klein team in opbouw, veel vrijheid.
- Eisen: hbo/wo techniek (civiel, werktuigbouw, installatie, bouwkunde); ervaring als projectmanager in ondergrondse infra (warmtenet, gas, drinkwater of vergelijkbaar civiel).
- Voorwaarden: € 70.000 – 90.000 per jaar + 18% persoonlijk budget + 3,7% eindejaarsuitkering, 33 vakantiedagen, ABP, cao NWb, 32–40 uur.
- Signaal in de wekelijkse check: vacatures/opdrachten die hierop lijken (projectmanager/manager realisatie warmtenet bij een publiek warmtebedrijf of gemeente) krijgen voorrang in het bericht.

**Warmte Leidse Regio (warmteleidseregio.nl):** toekomstig publiek warmtebedrijf van zes gemeenten met NDW (EBN) en Firan; oprichting verwacht in 2027. Nog geen vacaturepagina (18-11-2026). Controle: `python3 vacatures/tools/warmteleidseregio.py` meldt vacature-/werken-bij-links of -teksten en nieuwe nieuwsberichten.

**Flextender (gemeentelijke inhuur):** het opdrachtenoverzicht vraagt een login, dus geen script. Wekelijks één WebSearch (allowed_domains app.flextender.nl) naar warmte/warmtebedrijf/kwartiermaker/projectleider in Zuid-Holland; de losse opdracht-pdf's (`app.flextender.nl/nologin/jobtopdf/<nr>`) zijn openbaar en geven eisen, schaal en max. uurtarief. Referentie: Kwartiermaker Warmtebedrijf Zwolle (24309; schaal 12/13, max. € 170/uur, 16–24 u, HBO+, 5 jr warmtenetten + 5 jr overheid).

**Gemeenten Leidse regio (werkenindeleidseregio.nl: Leiden, Leiderdorp, Oegstgeest, Zoeterwoude) en Katwijk:** schaal 11–13, projectleiding. Controle: `python3 vacatures/tools/leidseregio.py` (★ = projectleider/-manager). Katwijk heeft geen eigen bekende vacaturesite; via Binnenlands Bestuur/WebSearch.

**Waterschappen – extra focus (26-11-2026):** Delfland (ca. 30 min vanuit Leiden) actief volgen; schaal 12/13 met projectleiding óf dijkversterking/regionale keringen (ook omgevings-/technisch manager; geen afdelingsmanagers/teamleiders/adviseurs). Inhuur Delfland: mipublic.nl/opdrachtgevers/hoogheemraadschap-van-delfland. Inhuur Rijnland loopt (deels) via het raamcontract met Van Dijk Employment Services: `python3 vacatures/tools/vandijk.py` (keringen/dijkversterking/Rijnland/Delfland). Tarieven staan daar niet bij; werkzoeken.nl blokkeert automatische toegang.

**Dunea (drinkwater Den Haag/Leiden/Zoetermeer, cao Waterbedrijven):** `python3 vacatures/tools/dunea.py` (www.werkbijdunea.nl; schaal, salaris en sluitingsdatum per vacature; ★ = projectleiding/manager in schaal 11–13). FAB 16,51% incl. vakantiegeld en eindejaarsuitkering.

**Waternet (vast én inhuur):** `python3 vacatures/tools/waternet.py` – vaste vacatures van waternet.nl (schaal, sluitdatum) en open inhuuropdrachten via MiPublic (tarief, uren, looptijd, zzp of alleen detachering, reageren t/m). Freep-opdrachten van Waternet komen via `zzp.py`. Reistijd: met vroeg vertrek ca. 30 min (±).

**Firan / Alliander Warmte / NDW:** `firan.py` meldt ook nieuwe nieuwsberichten op firan.nl (lijst in `vacatures/data/firan-nieuws.txt`; ★ bij Leidse regio of warmtebedrijf).

**Gemeente Den Haag / Ingenieursbureau Den Haag (IbDH):** `python3 vacatures/tools/denhaag.py` (werkenvoor.denhaag.nl).

**Haarlemmermeer en Katwijk (via Binnenlands Bestuur):** `python3 vacatures/tools/binnenlandsbestuur.py` (schaal, salaris, sluitdatum; ★ = projectleiding/opdrachtgever).

**Gemeente Zoetermeer:** geen eigen vacaturesite; vacatures via magnet.me. Controle: `python3 vacatures/tools/zoetermeer.py` (projectleiding; ★ = schaal 11–13 of ≥ € 6.000). Zoetermeer werkt aan programma Entree en een warmteprogramma.

**NEO NL (nieuwbouw kerncentrales, Den Haag; zelfstandige organisatie, EZK enige aandeelhouder):** `python3 vacatures/tools/neonl.py` (★ = projectmanager). Salarissen staan niet in de vacatures; referentie Business Controller tot € 6.400 (40 u) + 10,66% IKB, 25 vakantiedagen.

**Tarievenlog:** `vacatures/data/tarieven.csv` – max. uurtarieven van relevante opdrachten (warmte, keringen/water, civiel, gebiedsontwikkeling, energie, NEO NL) met datum, uren, vorm, status en bron. Alleen opdrachten met bekende datum (2025–). Wekelijks aangevuld.

**Warmte-aandeelhouders volgen:** `firan.py` kijkt ook naar warmtefuncties bij Alliander (Alliander Warmte) en naar vacatures bij EBN / Nationale Deelneming Warmte (www.ebn.nl).

**Wensen zzp/interim (21-11-2026):** tarief vanaf € 100 per uur, 24–32 uur per week, korte reistijd vanuit Leiden; Katwijk extra interessant. `zzp.py` zet dit in de kolom `voorkeur` (tarief/uren/reistijd ✓, ✗ of ?; Rotterdam, Westland, Amsterdam e.d. = reistijd ±).

**Niet volgen:** Eneco; DCMR Milieudienst Rijnmond (16-12-2026); Roseboom / Stratt+ Projectleider Warmtenetten Ede (opdrachtnemer, ver weg – 09-12-2026); WarmteStad (Groningen, alleen als referentie) (op verzoek van de gebruiker).

**Vattenfall (stadswarmte):** vacatures in Rotterdam, Amsterdam/Diemen en Zuid-Holland. Controle: `python3 vacatures/tools/vattenfall.py`. Salaris niet vermeld (Hay-functiegroepen, schalen intern); wel 8% vakantiegeld, 4,5% eindejaarsuitkering, tot 3,5% winstdeling, ABP (70% werkgever), 13 ADV-dagen bij 40-urige werkweek.

**TenneT:** alleen standplaats **Gouda** (hoofdkantoor Arnhem, ca. 1× per week). Controle: `python3 vacatures/tools/tennet.py`.

**Drinkwater Evides en Oasen:** projectleider- en projectmanagerfuncties in de regio. Controle: `python3 vacatures/tools/drinkwater.py` (Evides met publicatiedatum en groep uit het maximumsalaris; Oasen met schaal uit de tekst).

**Waterschappen Delfland, Rijnland en Waternet: projectleider- en projectmanagerfuncties in schaal 12 en 13** worden gemeld. Geen afdelingsmanagers, adviseurs of andere functies, ook niet in schaal 13.
Controle: `python3 vacatures/tools/waterschappen.py` (schaal uit de vacaturetekst; Delfland met publicatiedatum; `alle` toont elke vacature).

**Referentiefuncties** (geen actie, wel als maatstaf voor nieuwe vacatures; zie ook de maandagcontrole):

| Functie | Werkgever, plaats | Niveau / salaris | Kern | Status |
|---|---|---|---|---|
| Projectmanager realisatie warmtenetten | HVC, Naaldwijk | n.b. (projectmanager-niveau) | aanleg collectieve warmtenetten Monster/Naaldwijk (Trias Westland) | geplaatst ca. 30-07-2026, offline sinds 1-11-2026 |
| Manager realisatie warmtenetten | HVC, Rijswijk | € 6.387 – 9.825 (40 u) ≈ Stedin C10+ / Alliander 11–12 / drinkwater 13+ | leiding team ca. 30, realisatie grote warmtenetten (Alkmaar, Dordrecht, Hoorn); 85% uitvoering | offline sinds 1-11-2026 |
| Projectleider / Project Manager Nieuwbouwstations Zuid-West / Project Manager West Noord | TenneT, Gouda | TenneT-schaal, indicatie € 4.816 – 9.472 (40 u) | hoogspanningsstations en netuitbreiding West-Nederland; min. 10 jr ervaring, 5 jr leiding infraprojecten | eerder geplaatst (o.a. feb. 2025, sept./okt. 2026); op 10-11-2026 niet meer online |
| Projectleider Large Connections | Stedin, Delft | C09: € 5.209 – 7.267 (40 u) + 24% | aansluitingen > 10 MVA, 30–40 projecten | sluit 16-11-2026 |


**Doelopdrachtgevers (hebben voorrang)** – Waternet, Oasen, HVC, WarmtelinQ (Gasunie), Alliander / Liander, Stedin.
Hun vacatures en inhuuropdrachten staan bovenaan de lijst, ook als ze buiten Noord-Holland vallen.

## Bronnen

| Bron | Wat | Waar zoeken |
|---|---|---|
| HVC | Vaste banen | werkenbijhvc.nl. Volledige lijst: `https://www.werkenbijhvc.nl/sitemap.xml` (alle `/vacatures/…`-URL's); details per vacature als JSON via `https://www.werkenbijhvc.nl/router/translate-path?path=/vacatures/<slug>` (titel, plaats, salaris, vakgebied, publicatiedatum) |
| Waternet | Vast + inhuur | waternet.nl/werken-bij; inhuur via mipublic.nl/opdrachtgevers/stichting-waternet, overheidzzp.nl, freep.nl |
| Oasen | Vaste banen | werkenbijoasen.nl, oasen.easycruit.com |
| Alliander / Liander | Vast + inhuur | werkenbij.alliander.com (o.a. /projectmanagers/), overheidzzp.nl/inhurende-organisaties/alliander, bijoranje.nl |
| Stedin | Vast + inhuur | werkenbij.stedin.net – Delft: /plaats/banen-in-delft-zuid-holland-nederland/3297/2750405-2743698-2757345/4 (vakgebied projectmanagement/projectleiding), freep.nl, opdrachtoverheid.nl/organisaties/stedin-netbeheer-b-v. Let op: sommige Stedin-opdrachten staan géén zzp toe (Wet DBA) |
| WarmtelinQ (Gasunie) | Vast + inhuur | werkenbijgasunie.nl, freelance.nl, overheidzzp.nl (zoekterm "WarmtelinQ") |
| Freep | Interim-/zzp-inhuur bij overheid | freep.nl/opdracht/… categorieën Energie, Afval & Grondstoffen, Bouwkunde/Civiele techniek |
| Overig (optioneel) | Aanvulling | flexspot.io, depubliekepartner.nl, watertalent.nl |

Zie ook [salarisvergelijking.md](salarisvergelijking.md) voor cao's en schalen per werkgever.

## Drukte per week

Dashboard: https://claude.ai/artifact/J5ZGS75WdjnQ4hBe7yoaAt (staafgrafiek nieuwe vacatures per week, Alliander/HVC/Stedin/Delfland/Rijnland/Waternet).
Data: `vacatures/data/vacatures-per-week.csv` (werkgever, gepubliceerd, ISO-week, titel, niveau). Publicatiedatums komen uit
Alliander `vacancy.publicationDate` (vacaturepagina's uit werkenbij.alliander.com/sitemap.xml), HVC `field_publication_date`
(translate-path JSON) en Stedin `datePosted` (JSON-LD op de vacaturepagina's). Elke maandag aanvullen: nieuwe rijen toevoegen,
bestaande houden, zodat ook gesloten vacatures in de telling blijven.
Automatisch: `python3 vacatures/tools/publicaties.py` (dezelfde titel bij dezelfde werkgever binnen 60 dagen telt als herplaatsing).

## Werkwijze

1. Begin van de maand wordt een nieuw bestand `JJJJ-MM.md` gemaakt (geplande taak).
2. Per vacature: titel, organisatie, plaats, uren/tarief of salaris, looptijd, link.
3. Jij controleert de lijst: zet in de kolom **Oordeel** een `✅` (interessant), `❌` (niet) of `❓` (twijfel).
4. Opdrachten waarvan de einddatum al voorbij is, gaan naar het kopje *Verlopen / ter info*.

> De sites van de opdrachtgevers zijn sinds 01-11-2026 rechtstreeks bereikbaar; controleer vacatures daar direct.
> Webzoeken is aanvulling. Publicatiedatums van zoekresultaten
> lopen soms achter; controleer altijd de vacature zelf voordat je reageert.
