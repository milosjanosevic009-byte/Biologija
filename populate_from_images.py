"""
Populate the biology database with content extracted from all 12 images.
This was analyzed directly by Claude (no external API needed).
"""
import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biology.db")

# ── All 12 images analyzed ──────────────────────────────────────────────────

IMAGE_DATA = [
    # ── Image 12: "3.1. Sta su biljke?" (pages ~102-103) ──
    {
        "name_pattern": "IMG_20260408_110404",
        "title": "3.1. Sta su biljke?",
        "description": "Stranica iz udzbenika biologije o tome sta su biljke. Prikazuje kljucne pojmove, tipove algi (mrka, crvena, smedja, zelena alga), adaptacije na kopno i kutikulu. Objasnjava endosimbiotsku hipotezu i autotrof organisme.",
        "extracted_text": """3.1. Sta su biljke?

Kljucni pojmovi: fotosinteza, alge, autotrof, celijski zid, kutikula, hloroplast, vakuola

Biljke su viscelijski eukariotski organizmi koji vrse fotosintezu. Karakteristike biljaka: imaju celijski zid od celuloze, sadrze hloroplaste sa hlorofilom, imaju veliku centralnu vakuolu. Biljke su autotrofi — same proizvode organsku materiju fotosintezom.

Zelene biljke i drevne alge su zajednickog porekla. Na osnovu molekularnih analiza, smatra se da su biljke evoluirale od zelenih algi. Endosimbiotska hipoteza objasnjava poreklo hloroplasta — primitivan eukariot je progutao fotosinteticku cijanobakteriju.

Tipovi algi: mrka alga, crvena alga, smedja alga, zelena alga. Zelene alge su najsrodnije kopnenim biljkama.

Drevni kopneni organizam uslova za zivot na kopnu: suva sredina, potrebna zastita od isusivanja, potreba za strukturnom potporom. Kutikula je zastita sloj na povrsini biljaka koji sprecava gubitak vode.

Adaptacije na kopno:
- Kutikula na povrsini lista smanjuje gubitak vode
- Korenov sistem za upijanje vode iz zemljista
- Stome za regulaciju razmene gasova
- Vaskularna tkiva za transport vode i hranljivih materija
- Sporopolenin u zidovima spora za zastitu
- Seksualna reprodukcija adaptirana na kopno

Kutikula je vostanog sastava sloj na povrsini biljnih organa koji smanjuje gubitak vode isparavanjem. Nalazi se na spoljasnjoj povrsini epidermalnih celija.""",
        "bold_terms": ["fotosinteza", "alge", "autotrof", "celijski zid", "kutikula", "hloroplast", "vakuola", "endosimbiotska hipoteza", "zelene alge"],
        "definitions": [
            ("Autotrof", "autotrof", "Autotrof je organizam koji sam proizvodi organsku materiju iz neorganskih jedinjenja, obicno fotosintezom. Biljke su autotrofi jer koriste suncevu svetlost, vodu i CO2 da naprave glukozu.", "Autotrofi su organizmi koji sami prave svoju hranu — za razliku od zivotinja koje moraju da jedu druge organizme. Biljke koriste sunce da same naprave secer.", "fotosinteza,biljke,heterotrofi,organska materija"),
            ("Kutikula", "kutikula", "Kutikula je vostanog sastava zastitu sloj na povrsini biljnih organa (listova i stabljika) koji smanjuje gubitak vode isparavanjem. Jedna je od kljucnih adaptacija biljaka na zivot na kopnu.", "Kutikula je kao vostanog premaz na listovima — stiti biljku od isusivanja. Kad vidis sjajan list, to je kutikula. Bez nje, biljke bi se osusile na kopnu.", "adaptacija,kopno,transpiracija,list,vostani sloj"),
            ("Endosimbiotska hipoteza", "endosimbiotska hipoteza", "Endosimbiotska hipoteza objasnjava poreklo mitohondrija i hloroplasta. Prema njoj, primitivan eukariot je progutao manju prokariotu (cijanobakteriju) koja je postala hloroplast. Dokazi: hloroplasti imaju sopstvenu DNK i dvostruku membranu.", "Zamisi da je davno jedna celija 'pojela' drugu manju celiju, ali umesto da je svari, ta manja celija je postala korisna organela (hloroplast). To je endosimbioza.", "hloroplast,mitohondrije,cijanobakterije,evolucija,DNK"),
        ]
    },
    # ── Image 11: Biljna celija i zivotni ciklus (pages ~108-109) ──
    {
        "name_pattern": "IMG_20260408_110410",
        "title": "Biljna celija i zivotni ciklus biljaka",
        "description": "Stranica iz udzbenika koja prikazuje gradju biljne celije, tipove tkiva (prava tkiva, parenhim, provodna tkiva), vaskularne biljke i zivotni ciklus biljke sa smenom generacija.",
        "extracted_text": """Biljna celija i zivotni ciklus biljaka

Gradja biljne celije: Biljna celija ima celijski zid od celuloze, veliku centralnu vakuolu, hloroplaste, jedro, citoplazmu, endoplazmatski retikulum, Goldzijev aparat i mitohondrije.

Celijski zid daje cvrstinu i oblik biljnoj celiji. Izmedju susednih celija nalaze se srednje lamele koje ih povezuju. Plasmodezme su citoplazmatski mostici koji prolaze kroz celijski zid i povezuju susedne celije.

Prava tkiva nastaju od obrazovnog tkiva diferencijacijom celija. Parenhim je najrasprostranjenije tkivo — celije su zive, tankih zidova, i imaju razlicite funkcije (fotosinteza, skladistenje).

Provodna tkiva su specijalizovana za transport vode i rastvorenih materija. Ksilem provodi vodu i mineralne materije od korena ka listovima. Floem provodi organske materije (secer) od listova ka ostalim delovima biljke.

Vaskularne biljke su biljke koje imaju provodna tkiva (ksilem i floem). Sve biljke osim mahovine su vaskularne.

Srednje lamele su sloj izmedju celijskih zidova susednih biljnih celija koji ih povezuje. Sastoje se od pektina.

Zivotni ciklus biljke — smena generacija:
Biljke imaju smenu dve generacije: gametofit (haploidna, n) i sporofit (diploidna, 2n). Sporofit proizvodi spore mejozom. Spore rastu u gametofit. Gametofit proizvodi gamete (polne celije). Spajanjem gameta nastaje zigot koji raste u sporofit.

Adaptacija kopnenom zivotu: biljke su razvile celijski zid za potporu, kutikulu za zastitu od gubitka vode, stome za razmenu gasova.""",
        "bold_terms": ["celijski zid", "vakuola", "hloroplast", "srednje lamele", "plasmodezme", "parenhim", "provodno tkivo", "ksilem", "floem", "vaskularne biljke", "gametofit", "sporofit"],
        "definitions": [
            ("Plasmodezme", "plasmodezme", "Plasmodezme su citoplazmatski mostici (kanali) koji prolaze kroz celijski zid i povezuju citoplazmu susednih biljnih celija. Omogucavaju transport molekula i komunikaciju izmedju celija.", "Plasmodezme su kao tuneli izmedju biljnih celija — omogucavaju im da razmenjuju materije i komuniciraju iako ih razdvaja celijski zid.", "celijski zid,biljna celija,transport,citoplazma"),
            ("Srednje lamele", "srednje lamele", "Srednje lamele su sloj izmedju celijskih zidova susednih biljnih celija koji sluzi kao lepak koji ih drzi zajedno. Sastoje se od pektina.", "Srednje lamele su kao lepak izmedju biljnih celija — drze ih zajedno u tkivo. Napravljene su od pektina (ista materija koja zgusnjava dzem).", "celijski zid,pektin,biljna celija,tkivo"),
            ("Vaskularne biljke", "vaskularne biljke", "Vaskularne biljke su biljke koje poseduju provodna (vaskularna) tkiva — ksilem za transport vode i floem za transport organskih materija. Sve biljke osim mahovine spadaju u vaskularne.", "Vaskularne biljke imaju 'cevi' za transport vode i hrane — kao sto kuca ima vodovodne i kanalizacione cevi. Paprati, cetinari i cvetnice su sve vaskularne biljke.", "ksilem,floem,provodna tkiva,paprati,semenice"),
        ]
    },
    # ── Image 10: Smena generacija i klasifikacija (pages ~110-111) ──
    {
        "name_pattern": "IMG_20260408_110421",
        "title": "Smena generacija biljaka i klasifikacija",
        "description": "Stranica sa informacijama o smeni generacija biljaka (gametofit vs sporofit), evoluciji biljaka, klasifikaciji od mahovine do skrivenosemenica. Sadrzi dijagram bioloskog diverziteta i pitanja za ponavljanje.",
        "extracted_text": """Smena generacija biljaka

Dominantnost sporofita i gametofit generacije se razlikuje kod razlicitih grupa biljaka:
- Kod mahovine: gametofit je dominantna generacija (veca, duze zivi)
- Kod paprati: sporofit je dominantna generacija
- Kod goloseemenica: sporofit je dominantna generacija
- Kod skrivenosemenica: sporofit je veoma dominantan, gametofit je redukovan

Evolucija biljaka od vodenih ka kopnenim:
Nevaskularne biljke → Vaskularne bez semena → Vaskularne sa semenom (goloseemenice → skrivenosemenice)

Bioloska evolucija biljaka je tekla u pravcu:
- Razvoja provodnih (vaskularnih) tkiva
- Razvoja semena kao reproduktivne adaptacije
- Razvoja cveta i ploda (skrivenosemenice)

Broj vrsta u svakoj grupi:
- Mahovine: oko 15.000 vrsta
- Paprati: oko 13.000 vrsta
- Goloseemenice: oko 750 vrsta
- Skrivenosemenice: preko 300.000 vrsta

Obnovi nauceno:
1. Sta na zajednicko imaju u biljke i drugi fotosintetski organizmi?
2. Sta na makroskopsko ne pokazuje zastupljenost biljaka na kopnom?
3. Kako kod biljaka funkcionise smena generacija?

Razmisli, pa diskutuj:
Monstera deliciosa je biljka koja zivi u praseumama tropske Amerike. Prvobitno raste ka zemlji, a zatim se penje uz drvece ka svetlosti. Njeni listovi su perforiran da propustaju vise svetlosti do nizih listova.""",
        "bold_terms": ["smena generacija", "gametofit", "sporofit", "nevaskularne biljke", "goloseemenice", "skrivenosemenice", "evolucija biljaka"],
        "definitions": [
            ("Smena generacija", "smena generacija", "Smena generacija je karakteristika zivotnog ciklusa biljaka gde se naizmenicno smenjuju dve generacije: gametofit (haploidna, proizvodi gamete) i sporofit (diploidna, proizvodi spore). Kod mahovine dominira gametofit, a kod paprati i semenica dominira sporofit.", "Biljke imaju dve 'verzije' sebe — jednu koja pravi polne celije (gametofit) i drugu koja pravi spore (sporofit). Kao da imas dva razlicita oblika u svom zivotu.", "gametofit,sporofit,haploidan,diploidan,spore,gameti"),
            ("Gametofit", "gametofit", "Gametofit je haploidna (n) generacija u zivotnom ciklusu biljke koja proizvodi gamete (polne celije — jajnu celiju i spermatozoide). Kod mahovine je gametofit dominantan oblik, dok je kod semenica veoma redukovan.", "Gametofit je onaj oblik biljke koji pravi polne celije. Kod mahovine, ono sto vidis kao zelenu mahovinu JE gametofit. Kod cveca, gametofit je sitan i skriven unutar cveta.", "smena generacija,gameti,haploidan,sporofit,mahovine"),
            ("Sporofit", "sporofit", "Sporofit je diploidna (2n) generacija u zivotnom ciklusu biljke koja proizvodi spore mejozom. Kod paprati i semenica, sporofit je dominantan oblik biljke koji vidimo (stablo, listovi, cvet).", "Sporofit je onaj oblik biljke koji pravi spore. Kod paprati i drveca, ono sto vidis (stablo, listovi) JE sporofit. Sporofit nastaje kada se spoje muska i zenska polna celija.", "smena generacija,spore,mejoza,diploidan,gametofit"),
        ]
    },
    # ── Image 9: "3.2. Gradja biljaka" (pages ~112-113) ──
    {
        "name_pattern": "IMG_20260408_110426",
        "title": "3.2. Gradja biljaka - biljna tkiva",
        "description": "Stranica iz udzbenika o gradji biljaka - biljnim tkivima. Prikazuje obrazovno tkivo (meristem), pokrovno tkivo, mehanicko tkivo, osnovno tkivo i provodno tkivo. Sadrzi dijagrame razlicitih tipova tkiva.",
        "extracted_text": """3.2. Gradja biljaka

Kljucni pojmovi: tkivo, celuloza, turgor, meristem, parenhim, kolenhim, sklerenhim, ksilem, floem

Biljna tkiva: Tkivo je grupa celija slicnog oblika i funkcije. Biljke imaju vise tipova tkiva:

Obrazovno tkivo (meristem): Celije se aktivno dele i omogucavaju rast biljke. Nalaze se na vrhovima korena i stabla (vrsni meristemi) i u debljinu (bocni meristemi — kambijum). Celije su male, tankih zidova, bez vakuola.

Pokrovno tkivo (epidermis): Prekriva spoljasnju povrsinu biljnih organa. Stiti biljku od spoljasnje sredine. Na listovima sadrzi stome. Prekriveno je kutikulom.

Osnovno tkivo — parenhim: Najrasprostranjenije tkivo. Celije su zive, tankih zidova, sa velikim vakuolama. Funkcije: fotosinteza (hlorenihim), skladistenje hrane, ispuna.

Mehanicko tkivo: Daje cvrstinu i potporu biljci. Dva tipa:
- Kolenhim: zive celije sa zadebljalim zidovima, elasticno tkivo (u peteljkama, mladim stabljikama)
- Sklerenhim: mrtve celije sa lignificiranim zidovima, cvrsto tkivo (u ljuski oraha, vlakna lana)

Provodno tkivo: Transport vode i hranljivih materija.
- Ksilem: provodi vodu i mineralne materije od korena navise. Celije: traheje i traheide (mrtve, lignificirane)
- Floem: provodi organske materije (secer) od listova nanize. Celije: sitaste cevi (zive) sa celijama pratilicama

Turgor je pritisak vode u vakuoli na celijski zid koji daje cvrstinu biljnoj celiji. Kada biljka izgubi vodu, gubi turgor i vene.""",
        "bold_terms": ["obrazovno tkivo", "meristem", "pokrovno tkivo", "epidermis", "parenhim", "kolenhim", "sklerenhim", "ksilem", "floem", "turgor", "kambijum"],
        "definitions": [
            ("Meristem", "meristem", "Meristem (obrazovno tkivo) je tkivo biljaka cije se celije aktivno dele mitozom i omogucavaju rast biljke. Vrsni meristemi se nalaze na vrhovima korena i stabla, a bocni (kambijum) omogucavaju debljanje.", "Meristem je zona rasta biljke — celije se stalno dele i prave nove celije. Na vrhu korena i stabla biljka raste u duzinu, a kambijum joj omogucava da raste u sirinu.", "obrazovno tkivo,rast,mitoza,kambijum,vrsni meristem"),
            ("Parenhim", "parenhim", "Parenhim je najrasprostranjenije biljno tkivo, sastavljeno od zivih celija tankih zidova sa velikim vakuolama. Funkcije parenhima su fotosinteza (hlorenhim), skladistenje hrane i ispuna prostora.", "Parenhim je osnovno tkivo biljke — kao puter u sendvicu, ispunjava prostor. Celije su meke i zive. Kada jeedes jabuku, vecinim jeedes parenhim.", "osnovno tkivo,fotosinteza,hlorenhim,skladistenje,biljna tkiva"),
            ("Kolenhim", "kolenhim", "Kolenhim je mehanicko tkivo biljaka sastavljeno od zivih celija sa neravnomerno zadebljalim zidovima. Pruza elasticnu potporu mladim delovima biljke — peteljkama i mladim stabljikama.", "Kolenhim je kao elasticni oslonac biljke — savitljiv ali jak. Nalazi se u peteljkama listova i mladim stabljikama. Kad savijas peteljku lista, kolenhim je taj koji se savija a ne puca.", "mehanicko tkivo,potpara,peteljka,stabljika,elasticnost"),
            ("Sklerenhim", "sklerenhim", "Sklerenhim je mehanicko tkivo biljaka sastavljeno od mrtvih celija sa debelim lignificiranim (odrvenjenim) zidovima. Pruza cvrstu potporu biljci. Primeri: ljuska oraha, vlakna lana i konoplje.", "Sklerenhim je najtvrdje biljno tkivo — celije su mrtve i imaju drvene zidove. Ljuska oraha, kokosov orah i vlakna lana su napravljeni od sklerenhima.", "mehanicko tkivo,lignin,potpara,vlakna,mrtve celije"),
            ("Turgor", "turgor", "Turgor je pritisak vode u vakuoli biljne celije na celijski zid. Daje cvrstinu neodrvenjenim delovima biljke. Kad biljka izgubi vodu, gubi turgor i vene (plazmoliza).", "Turgor je ono sto drzi biljku uspravnom — voda u celiji pritiska zid i daje joj cvrstinu. Kad zaboravis da zalijes biljku, ona klone jer je izgubila turgor.", "vakuola,celijski zid,voda,plazmoliza,venenje"),
        ]
    },
    # ── Image 8: Biljni organi (pages ~114-115) ──
    {
        "name_pattern": "IMG_20260408_110433",
        "title": "Biljni organi - koren, stablo, list",
        "description": "Stranica iz udzbenika o biljnim organima. Prikazuje vegetativne organe (koren, stablo, list) i generativne organe (cvet, plod, seme). Sadrzi dijagram biljke sa oznacenim delovima i detalje o korenu i stablu.",
        "extracted_text": """Biljni organi

Biljke imaju vegetativne organe (za rast i ishranu) i generativne organe (za razmnozavanje).

Vegetativni organi: koren, stablo (stabljika), list
Generativni organi: cvet, plod, seme

Koren je podzemni organ koji ucvrscuje biljku u zemljistu i upija vodu i mineralne materije. Osnovni delovi korena: korenova kapa (stiti vrh), zona deobe (meristem), zona izduživanja, zona diferencijacije sa korennim dlacicama.

Tipovi korenovih sistema:
- Osovinski (glavni) korenov sistem — jedan jak glavni koren sa bocnim korenovima (dvosupnice)
- Zilicast korenov sistem — mnogi tanki koreni slicne velicine (jednosupnice, trave)

Adventivni korenovi nastaju iz stabla ili listova (ne iz korena). Primeri: brsljjan se penje pomoccu adventivnih korenova.

Stablo (stabljika) je nadzemni osovinski organ koji nosi listove, cvetove i plodove. Kroz stablo se provode voda i mineralne materije navise (ksilem) i organske materije nanize (floem).

Vrsni pupoljak se nalazi na vrhu stabla i omogucava rast u duzinu. Bocni pupoljci se nalaze u pazuhu listova i iz njih nastaju bocne grane.

Nodusi su mesta na stabljici gde se nalaze listovi. Internodije su delovi stabljice izmedju dva nodusa.

Izdanak je nadzemni deo biljke koji obuhvata stabljiku sa listovima i pupoljcima.""",
        "bold_terms": ["vegetativni organi", "generativni organi", "koren", "stablo", "korenova kapa", "korenove dlacice", "adventivni korenovi", "vrsni pupoljak", "bocni pupoljci", "nodusi", "internodije", "izdanak"],
        "definitions": [
            ("Vegetativni organi", "vegetativni organi", "Vegetativni organi biljke su organi zaduzeni za rast, ishranu i odrzavanje zivota. To su koren (upija vodu i minerale), stablo (transport i potpora) i list (fotosinteza).", "Vegetativni organi su oni delovi biljke koji ne sluze za razmnozavanje — koren, stablo i list. Oni biljku hrane, drze uspravnom i omogucavaju joj da raste.", "koren,stablo,list,biljka"),
            ("Generativni organi", "generativni organi", "Generativni organi biljke su organi za razmnozavanje. Kod skrivenosemenica to su cvet (za oprashivanje), plod (za zastitu semena) i seme (za razvoj novog organizma).", "Generativni organi su delovi biljke za razmnozavanje — cvet, plod i seme. Cvet privlaci oprashivace, plod stiti seme, a seme sadrzi bebu biljku.", "cvet,plod,seme,razmnozavanje,oprashivanje"),
            ("Korenova kapa", "korenova kapa", "Korenova kapa je zastiini sloj celija na vrhu korena koji stiti meristem (zonu deobe) dok koren prodire kroz zemljiste. Celije korenove kape se stalno trose i obnavljaju.", "Korenova kapa je kao kaciga na vrhu korena — stiti osetljivi vrh dok koren probija put kroz zemlju. Celije na povrsini se trose i stalno se prave nove.", "koren,meristem,zastita,rast korena"),
            ("Korenove dlacice", "korenove dlacice", "Korenove dlacice su male izduzene celije na povrsini korena u zoni apsorpcije koje povecavaju povrsinu korena za upijanje vode i mineralnih materija iz zemljista.", "Korenove dlacice su sitne dlacice na korenu koje upijaju vodu iz zemlje. Ima ih milionima i enormno povecavaju povrsinu korena za upijanje — kao milioni malih slamcica.", "koren,apsorpcija,voda,minerali,zemljiste"),
            ("Adventivni korenovi", "adventivni korenovi", "Adventivni korenovi su korenovi koji nastaju iz stabla, listova ili drugih organa biljke (ne iz primarnog korena). Primeri: brsljanov korenovi za penjanje, korenovi iz reznica.", "Adventivni korenovi rastu na neobicnim mestima — iz stabla ili lista umesto iz korena. Brsljjan koristi adventivne korenove da se penje uz zidove.", "koren,stablo,brsljjan,vegetativno razmnozavanje"),
            ("Nodusi i internodije", "nodusi i internodije", "Nodusi su mesta na stabljici gde se nalaze listovi i pupoljci. Internodije su delovi stabljice izmedju dva nodusa. Rast stabljike u duzinu se desava izduzivanjem internodija.", "Nodus je 'stanica' na stabljici gde raste list. Internodija je deo izmedju dve stanice. Kad se internodije izduze, biljka raste u visinu.", "stabljika,listovi,pupoljci,rast"),
        ]
    },
    # ── Image 7: Unutrasnja gradja biljnih organa (pages ~116-117) ──
    {
        "name_pattern": "IMG_20260408_110438",
        "title": "Unutrasnja gradja lista i stabla",
        "description": "Stranica o unutrasnjoj gradji biljnih organa - presek lista i presek stabla. Prikazuje epidermis, mezofil (palisadni i sundjerasti parenhim), provodne snopice, stome, ksilem i floem. Sadrzi mikroskopske dijagrame.",
        "extracted_text": """Unutrasnja gradja biljnih organa

Presek lista:
List se sastoji od gornjeg i donjeg epidermisa, mezofila i provodnih snopica (nerava).

Epidermis je spoljasnji zastitni sloj lista. Gornji epidermis je prekriven kutikulom. Na donjem epidermisu se nalaze stome.

Mezofil je unutrasnje tkivo lista gde se odvija fotosinteza. Dva tipa:
- Palisadni parenhim: nalaze se ispod gornjeg epidermisa, celije su izduzene, zbijene, sa mnogo hloroplasta. Glavni centar fotosinteze.
- Sundjerasti parenhim: nalaze se iznad donjeg epidermisa, celije su nepravilnog oblika sa velikim medjuceijskim prostorima. Omogucava razmenu gasova.

Provodne snopice (nervatura lista): sadrze ksilem i floem, okruzene su omotacem. Vidi se kao zilice na listu.

Stome se nalaze uglavnom na donjem epidermisu. Svaka stoma ima dve celije zatvaracice u obliku bubrega. Kad su turgidne (pune vode), stoma je otvorena. Kad su plazmolizovane, stoma je zatvorena.

Presek stabla:
Spoljasnji deo: epidermis ili kora
Ispod: korteks (parenhim)
Centralni deo: provodne snopice rasporedjene u krug (dvosupnice) ili rasuto (jednosupnice)
Svaka snopica: floem spolja, ksilem iznutra, kambijum izmedju

Unutrasnja gradja korena:
Epidermis sa korenolvim dlacicama → korteks → endodermis → centralni cilindar sa ksilemom i floemom.""",
        "bold_terms": ["epidermis", "mezofil", "palisadni parenhim", "sundjerasti parenhim", "provodne snopice", "stome", "celije zatvaracice", "korteks", "kambijum", "endodermis"],
        "definitions": [
            ("Mezofil", "mezofil", "Mezofil je unutrasnje tkivo lista gde se odvija fotosinteza. Sastoji se od palisadnog parenhima (zbijene celije pune hloroplasta) i sundjerastog parenhima (nepravilne celije sa medjucelijskim prostorima za razmenu gasova).", "Mezofil je meso lista — tu se desava fotosinteza. Gornji sloj (palisadni) je zbijen i pun hloroplasta za hvatanje svetlosti. Donji sloj (sundjerasti) ima prostora za gasove.", "list,fotosinteza,palisadni parenhim,sundjerasti parenhim,hloroplast"),
            ("Palisadni parenhim", "palisadni parenhim", "Palisadni parenhim je sloj izduzenih, zbijeno postavljenih celija bogatih hloroplastima koji se nalazi odmah ispod gornjeg epidermisa lista. Glavni je centar fotosinteze u listu.", "Palisadni parenhim su celije koje stoje kao vojnici u stroju ispod gornje povrsine lista — pune su hloroplasta i tu se odvija vecina fotosinteze.", "mezofil,fotosinteza,hloroplast,list,epidermis"),
            ("Sundjerasti parenhim", "sundjerasti parenhim", "Sundjerasti parenhim je sloj celija nepravilnog oblika sa velikim medjucelijskim prostorima koji se nalazi ispod palisadnog parenhima u listu. Omogucava razmenu gasova unutar lista.", "Sundjerasti parenhim je kao sundjer unutar lista — pun rupa i prostora izmedju celija. Kroz te prostore cirkulisu gasovi (CO2 i O2) potrebni za fotosintezu.", "mezofil,razmena gasova,list,fotosinteza,medjucelijski prostori"),
            ("Provodne snopice", "provodne snopice", "Provodne snopice (nervatura) su snopovi provodnog tkiva u listovima i stabljikama koji sadrze ksilem (za vodu) i floem (za organske materije). Vidljive su kao zilice na listu.", "Provodne snopice su cevovodi biljke — vidi ih kao zilice na listu. Jedna grupa cevi (ksilem) donosi vodu od korena, a druga (floem) salje secer koji list napravi fotosintezom.", "ksilem,floem,nervatura,list,transport"),
            ("Celije zatvaracice", "celije zatvaracice", "Celije zatvaracice su dve specijalizovane celije u obliku bubrega koje okruzuju stomu. Regulisu otvaranje i zatvaranje stome: kad su pune vode (turgidne), stoma se otvara; kad izgube vodu, stoma se zatvara.", "Celije zatvaracice su kao dva balona oko rupice na listu (stome). Kad su puni vode, otvore rupicu. Kad se ispuhaju, zatvore je. Tako biljka kontrolise koliko vode gubi.", "stome,turgor,transpiracija,razmena gasova,list"),
        ]
    },
    # ── Image 6: Obnovi nauceno + 3.3 Uticaj faktora (page ~118) ──
    {
        "name_pattern": "IMG_20260408_110444",
        "title": "Obnovi nauceno - gradja biljaka + Uticaj faktora",
        "description": "Stranica sa pitanjima za ponavljanje o gradji biljaka i pocetak sekcije 3.3 o uticaju faktora sredine na biljke. Sadrzi pitanja o diferencijaciji celija, korenu i fenotipskoj plasticnosti.",
        "extracted_text": """Kljucni pojmovi: Biljke imaju tela organizovana u organe, tkiva i celije. Nadzemni organ (izdanak) cine stablo, listovi i pupoljci. Podzemni organ je koren.

Obnovi nauceno:

1. Zaokruzi slovo ispred biljne celije koje nakon diferencijacije nemaju citoplazmu, a imaju samo celijski zid:
a) kolenhimske celije  b) parenhimske celije  c) sklerenhimske celije  d) epidermalne celije

2. Zaokruzi slovo ispred odgovora koji tacno dopunjava zapocetu recenicu:
Korenove dlake se formiraju na:
a) korenova kapa  b) Epidermis apsorpcione zone korena  c) zona elongacije  d) vrh primarnog korena

3. Pre 10 godina roditelji su okacili ljuljasku na granu drveta u dvoristu. Ona je i danas jasno na istoj visini. Zasto ljuljaska danas nije na vecoj visini?
a) Drvo nema sekundaran rast
b) Stablo raste i deo ispod koji je zavrsio svoj primarni rast
c) Jer interkalarni meristemi se diferenciraju u prvih 10 godina rasta
d) Roditelji svake godine pomeraju konac koji drzi ljuljasku

Razmisli i objasni:
List je glavni fotosintetski organ, pa je njegova fenotipska plasticnost izuzetno vazna. Svaki list zelenog drveta sa visokom krunom nalaze se u nesto drugacijim uslovima. Listovi na vrhu krune izlozeni su vetru i najboljoj kolicini sunceve svetlosti, dok su listovi na dnu zaklonjelni od vetra, ali do njih dopire manja kolicina sunceve svetlosti.

3.3. Uticaj faktora sredine na biljke: Fenotipska plasticnost biljaka.""",
        "bold_terms": ["fenotipska plasticnost", "diferencijacija", "korenove dlacice", "meristem", "sekundarni rast"],
        "definitions": [
            ("Fenotipska plasticnost", "fenotipska plasticnost", "Fenotipska plasticnost je sposobnost biljke da menja svoj fenotip (izgled i funkciju) u zavisnosti od uslova sredine, bez promene genotipa. Listovi iste biljke mogu izgledati razlicito u zavisnosti od kolicine svetlosti.", "Fenotipska plasticnost znaci da biljka moze da se prilagodi okolini menjajuci izgled. Isti hrast ima razlicite listove na vrhu (mali, debeli — mnogo sunca) i u dnu krune (tanki, sire — malo sunca).", "fenotip,genotip,adaptacija,listovi,svetlost"),
            ("Diferencijacija celija", "diferencijacija celija", "Diferencijacija celija je proces u kome se nespecijalizovane celije meristema pretvaraju u specijalizovane celije razlicitih tkiva (parenhim, sklerenhim, ksilem, floem itd.).", "Diferencijacija je kad celija koja nema posao dobije specijalnost — postaje celija lista, korena ili stabla. Kao kad djak izabere zanimanje.", "meristem,tkivo,specijalizacija,rast"),
        ]
    },
    # ── Image 5: "3.4. Filogenija biljaka: biljke bez semena" (page ~129) ──
    {
        "name_pattern": "IMG_20260408_110455",
        "title": "3.4. Filogenija biljaka: biljke bez semena",
        "description": "Stranica o filogeniji biljaka i biljkama bez semena. Sadrzi kljucne pojmove (mahovine, paprati, rastavici, anteridije, arhegonija, sporofita, gametofita, sorusi), informacije o evoluciji biljaka, nevaskularne i vaskularne biljke, fosile.",
        "extracted_text": """3.4. Filogenija biljaka: biljke bez semena

Kljucni pojmovi: mahovine, paprati, rastavici, anteridije, arhegonija, sporofita, gametofita, sorusi

Filogenija i evolucija biljaka:
Biljke poticu od zelenih algi. Najstariji fosili kopnenih biljaka su stari preko 400 miliona godina. Oni su pokazali da su bile nalik na danasjnje mahovine. Prve kopnene biljke su bile male, bez pravih korena, listova i provodnog tkiva.

Od prvih biljaka do danas proteklo je nesto vise od 430 miliona godina. Tokom ovog perioda pojavilo se mnostvo razlicitih linija biljaka, od kojih su neke izumrle. Illusek, neskollko filogenetskih linija nasatavlja zivot sve do dana danasnjeg.

Nevaskularne biljke — mahovine: su prva grupa biljaka danas. Mnogi botanicari smatraju da su nastale od zelenih algi, cime se potvrdjuje da je prelaz iz vode na kopno evoluirao nezavisno od drugih grupa.

Pre oko 410 miliona godina pojavile su se vaskularne biljke (sa provodnim tkivom — ksilem i floem), slicne danasnjim papratima i rastavicima.

Sledeca kljucna faza u evoluciji biljaka je nastanka semena — pre oko 360 miliona godina. Seme je adaptacija koja je zamenila zavisnost biljaka od vode za reprodukciju.

U vaskularne biljke ubrajamo:
- Biljke bez semena: precice i papratnjace
- Biljke sa semenom: goloseemenice i cvetnice

Poredaj taksonomske kategorije od najnize do najvisie brojem vrsta: domen, carstvo, tip (razdeo), klasa, red, porodica, rod, vrsta.""",
        "bold_terms": ["filogenija", "nevaskularne biljke", "vaskularne biljke", "mahovine", "paprati", "rastavici", "anteridije", "arhegonija", "sorusi", "seme"],
        "definitions": [
            ("Filogenija biljaka", "filogenija biljaka", "Filogenija biljaka proucava evolucioni razvoj biljaka od zelenih algi pre vise od 430 miliona godina. Biljke su evoluirale od nevaskularnih (mahovine) ka vaskularnim bez semena (paprati), pa do semenica (goloseemenice i skrivenosemenice).", "Filogenija je porodicno stablo biljaka — pokazuje kako su se biljke razvijale milionima godina. Prvo alge, pa mahovine, pa paprati, i na kraju cvetnice.", "evolucija,zelene alge,mahovine,paprati,semenice"),
            ("Anteridije", "anteridije", "Anteridije su muski reproduktivni organi (gametangije) kod mahovine, paprati i nekih drugih biljaka. Proizvode muske gamete (spermatozoide) koji trebaju vodu da doplivaju do jajne celije.", "Anteridije su muski organi kod mahovine i paprati — prave spermatozoide. Za razliku od polena kod cvetnica, spermatozoidi mahovine moraju da plivaju kroz vodu do jajne celije.", "gametofit,spermatozoidi,reprodukcija,mahovine,paprati"),
            ("Arhegonija", "arhegonija", "Arhegonija je zenski reproduktivni organ (gametangija) kod mahovine, paprati i nekih drugih biljaka. Sadrzi jednu jajnu celiju. Ima oblik flase sa uskim vratom i prosirenm osnovom.", "Arhegonija je zenski organ kod mahovine i paprati — u njoj se nalazi jajna celija. Ima oblik male flase. Spermatozoid pliva kroz vrat arhegonija da dodje do jajne celije.", "gametofit,jajna celija,reprodukcija,mahovine,paprati"),
            ("Sorusi", "sorusi", "Sorusi su grupe sporangija na nalichju listova paprati. U njima se mejozom stvaraju spore. Pokriveni su induzijumom (zastitni poklopac). Pojavljuju se kao smedje tackice na donjem delu lista.", "Sorusi su one smedje tackice koje vidis na donjoj strani lista paprati. Svaki sorus sadrzi mnogo sporangija koje proizvode spore. To je nacin na koji se paprat razmnozava.", "paprat,sporangija,spore,mejoza,razmnozavanje"),
        ]
    },
    # ── Image 4: Mahovine (pages ~130-131) ──
    {
        "name_pattern": "IMG_20260408_110502",
        "title": "Mahovine - gradja i zivotni ciklus",
        "description": "Stranica o mahovinama — njihovoj gradji, gametofit generaciji, zivotnom ciklusu mahovine sa smenom generacija. Prikazuje dijagram zivotnog ciklusa sa anteridijama, arhegonijama, sporangijom i sporama.",
        "extracted_text": """Mahovine

Mahovine su danas jedina grupa biljaka kod koje dominantnu gametofit generacija. Zeleno telo mahovine predstavlja gametofit koji proizvodi polne celije. Mahovine su nevaskularne, sto znaci da nemaju prave provodne snopice.

Karakteristike mahovine: nemaju prave korene (imaju rizoide), nemaju prave listove i stablo. Rizoidi su za pricvrscivanje, ne za apsorpciju. Upijaju vodu celom povrsinom.

Mahovine moraju da zive u vlaznim okruzenjima jer:
- Nemaju vaskularna tkiva za transport vode
- Spermatozoidi moraju da plivaju kroz vodu do jajne celije
- Nemaju kutikulu ili je imaju vrlo tanku

Zivotni ciklus mahovine — gametofit generacija:
1. Gametofit (n) je zeleno telo mahovine koje vidimo
2. Na vrhu gametofit se razvijaju anteridije (muske) i arhegonija (zenske)
3. Anteridije proizvode spermatozoide koji plivaju do arhegonija
4. U arhegoniji se jajna celija oplodi i nastaje zigot (2n)
5. Iz zigota raste sporofit — tanka drska sa sporangijom na vrhu
6. Sporofit ostaje prikacen za gametofit i od njega dobija hranu
7. U sporangiji se mejozom stvaraju spore (n)
8. Spore se raznose vetrom
9. Iz spore klija protonema, a iz nje novi gametofit

Sporofit kod mahovine: je mala drska sa kapsulom (sporangijom) na vrhu koja raste iz vrha gametofit. Nikad ne zivi nezavisno — zavisi od gametofit za ishranu.

Sporofit se razvija umesto mahovine.""",
        "bold_terms": ["mahovine", "gametofit", "sporofit", "rizoidi", "anteridije", "arhegonija", "sporangija", "spore", "protonema", "nevaskularne"],
        "definitions": [
            ("Rizoidi", "rizoidi", "Rizoidi su nitaste strukture kod mahovine koje sluze za pricvrscivanje za podlogu. Za razliku od pravih korenova, rizoidi ne upijaju vodu i minerale — mahovine upijaju vodu celom povrsinom tela.", "Rizoidi su kao mali nozici mahovine — drze je na mestu (na steni, drvetu) ali ne upijaju vodu. Mahovine upijaju vodu celim telom, kao sundjer.", "mahovine,nevaskularne biljke,pricvrscivanje,podloga"),
            ("Protonema", "protonema", "Protonema je pocetni stadijum razvoja gametofit mahovine koji nastaje klijanjem spore. Izgleda kao zelena nitasta struktura (slicna algi) iz koje se razvija odrasli gametofit mahovine.", "Protonema je beba mahovine — kad spora klija, prvo nastaje zelena nit (protonema) koja izgleda kao alga. Iz nje tek onda izraste ono sto prepoznajemo kao mahovinu.", "mahovine,spora,gametofit,klijanje,razvoj"),
            ("Sporangija", "sporangija", "Sporangija je organ u kome se mejozom stvaraju spore. Kod mahovine se nalazi na vrhu sporofit (kao kapsula). Kod paprati se sporangije grupisu u soruse na nalichju listova.", "Sporangija je kutija za spore — u njoj se prave spore deobom. Kod mahovine, sporangija je kapsula na vrsnom drsku. Kod paprati, sporangije su u smedjim tackicama na listovima.", "spore,mejoza,mahovine,paprati,sorus,razmnozavanje"),
        ]
    },
    # ── Image 3: Sporofit mahovine i biljke bez semena (pages ~132-133) ──
    {
        "name_pattern": "IMG_20260408_110513",
        "title": "Sporofit mahovine i biljke bez semena - precice i paprati",
        "description": "Stranica o sporofit generaciji mahovine, razmnozavanju mahovine, kao i o biljkama bez semena — precicama (Lycopodiophyta) i papratima. Objasnjava strobilus i pocetak o papratima.",
        "extracted_text": """Sporofit generacije kod mahovine:
Sporofit na sebi nosi sporangiju na vrhu drske. U sporangiji nastaju spore mejozom (n).

Razmnozavanje mahovine:
Kako se spore raznose vetrom, rasejavanje mahovine zavisi od vetra. Na osnovu sporangije i njene strukture, mahovine se mogu klasifikovati.

Biljke bez semena:
Prve vaskularne biljke pojavile su se pre oko 410 miliona godina.

Precice (Lycopodiophyta):
Precice su jedne od najstarijih grupa vaskularnih biljaka. Precice su vaskularne biljke bez semena koje su nekad bile i do 30m visine. Danasnje precice su male biljke visoke oko 5-30cm. Njihovi sporofil se nalaze na vrhu stabla i obrazuju strobilus — struktura nalik sisarki.

Strobilus je struktura na vrhu stabla precica u kojoj se nalaze sporangije. Slican je sisarki cetinara. U sporangijama se mejozom stvaraju spore.

Na starijim se slojevima i krpljicama na stijeni mogu uociti otisci praistonijskih precica.

Tkivo opreinovanih celija se nalazi na stabilju precica. Na stabiljci se nalaze sitni listici.

Biljke bez semena — precice i papratnjace.

Paprati (Polypodiophyta):
Paprati se pojavljuju u svim i velikim sporofilnim listovima (frondovima) koji mogu da budu i do 30m. Danasnje paprati su vaskluarne biljke bez semena, sporofiti sa razvijenim korenima i lisnim organima. Prepoznatljive su po frondovima — velim zeljenim listovima koji se pri vrhu uvijaju u spiralu.""",
        "bold_terms": ["sporofit", "sporangija", "spore", "precice", "strobilus", "paprati", "frond", "Lycopodiophyta"],
        "definitions": [
            ("Precice", "precice", "Precice (Lycopodiophyta) su jedne od najstarijih grupa vaskularnih biljaka bez semena. Imaju male listiice i strobilus (strukturu nalik sisarki) u kome se nalaze sporangije. Danas su male biljke (5-30cm), ali u praistorii su bile i do 30m.", "Precice su praistorijske biljke koje danas vise nisu velike. Nekad su bile visoke kao drvo! Prepoznajes ih po malom stablu sa listiciima i strukturom nalik sisarki (strobilus) na vrhu.", "vaskularne biljke,biljke bez semena,strobilus,sporangija,Paleozoik"),
            ("Strobilus", "strobilus", "Strobilus je struktura nalik sisarki na vrhu stabla precica u kojoj se nalaze sporangije sa sporama. To je reproduktivni organ precica. Sporangije u strobilusu proizvode spore mejozom.", "Strobilus je kao mala sisarka na vrhu precice — pun je sporangija u kojima se prave spore. Slican je sisarki bora, ali pripada mnogo starijim biljkama.", "precice,sporangija,spore,reprodukcija,sisarka"),
            ("Frond", "frond", "Frond je list paprati — obicno je veliki, perasto deljen i pri vrhu uvrnut u spiralu (vernacija). Frondovi mogu biti jako veliki. Na nalichju frondova nalaze se sorusi sa sporangijama.", "Frond je list paprati. Prepoznatljiv je po tome sto se mladi frondovi uvijaju u spiralu pre nego sto se razviju. Na donjoj strane fronda su smedje tackice (sorusi) za razmnozavanje.", "paprat,list,sorus,sporangija,vernacija"),
        ]
    },
    # ── Image 2: Paprati i rastavici (pages ~134-135) ──
    {
        "name_pattern": "IMG_20260408_110517",
        "title": "Paprati i rastavici - zivotni ciklus",
        "description": "Stranica o papratima (detaljno) i rastavicima. Prikazuje zivotni ciklus paprati sa smenom sporofit i gametofit generacije, dijagram zivotnog ciklusa, soruse, sporangije i gametofit (protalni) paprati.",
        "extracted_text": """Paprati i rastavici

Rastavici (Equisetophyta):
Rastavici su grupa vaskularnih biljaka bez semena sa razgranatim stabljikama i sitnim listiciima. Karakteristicni su po clankovitom stablu sa prslenasto rasporedjenim granama. Stabljika sadrzi silicijum sto daje hrapavu teksturu. Rastavici imaju strobilus na vrhu stabla u kome se stvaraju spore.

Zivotni ciklus trave paprati:
Paprati imaju dominantan sporofit (velika biljka sa frondovima). Gametofit je sitan, srcolilkog oblika, naziva se protalijum (protalni).

1. Sporofit paprati je velika biljka sa korenjem, stabljikom i frondovima
2. Na donjoj strani frondova nalaze se sorusi (grupee sporangija)
3. U sporangijama se mejozom stvaraju spore (n)
4. Spore se raznose vetrom
5. Iz spore klija gametofit — protalijum (mali, srcolikog oblika)
6. Na protalijumu se razvijaju anteridije i arhegonija
7. Spermatozoidi iz anteridija plivaju kroz vodu do jajne celije u arhegoniji
8. Opldnjom nastaje zigot (2n) koji raste u novi sporofit

Gametofit paprati (protalijum):
- Sitan, srcolikog oblika, velicine nokta
- Ima rizoide za pricvrscivanje
- Na njemu su anteridije i arhegonija
- Spermatozoidi trebaju vodu za plivanje

Vecina trava paprati su naucenim biljnim vrstama sa karakeristicnim listovim obelezojem (frondovi).

Na osnovu starosti i srodnosti, mozemo videti da se zivotni ciklus paprati razlikuje od mahovine: kod paprati dominira sporofit, a kod mahovine dominira gametofit.""",
        "bold_terms": ["rastavici", "sporofit", "gametofit", "protalijum", "sorus", "sporangija", "frond", "anteridije", "arhegonija", "zigot"],
        "definitions": [
            ("Rastavici", "rastavici", "Rastavici (Equisetophyta) su grupa vaskularnih biljaka bez semena sa clankovitim stabljikama i prslenasto rasporedjenim granama. Stabljike sadrze silicijum. Razmnozavaju se sporama iz strobilusa na vrhu stabla.", "Rastavici su biljke sa cudnim izgledom — stablo im je clankovito (kao da je napravljeno od delova) sa granama rasporedjenim u prstenove. Hrapavi su jer sadrze silicijum (kao pesak).", "vaskularne biljke,biljke bez semena,strobilus,spore,silicijum"),
            ("Protalijum", "protalijum", "Protalijum je gametofit paprati — sitna, srcolikog oblika biljna struktura velicine nokta. Na njemu se nalaze anteridije i arhegonija za polno razmnozavanje. Spermatozoidima je potrebna voda da doplivaju do jajne celije.", "Protalijum je sitan gametofit paprati — izgleda kao zeleno srcice velicine nokta. Na njemu su muski i zenski organi. Kad pada kisa, spermatozoidi plivaju do jajne celije i nastaje nova paprat.", "paprat,gametofit,anteridije,arhegonija,razmnozavanje"),
        ]
    },
    # ── Image 1: Vezba - Biljke bez semena (pages ~136-137) ──
    {
        "name_pattern": "IMG_20260408_110521",
        "title": "Vezba - Biljke bez semena (klasifikacija i pitanja)",
        "description": "Stranica sa vezbom o biljkama bez semena. Prikazuje klasifikaciono stablo biljaka (Biljke → Alge, Mahovine, Paprati, Biljke sa semenom → Goloseemenice, Skrivenosemenice). Sadrzi pitanja za vezbu i diskusiju o bioloskoj raznovrsnosti.",
        "extracted_text": """VEZBA: Biljke bez semena

Klasifikacija biljaka (stablo):
Biljke
├── Alge
├── Mahovine
├── Papratnjace
│   ├── Precice
│   ├── Rastavici
│   └── Prave paprati
└── Biljke sa semenom
    ├── Goloseemenice
    └── Skrivenosemenice (cvetnice)

Zadaci:
1. Objasnite prednosti vaskularnog tkiva za biljke na kopnu.
2. Navedite grupu biljaka sa dominantnom gametofit generacijom koja je evoluciono naprimitvnija.
3. Zaokruzi slovo ispred grupe biljaka kod kojih je sporofit generacija manja od gametofit:
a) papratnjace  b) mahovine  c) precice  d) skrivenosemenice

4. Neka od pitanja koja se postavljaju u sitrgu ove lekcija: Kako papratnjace dominiraju u vlaznim sumama?

5. Opisi sta je to strobilus i u cemu se razlikuje od ploda.

Razmisli i objasni:
Vaskularne biljke su mnogo rasprostranjenije od nevaskularnih jer se voda i minerali koriste za transport. Formiranje vaskularnih tkiva omogucilo biljkama da porastu mnogo vece i nastane vece bioloske raznovrsnosti.

Prikaz razlicitih tipova biljaka:
- Paprat (veliki zeleni frondovi)
- Rastavic (clankkovito stablo)
- Mahovine (male, zelene, na vlaznim mestima)
- Precice (sitne, sa strobiliusom)
- Goloseemeniice (cetinari — bor, jela)
- Skrivenosemenice (cvetne biljke)""",
        "bold_terms": ["biljke bez semena", "vaskularne biljke", "nevaskularne biljke", "alge", "mahovine", "papratnjace", "precice", "rastavici", "goloseemenice", "skrivenosemenice"],
        "definitions": [
            ("Biljke bez semena", "biljke bez semena", "Biljke bez semena su biljke koje se razmnozavaju sporama umesto semenom. Dele se na nevaskularne (mahovine) i vaskularne (paprati, precice, rastavici). Evoluciono su starije od biljaka sa semenom.", "Biljke bez semena su starija grupa biljaka koje ne prave seme vec spore. Tu spadaju mahovine, paprati, precice i rastavici. Potrebna im je vlaga za razmnozavanje jer spermatozoidi plivaju kroz vodu.", "spore,mahovine,paprati,precice,rastavici,vaskularne biljke"),
            ("Papratnjace", "papratnjace", "Papratnjace su vaskularne biljke bez semena koje obuhvataju paprati, precice i rastavice. Razmnozavaju se sporama. Imaju pravo korenje, stabljiku i listove, ali ne prave cvetove ni seme.", "Papratnjace su grupa biljaka sa provodnim tkivom ali bez semena i cvetova. U njih spadaju paprati (sa velikim zelenim listovima), precice i rastavici. Razmnozavaju se sporama.", "paprati,precice,rastavici,spore,vaskularne biljke,biljke bez semena"),
        ]
    },
]


def get_image_id_by_name_pattern(db, pattern):
    """Find image ID by matching name pattern."""
    row = db.execute("SELECT id FROM images WHERE name LIKE ?", (f"%{pattern}%",)).fetchone()
    if row:
        return row[0]
    return None


def clear_image_derived_data(db):
    """Remove old definitions from images (source_type='image' or document_id IS NULL with image links)."""
    # Get definition IDs that have image links
    rows = db.execute("""
        SELECT DISTINCT d.id FROM definitions d
        JOIN definition_images di ON d.id = di.definition_id
        WHERE d.document_id IS NULL
    """).fetchall()
    for row in rows:
        db.execute("DELETE FROM related_terms WHERE definition_id=?", (row[0],))
        db.execute("DELETE FROM definition_images WHERE definition_id=?", (row[0],))
        db.execute("DELETE FROM definitions WHERE id=?", (row[0],))

    # Clear knowledge_base
    db.execute("DELETE FROM knowledge_base")
    db.commit()


def populate():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    # First, clear old image-derived data
    clear_image_derived_data(db)

    total_defs = 0
    total_kb = 0

    for img_data in IMAGE_DATA:
        image_id = get_image_id_by_name_pattern(db, img_data["name_pattern"])
        if not image_id:
            print(f"WARNING: Image not found for pattern: {img_data['name_pattern']}")
            continue

        print(f"Processing image {img_data['name_pattern']} (id={image_id}): {img_data['title']}")

        # 1. Update image text and description
        db.execute(
            "UPDATE images SET image_text=?, description=? WHERE id=?",
            (img_data["extracted_text"], img_data["description"], image_id)
        )

        # 2. Insert knowledge_base entry
        db.execute("""
            INSERT OR REPLACE INTO knowledge_base (image_id, title, extracted_text, description, bold_terms)
            VALUES (?, ?, ?, ?, ?)
        """, (
            image_id,
            img_data["title"],
            img_data["extracted_text"],
            img_data["description"],
            json.dumps(img_data["bold_terms"], ensure_ascii=False)
        ))
        total_kb += 1

        # 3. Insert definitions and link to image
        for term, term_lower, definition, explanation, related_str in img_data["definitions"]:
            # Check if this term already exists (from seed or another image)
            existing = db.execute(
                "SELECT id FROM definitions WHERE term_lower=?", (term_lower,)
            ).fetchone()

            if existing:
                # Update existing definition with better content
                db.execute("""
                    UPDATE definitions SET definition=?, explanation=? WHERE id=?
                """, (definition, explanation, existing[0]))
                def_id = existing[0]
                # Ensure image link exists
                link = db.execute(
                    "SELECT id FROM definition_images WHERE definition_id=? AND image_id=?",
                    (def_id, image_id)
                ).fetchone()
                if not link:
                    db.execute(
                        "INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                        (def_id, image_id)
                    )
            else:
                # Insert new definition
                cur = db.execute(
                    "INSERT INTO definitions (term, term_lower, definition, explanation, document_id, page_numbers) VALUES (?,?,?,?,?,?)",
                    (term, term_lower, definition, explanation, None, json.dumps([]))
                )
                def_id = cur.lastrowid
                # Link to image
                db.execute(
                    "INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                    (def_id, image_id)
                )
                total_defs += 1

            # Add related terms
            # First remove old related terms for this definition
            db.execute("DELETE FROM related_terms WHERE definition_id=?", (def_id,))
            for rt in related_str.split(","):
                rt = rt.strip()
                if rt:
                    db.execute(
                        "INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)",
                        (def_id, rt)
                    )

    db.commit()

    # Print summary
    total_definitions = db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0]
    total_kb_entries = db.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0]
    total_images = db.execute("SELECT COUNT(*) FROM images WHERE image_text != '' AND image_text IS NOT NULL").fetchone()[0]
    total_links = db.execute("SELECT COUNT(*) FROM definition_images").fetchone()[0]

    print(f"\n=== DONE ===")
    print(f"Knowledge base entries created: {total_kb}")
    print(f"New definitions added: {total_defs}")
    print(f"Total definitions in DB: {total_definitions}")
    print(f"Total KB entries: {total_kb_entries}")
    print(f"Images with text: {total_images}")
    print(f"Definition-image links: {total_links}")

    db.close()


if __name__ == "__main__":
    populate()
