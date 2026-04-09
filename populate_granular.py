"""
GRANULAR populate script: breaks every image into individual sections,
definitions, and illustrations — each linked to its source image.
"""
import sqlite3, json, os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biology.db")

# ═══════════════════════════════════════════════════════════════════════════
# GRANULAR DATA FOR ALL 12 IMAGES
# Each image is broken into: sections[], illustrations[], definitions[]
# ═══════════════════════════════════════════════════════════════════════════

IMAGES = [

# ── IMAGE 12 (id=12): "3.1. Sta su biljke?" pp.102-103 ──────────────
{
  "image_id": 12,
  "title": "3.1. Sta su biljke?",
  "description": "Udzbenicka stranica o osnovama biljaka: definicija, karakteristike, tipovi algi, adaptacije na kopno, kutikula.",
  "sections": [
    {"type":"info","title":"Sta su biljke — uvod","content":"Biljke su viscelijski eukariotski organizmi koji vrse fotosintezu. Karakteristike biljaka: imaju celijski zid od celuloze, sadrze hloroplaste sa hlorofilom, imaju veliku centralnu vakuolu. Biljke su autotrofi — same proizvode organsku materiju fotosintezom.","keywords":["biljke","eukariotski","fotosinteza","autotrofi","celijski zid","hloroplast","vakuola"]},
    {"type":"info","title":"Poreklo biljaka — endosimbiotska hipoteza","content":"Zelene biljke i drevne alge su zajednickog porekla. Na osnovu molekularnih analiza, biljke su evoluirale od zelenih algi. Endosimbiotska hipoteza objasnjava poreklo hloroplasta — primitivan eukariot je progutao fotosinteticku cijanobakteriju koja je postala hloroplast. Dokazi: hloroplasti imaju sopstvenu DNK i dvostruku membranu.","keywords":["endosimbiotska hipoteza","zelene alge","evolucija","hloroplast","cijanobakterije","DNK"]},
    {"type":"info","title":"Tipovi algi","content":"Razlikujemo vise tipova algi: mrka alga, crvena alga, smedja alga i zelena alga. Zelene alge su najsrodnije kopnenim biljkama i smatraju se njihovim precima. Alge mogu biti jednocelijske ili visecelijske.","keywords":["alge","mrka alga","crvena alga","zelena alga","smedja alga","fitoplankton"]},
    {"type":"definition","title":"Adaptacije biljaka na kopno","content":"Kljucne adaptacije biljaka za zivot na kopnu: kutikula (vostanog sloj protiv gubitka vode), stome (regulacija razmene gasova), vaskularna tkiva (transport vode i materija), korenov sistem (upijanje vode), sporopolenin (zastita spora).","keywords":["adaptacija","kopno","kutikula","stome","vaskularna tkiva","koren","sporopolenin"]},
    {"type":"definition","title":"Kutikula","content":"Kutikula je vostanog sastava zasticeni sloj na povrsini biljnih organa (listova i stabljika) koji smanjuje gubitak vode isparavanjem. Jedna je od kljucnih adaptacija biljaka na zivot na kopnu. Nalazi se na spoljasnjoj povrsini epidermalnih celija.","keywords":["kutikula","vostani sloj","adaptacija","kopno","transpiracija","epidermis"]},
  ],
  "illustrations": [
    {"title":"Tipovi algi — fotografije","description":"Fotografije razlicitih tipova algi: mrka alga, crvena alga, smedja alga, zelena alga, dijatomeje. Prikazuje raznolikost oblika i boja.","type":"photo","keywords":["alge","mrka alga","crvena alga","zelena alga","dijatomeje"],"crop":[50,5,48,45]},
    {"title":"Adaptacije na kopno — dijagram","description":"Dijagram koji prikazuje kljucne adaptacije biljaka za zivot na kopnu: kutikula, stome, vaskularna tkiva, korenov sistem.","type":"diagram","keywords":["adaptacija","kopno","kutikula","stome","vaskularna tkiva"],"crop":[50,50,48,45]},
  ],
  "definitions": [
    ("Autotrof","autotrof","Autotrof je organizam koji sam proizvodi organsku materiju iz neorganskih jedinjenja, obicno fotosintezom. Biljke su autotrofi jer koriste suncevu svetlost, vodu i CO2 da naprave glukozu.","Autotrofi su organizmi koji sami prave svoju hranu — za razliku od zivotinja koje moraju da jedu druge organizme.","fotosinteza,biljke,heterotrofi,organska materija,CO2,glukoza"),
    ("Kutikula","kutikula","Kutikula je vostanog sastava zasticeni sloj na povrsini biljnih organa koji smanjuje gubitak vode isparavanjem. Jedna je od kljucnih adaptacija biljaka na kopno.","Kutikula je kao vostanog premaz na listovima — stiti biljku od isusivanja. Kad vidis sjajan list, to je kutikula.","adaptacija,kopno,transpiracija,list,vostani sloj,epidermis"),
    ("Endosimbiotska hipoteza","endosimbiotska hipoteza","Endosimbiotska hipoteza objasnjava poreklo mitohondrija i hloroplasta. Primitivan eukariot je progutao manju prokariotu (cijanobakteriju) koja je postala hloroplast. Dokazi: sopstvena DNK i dvostruka membrana.","Davno je jedna celija 'pojela' drugu manju celiju, ali umesto da je svari, ta manja celija je postala korisna organela (hloroplast).","hloroplast,mitohondrije,cijanobakterije,evolucija,DNK,dvostruka membrana"),
  ],
},

# ── IMAGE 11 (id=11): "Biljna celija i zivotni ciklus" pp.108-109 ───
{
  "image_id": 11,
  "title": "Biljna celija i zivotni ciklus biljaka",
  "description": "Gradja biljne celije, srednje lamele, plasmodezme, prava tkiva, provodna tkiva, vaskularne biljke, smena generacija.",
  "sections": [
    {"type":"definition","title":"Gradja biljne celije","content":"Biljna celija ima celijski zid od celuloze, veliku centralnu vakuolu, hloroplaste, jedro, citoplazmu, endoplazmatski retikulum, Goldzijev aparat i mitohondrije. Celijski zid daje cvrstinu i oblik biljnoj celiji.","keywords":["biljna celija","celijski zid","vakuola","hloroplast","jedro","citoplazma","celuloza"]},
    {"type":"definition","title":"Srednje lamele","content":"Srednje lamele su sloj izmedju celijskih zidova susednih biljnih celija koji sluzi kao lepak koji ih drzi zajedno. Sastoje se od pektina.","keywords":["srednje lamele","pektin","celijski zid","biljna celija"]},
    {"type":"definition","title":"Plasmodezme","content":"Plasmodezme su citoplazmatski mostici (kanali) koji prolaze kroz celijski zid i povezuju citoplazmu susednih biljnih celija. Omogucavaju transport molekula i komunikaciju izmedju celija.","keywords":["plasmodezme","celijski zid","transport","komunikacija","citoplazma"]},
    {"type":"info","title":"Prava tkiva i provodna tkiva","content":"Prava tkiva nastaju od obrazovnog tkiva diferencijacijom celija. Parenhim je najrasprostranjenije tkivo. Provodna tkiva su specijalizovana za transport: ksilem provodi vodu i minerale navise, floem provodi organske materije nanize.","keywords":["tkiva","parenhim","ksilem","floem","diferencijacija","provodno tkivo"]},
    {"type":"definition","title":"Vaskularne biljke","content":"Vaskularne biljke su biljke koje poseduju provodna (vaskularna) tkiva — ksilem za transport vode i floem za transport organskih materija. Sve biljke osim mahovine spadaju u vaskularne.","keywords":["vaskularne biljke","ksilem","floem","provodna tkiva","mahovine"]},
    {"type":"info","title":"Zivotni ciklus — smena generacija","content":"Biljke imaju smenu dve generacije: gametofit (haploidna, n) proizvodi gamete, i sporofit (diploidna, 2n) proizvodi spore mejozom. Spajanjem gameta nastaje zigot koji raste u sporofit. Iz spora raste gametofit.","keywords":["smena generacija","gametofit","sporofit","haploidan","diploidan","gameti","spore","mejoza"]},
  ],
  "illustrations": [
    {"title":"Gradja biljne celije — dijagram","description":"Oznaceni dijagram biljne celije sa svim organelama: celijski zid, vakuola, hloroplast, jedro, citoplazma, endoplazmatski retikulum, mitohondrije, Goldzijev aparat.","type":"diagram","keywords":["biljna celija","organele","celijski zid","vakuola","hloroplast","jedro"],"crop":[2,5,46,50]},
    {"title":"Zivotni ciklus biljke — dijagram","description":"Dijagram smene generacija kod biljaka koji prikazuje prelaz izmedju haploidne (gametofit) i diploidne (sporofit) faze, sa mejozom i mitozom.","type":"lifecycle","keywords":["zivotni ciklus","smena generacija","gametofit","sporofit","mejoza","mitoza"],"crop":[50,5,48,50]},
    {"title":"Biljna tkiva — mikroskopske fotografije","description":"Mikroskopske fotografije razlicitih biljnih tkiva: parenhim, kolenhim, sklerenhim, ksilem, floem.","type":"photo","keywords":["biljna tkiva","parenhim","kolenhim","sklerenhim","ksilem","floem"],"crop":[2,55,96,42]},
  ],
  "definitions": [
    ("Plasmodezme","plasmodezme","Plasmodezme su citoplazmatski mostici koji prolaze kroz celijski zid i povezuju citoplazmu susednih biljnih celija. Omogucavaju transport molekula i komunikaciju.","Plasmodezme su kao tuneli izmedju biljnih celija — omogucavaju im da razmenjuju materije i komuniciraju.","celijski zid,biljna celija,transport,citoplazma,komunikacija"),
    ("Srednje lamele","srednje lamele","Srednje lamele su sloj pektina izmedju celijskih zidova susednih biljnih celija koji ih drzi zajedno.","Srednje lamele su kao lepak izmedju biljnih celija — napravljene su od pektina (materija koja zgusnjava dzem).","celijski zid,pektin,biljna celija,tkivo"),
    ("Vaskularne biljke","vaskularne biljke","Vaskularne biljke poseduju provodna tkiva — ksilem za transport vode i floem za transport organskih materija. Sve biljke osim mahovine su vaskularne.","Vaskularne biljke imaju cevi za transport vode i hrane. Paprati, cetinari i cvetnice su sve vaskularne biljke.","ksilem,floem,provodna tkiva,paprati,semenice,mahovine"),
  ],
},

# ── IMAGE 10 (id=10): "Smena generacija i klasifikacija" pp.110-111 ──
{
  "image_id": 10,
  "title": "Smena generacija biljaka i klasifikacija",
  "description": "Dominantnost gametofit vs sporofit generacija kod razlicitih grupa biljaka, evolucija, brojnost vrsta, pitanja za ponavljanje.",
  "sections": [
    {"type":"info","title":"Dominantnost generacija kod razlicitih biljaka","content":"Kod mahovine gametofit je dominantna generacija (veca, duze zivi). Kod paprati, goloseemenica i skrivenosemenica sporofit je dominantna generacija. Kod skrivenosemenica gametofit je veoma redukovan.","keywords":["smena generacija","gametofit","sporofit","mahovine","paprati","goloseemenice","skrivenosemenice"]},
    {"type":"info","title":"Evolucija biljaka — od vode ka kopnu","content":"Nevaskularne biljke (mahovine) → Vaskularne bez semena (paprati, rastavici) → Vaskularne sa semenom (goloseemenice → skrivenosemenice). Evolucija je tekla u pravcu razvoja vaskularnih tkiva, semena, i cveta sa plodom.","keywords":["evolucija","nevaskularne","vaskularne","seme","cvet","plod","kopno"]},
    {"type":"info","title":"Broj vrsta u svakoj grupi biljaka","content":"Mahovine: oko 15.000 vrsta. Paprati: oko 13.000 vrsta. Goloseemenice: oko 750 vrsta. Skrivenosemenice: preko 300.000 vrsta (najuspesnija grupa).","keywords":["biodiverzitet","mahovine","paprati","goloseemenice","skrivenosemenice","broj vrsta"]},
    {"type":"exercise","title":"Obnovi nauceno — pitanja za ponavljanje","content":"1. Sta na zajednicko imaju biljke i drugi fotosintetski organizmi? 2. Sta na makroskopskom nivou pokazuje zastupljenost biljaka na kopnu? 3. Kako kod biljaka funkcionise smena generacija?","keywords":["ponavljanje","fotosinteza","kopno","smena generacija"]},
  ],
  "illustrations": [
    {"title":"Klasifikacija biljaka — filogenetsko stablo","description":"Filogenetsko stablo biljaka od mahovine do skrivenosemenica, sa grananjem evolucione linije. Prikazuje broj vrsta svake grupe.","type":"classification","keywords":["filogenija","klasifikacija","mahovine","paprati","goloseemenice","skrivenosemenice","evolucija"],"crop":[2,8,48,55]},
    {"title":"Smena generacija — poredjenje dijagram","description":"Uporedni dijagram koji pokazuje odnos gametofit i sporofit generacije kod mahovine, paprati, goloseemenica i skrivenosemenica.","type":"diagram","keywords":["smena generacija","gametofit","sporofit","poredjenje"],"crop":[50,8,48,55]},
  ],
  "definitions": [
    ("Smena generacija","smena generacija","Smena generacija je karakteristika zivotnog ciklusa biljaka gde se naizmenicno smenjuju gametofit (haploidna, proizvodi gamete) i sporofit (diploidna, proizvodi spore). Kod mahovine dominira gametofit, kod paprati i semenica dominira sporofit.","Biljke imaju dve verzije sebe — jednu koja pravi polne celije (gametofit) i drugu koja pravi spore (sporofit).","gametofit,sporofit,haploidan,diploidan,spore,gameti,mejoza"),
    ("Gametofit","gametofit","Gametofit je haploidna (n) generacija u zivotnom ciklusu biljke koja proizvodi gamete. Kod mahovine je gametofit dominantan, dok je kod semenica veoma redukovan.","Gametofit je oblik biljke koji pravi polne celije. Kod mahovine, zelena mahovina JE gametofit.","smena generacija,gameti,haploidan,sporofit,mahovine,polne celije"),
    ("Sporofit","sporofit","Sporofit je diploidna (2n) generacija u zivotnom ciklusu biljke koja proizvodi spore mejozom. Kod paprati i semenica sporofit je dominantan oblik (stablo, listovi, cvet).","Sporofit je oblik biljke koji pravi spore. Kod paprati i drveca, ono sto vidis (stablo, listovi) JE sporofit.","smena generacija,spore,mejoza,diploidan,gametofit,paprati"),
  ],
},

# ── IMAGE 9 (id=9): "3.2. Gradja biljaka" pp.112-113 ────────────────
{
  "image_id": 9,
  "title": "3.2. Gradja biljaka — biljna tkiva",
  "description": "Pregled svih tipova biljnih tkiva: obrazovno (meristem), pokrovno (epidermis), osnovno (parenhim), mehanicko (kolenhim, sklerenhim), provodno (ksilem, floem). Turgor.",
  "sections": [
    {"type":"definition","title":"Obrazovno tkivo (meristem)","content":"Celije meristema se aktivno dele mitozom i omogucavaju rast biljke. Vrsni meristemi na vrhovima korena i stabla daju rast u duzinu. Bocni meristemi (kambijum) omogucavaju rast u sirinu (debljanje). Celije su male, tankih zidova, bez vakuola.","keywords":["meristem","obrazovno tkivo","mitoza","rast","vrsni meristem","kambijum","bocni meristem"]},
    {"type":"definition","title":"Pokrovno tkivo (epidermis)","content":"Epidermis prekriva spoljasnju povrsinu biljnih organa. Stiti biljku od spoljasnje sredine. Na listovima sadrzi stome za razmenu gasova. Prekriven je kutikulom (vostani sloj).","keywords":["epidermis","pokrovno tkivo","zastita","stome","kutikula"]},
    {"type":"definition","title":"Osnovno tkivo — parenhim","content":"Parenhim je najrasprostranjenije biljno tkivo. Celije su zive, tankih zidova, sa velikim vakuolama. Funkcije: fotosinteza (hlorenhim u listovima), skladistenje hrane (u korenu i stablu), ispuna prostora.","keywords":["parenhim","osnovno tkivo","fotosinteza","hlorenhim","skladistenje","vakuola"]},
    {"type":"definition","title":"Mehanicko tkivo — kolenhim","content":"Kolenhim je mehanicko tkivo od zivih celija sa neravnomerno zadebljalim zidovima. Pruza elasticnu potporu mladim delovima biljke — peteljkama listova i mladim stabljikama. Elasticno je i savitljivo.","keywords":["kolenhim","mehanicko tkivo","elasticnost","potpara","peteljka","stabljika"]},
    {"type":"definition","title":"Mehanicko tkivo — sklerenhim","content":"Sklerenhim je mehanicko tkivo od mrtvih celija sa debelim lignificiranim (odrvenjenim) zidovima. Pruza cvrstu potporu. Primeri: ljuska oraha, vlakna lana i konoplje, kostica tresnje.","keywords":["sklerenhim","mehanicko tkivo","lignin","mrtve celije","ljuska","vlakna"]},
    {"type":"definition","title":"Provodno tkivo — ksilem","content":"Ksilem provodi vodu i mineralne materije od korena navise ka listovima. Celije ksilemа su traheje i traheide — mrtve, lignificirane, bez citoplazme. Cine drveni deo stabla.","keywords":["ksilem","provodno tkivo","voda","minerali","traheje","traheide","lignin","drvo"]},
    {"type":"definition","title":"Provodno tkivo — floem","content":"Floem provodi organske materije (secer — proizvod fotosinteze) od listova nanize ka ostalim delovima biljke. Celije: sitaste cevi (zive) sa celijama pratilicama.","keywords":["floem","provodno tkivo","secer","organske materije","sitaste cevi","celije pratilice"]},
    {"type":"definition","title":"Turgor","content":"Turgor je pritisak vode u vakuoli biljne celije na celijski zid koji daje cvrstinu neodrvenjenim delovima biljke. Kada biljka izgubi vodu, gubi turgor i vene (plazmoliza). Turgor omogucava i otvaranje stoma.","keywords":["turgor","vakuola","celijski zid","voda","plazmoliza","venenje","stome"]},
  ],
  "illustrations": [
    {"title":"Tipovi biljnih tkiva — uporedni dijagram","description":"Dijagram koji prikazuje razlike izmedju pet tipova biljnih tkiva: meristem, epidermis, parenhim, kolenhim/sklerenhim, ksilem/floem. Sa mikroskopskim presecima.","type":"diagram","keywords":["biljna tkiva","meristem","epidermis","parenhim","kolenhim","sklerenhim","ksilem","floem"],"crop":[50,5,48,55]},
    {"title":"Presek stabla — raspored tkiva","description":"Poprecni presek stabljike koji pokazuje raspored tkiva: epidermis spolja, korteks (parenhim), provodne snopice u krugu (floem spolja, ksilem iznutra, kambijum izmedju).","type":"cross_section","keywords":["presek stabla","epidermis","korteks","provodna snopica","floem","ksilem","kambijum"],"crop":[50,55,48,42]},
  ],
  "definitions": [
    ("Meristem","meristem","Meristem (obrazovno tkivo) je tkivo biljaka cije se celije aktivno dele mitozom i omogucavaju rast. Vrsni meristemi na vrhovima korena i stabla, bocni (kambijum) za debljanje.","Meristem je zona rasta biljke — celije se stalno dele. Na vrhu korena i stabla biljka raste u duzinu, kambijum daje rast u sirinu.","obrazovno tkivo,rast,mitoza,kambijum,vrsni meristem,bocni meristem"),
    ("Parenhim","parenhim","Parenhim je najrasprostranjenije biljno tkivo od zivih celija tankih zidova sa velikim vakuolama. Funkcije: fotosinteza (hlorenhim), skladistenje hrane, ispuna.","Parenhim je osnovno tkivo biljke. Kad jedes jabuku, vecinom jedes parenhim. Celije su meke i zive.","osnovno tkivo,fotosinteza,hlorenhim,skladistenje,vakuola"),
    ("Kolenhim","kolenhim","Kolenhim je mehanicko tkivo od zivih celija sa neravnomerno zadebljalim zidovima. Pruza elasticnu potporu peteljkama i mladim stabljikama.","Kolenhim je elasticni oslonac biljke — savitljiv ali jak. Kad savijas peteljku lista, kolenhim se savija a ne puca.","mehanicko tkivo,potpara,peteljka,stabljika,elasticnost"),
    ("Sklerenhim","sklerenhim","Sklerenhim je mehanicko tkivo od mrtvih celija sa debelim lignificiranim zidovima. Primeri: ljuska oraha, vlakna lana, kostica.","Sklerenhim je najtvrdje biljno tkivo — celije su mrtve sa drvenim zidovima. Ljuska oraha i vlakna lana su sklerenhim.","mehanicko tkivo,lignin,potpara,vlakna,mrtve celije,ljuska oraha"),
    ("Turgor","turgor","Turgor je pritisak vode u vakuoli biljne celije na celijski zid. Daje cvrstinu neodrvenjenim delovima biljke. Gubitak vode = gubitak turgora = venenje.","Turgor drzi biljku uspravnom — voda u celiji pritiska zid. Kad zaboravis da zalijes biljku, ona klone jer je izgubila turgor.","vakuola,celijski zid,voda,plazmoliza,venenje"),
  ],
},

# ── IMAGE 8 (id=8): "Biljni organi" pp.114-115 ──────────────────────
{
  "image_id": 8,
  "title": "Biljni organi — koren, stablo, list",
  "description": "Vegetativni organi (koren, stablo, list) i generativni organi (cvet, plod, seme). Gradja korena, stabla, pupoljci, adventivni korenovi.",
  "sections": [
    {"type":"info","title":"Vegetativni i generativni organi","content":"Biljke imaju vegetativne organe (za rast i ishranu): koren, stablo, list. I generativne organe (za razmnozavanje): cvet, plod, seme.","keywords":["vegetativni organi","generativni organi","koren","stablo","list","cvet","plod","seme"]},
    {"type":"definition","title":"Koren — gradja i funkcija","content":"Koren je podzemni organ koji ucvrscuje biljku u zemljistu i upija vodu i mineralne materije. Delovi korena: korenova kapa (stiti vrh), zona deobe (meristem), zona izduzivanja, zona diferencijacije sa korennim dlacicama. Tipovi: osovinski (dvosupnice) i zilicast (jednosupnice).","keywords":["koren","korenova kapa","meristem","korenove dlacice","osovinski","zilicast","dvosupnice","jednosupnice"]},
    {"type":"definition","title":"Adventivni korenovi","content":"Adventivni korenovi nastaju iz stabla, listova ili drugih organa (ne iz primarnog korena). Primer: brsljjan se penje pomocu adventivnih korenova.","keywords":["adventivni korenovi","stablo","brsljjan","penjanje","vegetativno razmnozavanje"]},
    {"type":"definition","title":"Stablo (stabljika)","content":"Stablo je nadzemni osovinski organ koji nosi listove, cvetove i plodove. Kroz njega se provode voda i minerali navise (ksilem) i organske materije nanize (floem). Vrsni pupoljak na vrhu daje rast u duzinu. Bocni pupoljci u pazuhu listova daju bocne grane.","keywords":["stablo","stabljika","ksilem","floem","vrsni pupoljak","bocni pupoljak","grane"]},
    {"type":"definition","title":"Nodusi i internodije","content":"Nodusi su mesta na stabljici gde se nalaze listovi i pupoljci. Internodije su delovi stabljice izmedju dva nodusa. Rast u duzinu se desava izduzivanjem internodija.","keywords":["nodusi","internodije","stabljika","listovi","rast"]},
    {"type":"definition","title":"Izdanak","content":"Izdanak je nadzemni deo biljke koji obuhvata stabljiku sa listovima i pupoljcima. Celokupan nadzemni vegetativni sistem biljke.","keywords":["izdanak","stabljika","listovi","pupoljci","nadzemni"]},
  ],
  "illustrations": [
    {"title":"Gradja cele biljke — oznaceni dijagram","description":"Dijagram cele biljke sa oznacenim organima: koren (sa dlacicama), stablo, listovi, pupoljci, cvet. Strelice pokazuju pravac transporta vode i hrane.","type":"diagram","keywords":["biljka","koren","stablo","list","cvet","transport"],"crop":[2,5,46,60]},
    {"title":"Zone korena — dijagram","description":"Dijagram koji prikazuje zone korena od vrha: korenova kapa, zona deobe (meristem), zona izduzivanja, zona diferencijacije sa korennim dlacicama.","type":"diagram","keywords":["koren","korenova kapa","meristem","zona deobe","korenove dlacice"],"crop":[50,5,48,45]},
    {"title":"Pupoljci — dijagram","description":"Dijagram vrsnog i bocnog pupoljka na stablu, sa oznacenim delovima.","type":"diagram","keywords":["pupoljak","vrsni pupoljak","bocni pupoljak","stablo"],"crop":[50,50,48,45]},
  ],
  "definitions": [
    ("Vegetativni organi","vegetativni organi","Vegetativni organi biljke su koren (upija vodu), stablo (transport i potpora) i list (fotosinteza). Zaduzeni za rast i odrzavanje zivota.","Vegetativni organi su delovi biljke koji ne sluze za razmnozavanje — koren, stablo i list.","koren,stablo,list,biljka,rast,ishrana"),
    ("Generativni organi","generativni organi","Generativni organi biljke su cvet (oprashivanje), plod (zastita semena) i seme (novi organizam). Zaduzeni za razmnozavanje.","Generativni organi su delovi za razmnozavanje — cvet privlaci oprashivace, plod stiti seme.","cvet,plod,seme,razmnozavanje,oprashivanje"),
    ("Korenova kapa","korenova kapa","Korenova kapa je zasticeni sloj celija na vrhu korena koji stiti meristem dok koren prodire kroz zemljiste. Celije se stalno trose i obnavljaju.","Korenova kapa je kaciga na vrhu korena — stiti osetljivi vrh dok probija put kroz zemlju.","koren,meristem,zastita,rast korena,zemljiste"),
    ("Korenove dlacice","korenove dlacice","Korenove dlacice su male izduzene celije na povrsini korena u zoni apsorpcije koje enormno povecavaju povrsinu za upijanje vode i minerala.","Korenove dlacice su milioni malih slamcica na korenu koje upijaju vodu iz zemlje.","koren,apsorpcija,voda,minerali,zemljiste,zona apsorpcije"),
    ("Adventivni korenovi","adventivni korenovi","Adventivni korenovi nastaju iz stabla, listova ili drugih organa (ne iz korena). Primer: brsljjan koristi adventivne korenove za penjanje.","Adventivni korenovi rastu na neobicnim mestima — iz stabla ili lista.","koren,stablo,brsljjan,vegetativno razmnozavanje,penjanje"),
    ("Nodusi i internodije","nodusi i internodije","Nodusi su mesta na stabljici gde rastu listovi. Internodije su delovi izmedju dva nodusa. Izduzivanjem internodija biljka raste u visinu.","Nodus je stanica na stabljici gde raste list. Internodija je deo izmedju dve stanice.","stabljika,listovi,pupoljci,rast,visina"),
  ],
},

# ── IMAGE 7 (id=7): "Unutrasnja gradja lista i stabla" pp.116-117 ───
{
  "image_id": 7,
  "title": "Unutrasnja gradja lista i stabla",
  "description": "Presek lista (epidermis, mezofil, provodne snopice, stome), presek stabla, unutrasnja gradja korena. Detaljni dijagrami.",
  "sections": [
    {"type":"definition","title":"Presek lista — epidermis","content":"Epidermis je spoljasnji zasticeni sloj lista. Gornji epidermis je prekriven kutikulom (vostani sloj). Na donjem epidermisu se nalaze stome za razmenu gasova. Celije epidermisa su zbijene, bez hloroplasta.","keywords":["epidermis","kutikula","list","stome","zasticeni sloj"]},
    {"type":"definition","title":"Mezofil — palisadni parenhim","content":"Palisadni parenhim se nalazi odmah ispod gornjeg epidermisa. Celije su izduzene, zbijeno postavljene, pune hloroplasta. Glavni centar fotosinteze u listu.","keywords":["palisadni parenhim","mezofil","fotosinteza","hloroplast","list"]},
    {"type":"definition","title":"Mezofil — sundjerasti parenhim","content":"Sundjerasti parenhim se nalazi iznad donjeg epidermisa. Celije su nepravilnog oblika sa velikim medjucelijskim prostorima. Omogucava razmenu gasova (CO2 i O2) unutar lista.","keywords":["sundjerasti parenhim","mezofil","razmena gasova","medjucelijski prostori","CO2","O2"]},
    {"type":"definition","title":"Provodne snopice (nervatura lista)","content":"Provodne snopice su snopovi provodnog tkiva u listovima koji sadrze ksilem (voda) i floem (secer). Vidljive su kao zilice na listu. Okruzene su omotacem od parenhimskih celija.","keywords":["provodne snopice","nervatura","ksilem","floem","zilice","list","transport"]},
    {"type":"definition","title":"Stome i celije zatvaracice","content":"Stome se nalaze uglavnom na donjem epidermisu. Svaka stoma ima dve celije zatvaracice u obliku bubrega. Kad su turgidne (pune vode), stoma je otvorena — gasovi prolaze. Kad su plazmolizovane, stoma je zatvorena — cuva vodu.","keywords":["stome","celije zatvaracice","turgor","razmena gasova","transpiracija","CO2","kiseonik"]},
    {"type":"info","title":"Presek stabla","content":"Spoljasnji deo: epidermis ili kora. Ispod: korteks (parenhim). Centralni deo: provodne snopice rasporedjene u krug (dvosupnice) ili rasuto (jednosupnice). Svaka snopica: floem spolja, ksilem iznutra, kambijum izmedju.","keywords":["presek stabla","epidermis","korteks","provodne snopice","dvosupnice","jednosupnice","kambijum"]},
    {"type":"info","title":"Unutrasnja gradja korena","content":"Od spolja ka unutra: epidermis sa korennim dlacicama → korteks (parenhim) → endodermis (regulise transport) → centralni cilindar sa ksilemom i floemom.","keywords":["gradja korena","epidermis","korteks","endodermis","centralni cilindar","ksilem","floem"]},
  ],
  "illustrations": [
    {"title":"Presek lista — dijagram","description":"Detaljni poprecni presek lista sa oznacenim slojevima: gornji epidermis + kutikula, palisadni parenhim, sundjerasti parenhim, donji epidermis, stome, provodne snopice.","type":"cross_section","keywords":["presek lista","epidermis","mezofil","palisadni parenhim","sundjerasti parenhim","stome","provodne snopice"],"crop":[2,5,48,50]},
    {"title":"Stome — uvecani dijagram","description":"Uvecani dijagram stome sa dve celije zatvaracice u obliku bubrega. Prikazuje otvorenu i zatvorenu stomu u zavisnosti od turgora.","type":"diagram","keywords":["stome","celije zatvaracice","turgor","otvorena","zatvorena"],"crop":[50,5,48,35]},
    {"title":"Presek stabla — dijagram","description":"Poprecni presek stabla dvosupnice sa oznacenim tkivima: epidermis, korteks, provodne snopice (floem, kambijum, ksilem), sr.","type":"cross_section","keywords":["presek stabla","epidermis","korteks","provodne snopice","floem","ksilem","kambijum"],"crop":[2,55,48,42]},
    {"title":"Provodna snopica — uvecani dijagram","description":"Uvecani dijagram jedne provodne snopice: floem (sitaste cevi) spolja, kambijum u sredini, ksilem (traheje) iznutra.","type":"diagram","keywords":["provodna snopica","floem","ksilem","kambijum","sitaste cevi","traheje"],"crop":[50,40,48,35]},
  ],
  "definitions": [
    ("Mezofil","mezofil","Mezofil je unutrasnje tkivo lista gde se odvija fotosinteza. Palisadni parenhim (zbijene celije pune hloroplasta) i sundjerasti parenhim (celije sa prostorima za gasove).","Mezofil je meso lista — gornji sloj je zbijen za hvatanje svetlosti, donji ima prostora za gasove.","list,fotosinteza,palisadni parenhim,sundjerasti parenhim,hloroplast"),
    ("Palisadni parenhim","palisadni parenhim","Palisadni parenhim je sloj izduzenih, zbijenih celija bogatih hloroplastima ispod gornjeg epidermisa lista. Glavni centar fotosinteze.","Celije stoje kao vojnici u stroju ispod gornje povrsine lista — pune su hloroplasta.","mezofil,fotosinteza,hloroplast,list,epidermis"),
    ("Sundjerasti parenhim","sundjerasti parenhim","Sundjerasti parenhim je sloj celija nepravilnog oblika sa velikim medjucelijskim prostorima ispod palisadnog. Omogucava razmenu gasova.","Sundjerasti parenhim je kao sundjer unutar lista — pun rupa za cirkulaciju CO2 i O2.","mezofil,razmena gasova,list,fotosinteza,medjucelijski prostori"),
    ("Provodne snopice","provodne snopice","Provodne snopice (nervatura) su snopovi ksilema i floema u listovima i stabljikama. Vidljive su kao zilice na listu.","Provodne snopice su cevovodi biljke — vidis ih kao zilice. Ksilem donosi vodu, floem salje secer.","ksilem,floem,nervatura,list,transport,zilice"),
    ("Celije zatvaracice","celije zatvaracice","Celije zatvaracice su dve celije u obliku bubrega oko stome. Kad su pune vode (turgidne) — stoma otvorena. Kad izgube vodu — zatvorena.","Celije zatvaracice su dva balona oko rupice na listu. Puni vode = otvoreno. Prazni = zatvoreno.","stome,turgor,transpiracija,razmena gasova,list"),
  ],
},

# ── IMAGE 6 (id=6): "Obnovi nauceno + 3.3" p.118 ────────────────────
{
  "image_id": 6,
  "title": "Obnovi nauceno — gradja biljaka + Uticaj faktora",
  "description": "Pitanja za ponavljanje o gradji biljaka, fenotipska plasticnost, pocetak sekcije 3.3 o uticaju faktora sredine.",
  "sections": [
    {"type":"info","title":"Kljucni pojmovi — rekapitulacija","content":"Biljke imaju tela organizovana u organe, tkiva i celije. Nadzemni organ (izdanak) cine stablo, listovi i pupoljci. Podzemni organ je koren.","keywords":["biljka","organi","tkiva","celije","izdanak","koren"]},
    {"type":"exercise","title":"Pitanje — sklerenhim","content":"Zaokruzi biljnu celiju koja nakon diferencijacije nema citoplazmu, a ima samo celijski zid: a) kolenhimske b) parenhimske c) sklerenhimske d) epidermalne. Odgovor: c) sklerenhimske celije.","keywords":["sklerenhim","diferencijacija","celijski zid","mrtve celije"]},
    {"type":"exercise","title":"Pitanje — korenove dlacice","content":"Korenove dlake se formiraju na: epidermisu apsorpcione zone korena. Korenove dlacice su specijalizovane epidermalne celije za upijanje vode.","keywords":["korenove dlacice","epidermis","apsorpcija","koren"]},
    {"type":"exercise","title":"Pitanje — rast drveta","content":"Zasto ljuljaska okacena na granu pre 10 godina nije na vecoj visini? Zato sto se rast u visinu desava samo na vrhu (vrsni meristem), a deo stabla gde je ljuljaska je vec zavrsio primarni rast.","keywords":["rast","vrsni meristem","sekundarni rast","stablo"]},
    {"type":"definition","title":"Fenotipska plasticnost","content":"Fenotipska plasticnost je sposobnost biljke da menja svoj fenotip (izgled i funkciju) u zavisnosti od uslova sredine bez promene genotipa. Listovi istog drveta na vrhu krune (mnogo sunca) su manji i deblji, a na dnu (malo svetlosti) su veci i tanji.","keywords":["fenotipska plasticnost","fenotip","genotip","adaptacija","svetlost","listovi"]},
  ],
  "illustrations": [],
  "definitions": [
    ("Fenotipska plasticnost","fenotipska plasticnost","Fenotipska plasticnost je sposobnost biljke da menja fenotip u zavisnosti od uslova sredine bez promene genotipa. Listovi iste biljke mogu izgledati razlicito.","Isti hrast ima razlicite listove na vrhu (mali, debeli — mnogo sunca) i dnu krune (tanki, siri — malo sunca).","fenotip,genotip,adaptacija,listovi,svetlost,sredina"),
    ("Diferencijacija celija","diferencijacija celija","Diferencijacija celija je proces pretvaranja nespecijalizovanih celija meristema u specijalizovane celije razlicitih tkiva.","Diferencijacija je kad celija bez posla dobije specijalnost — postaje celija lista, korena ili stabla.","meristem,tkivo,specijalizacija,rast,celija"),
  ],
},

# ── IMAGE 5 (id=5): "3.4. Filogenija biljaka" p.129 ─────────────────
{
  "image_id": 5,
  "title": "3.4. Filogenija biljaka — biljke bez semena",
  "description": "Filogenija i evolucija biljaka, nevaskularne i vaskularne biljke, najstariji fosili, pojava semena, taksonomske kategorije.",
  "sections": [
    {"type":"info","title":"Filogenija i evolucija biljaka","content":"Biljke poticu od zelenih algi. Najstariji fosili kopnenih biljaka su stari preko 430 miliona godina. Prve kopnene biljke su bile male, bez pravih korena i provodnog tkiva — nalik danasnjem mahovinom.","keywords":["filogenija","evolucija","zelene alge","fosili","kopnene biljke","mahovine"]},
    {"type":"info","title":"Nevaskularne biljke — mahovine","content":"Mahovine su prva grupa kopnenih biljaka bez provodnog tkiva. Botanicari smatraju da su nastale od zelenih algi nezavisno od drugih grupa.","keywords":["nevaskularne biljke","mahovine","zelene alge","kopno","evolucija"]},
    {"type":"info","title":"Pojava vaskularnih biljaka","content":"Pre oko 410 miliona godina pojavile su se vaskularne biljke (sa provodnim tkivom ksilem i floem), slicne danasnjim papratima i rastavicima.","keywords":["vaskularne biljke","ksilem","floem","paprati","rastavici","evolucija"]},
    {"type":"info","title":"Nastanak semena","content":"Seme se pojavilo pre oko 360 miliona godina. Seme je kljucna adaptacija koja je zamenila zavisnost biljaka od vode za reprodukciju, omogucivsi sirenje na suvlja stanista.","keywords":["seme","adaptacija","reprodukcija","evolucija","kopno"]},
    {"type":"info","title":"Klasifikacija vaskularnih biljaka","content":"Vaskularne biljke: Biljke bez semena (precice i papratnjace) + Biljke sa semenom (goloseemenice i cvetnice/skrivenosemenice).","keywords":["vaskularne biljke","precice","papratnjace","goloseemenice","skrivenosemenice","klasifikacija"]},
    {"type":"info","title":"Taksonomske kategorije","content":"Od najsire ka najuzoj: domen → carstvo → tip (razdeo) → klasa → red → porodica → rod → vrsta. Vrsta je osnovna jedinica klasifikacije.","keywords":["taksonomija","domen","carstvo","tip","klasa","red","porodica","rod","vrsta"]},
  ],
  "illustrations": [
    {"title":"Fosili biljaka — fotografije","description":"Fotografije fosila najstarijih kopnenih biljaka: Cooksonia (jedan od najstarijih fosila biljaka, star oko 430 miliona godina) i Archaefructus.","type":"photo","keywords":["fosili","Cooksonia","Archaefructus","paleobotanika","evolucija"],"crop":[50,5,48,40]},
  ],
  "definitions": [
    ("Filogenija biljaka","filogenija biljaka","Filogenija biljaka proucava evolucioni razvoj od zelenih algi pre 430+ miliona godina: nevaskularne (mahovine) → vaskularne bez semena (paprati) → semenice (golosemenice, skrivenosemenice).","Filogenija je porodicno stablo biljaka — od algi, preko mahovine i paprati, do cvetnica.","evolucija,zelene alge,mahovine,paprati,semenice,fosili"),
    ("Anteridije","anteridije","Anteridije su muski reproduktivni organi (gametangije) kod mahovine i paprati. Proizvode spermatozoide koji trebaju vodu da doplivaju do jajne celije.","Anteridije su muski organi kod mahovine i paprati — prave spermatozoide koji moraju da plivaju kroz vodu.","gametofit,spermatozoidi,reprodukcija,mahovine,paprati,voda"),
    ("Arhegonija","arhegonija","Arhegonija je zenski reproduktivni organ (gametangija) kod mahovine i paprati. Sadrzi jednu jajnu celiju. Ima oblik flase sa uskim vratom.","Arhegonija je zenski organ u obliku male flase. Spermatozoid pliva kroz vrat do jajne celije.","gametofit,jajna celija,reprodukcija,mahovine,paprati"),
    ("Sorusi","sorusi","Sorusi su grupe sporangija na nalichju listova paprati. Mejozom se u njima stvaraju spore. Pokriveni su induzijumom. Pojavljuju se kao smedje tackice.","Sorusi su smedje tackice na donjoj strani lista paprati — svaki sadrzi mnogo sporangija koje prave spore.","paprat,sporangija,spore,mejoza,induzijum,razmnozavanje"),
  ],
},

# ── IMAGE 4 (id=4): "Mahovine" pp.130-131 ────────────────────────────
{
  "image_id": 4,
  "title": "Mahovine — gradja i zivotni ciklus",
  "description": "Karakteristike mahovine, rizoidi, zasto zahtevaju vlagu, zivotni ciklus sa anteridijama, arhegonijama, sporangijom, sporama, protonemom.",
  "sections": [
    {"type":"definition","title":"Karakteristike mahovine","content":"Mahovine su jedina grupa biljaka kod koje dominira gametofit generacija. Zeleno telo mahovine je gametofit. Mahovine su nevaskularne — nemaju prave provodne snopice, korene ni listove. Imaju rizoide za pricvrscivanje.","keywords":["mahovine","gametofit","nevaskularne","rizoidi","Bryophyta"]},
    {"type":"definition","title":"Rizoidi","content":"Rizoidi su nitaste strukture kod mahovine koje sluze za pricvrscivanje za podlogu. Za razliku od pravih korenova, rizoidi ne upijaju vodu — mahovine upijaju vodu celom povrsinom tela kao sundjer.","keywords":["rizoidi","mahovine","pricvrscivanje","podloga","apsorpcija"]},
    {"type":"info","title":"Zasto mahovine zahtevaju vlagu","content":"Mahovine moraju ziveti u vlaznim okruzenjima jer: nemaju vaskularna tkiva za transport vode, spermatozoidi moraju plivati kroz vodu do jajne celije, nemaju kutikulu ili je veoma tanka.","keywords":["mahovine","vlaga","voda","spermatozoidi","kutikula","nevaskularne"]},
    {"type":"info","title":"Zivotni ciklus mahovine — koraci","content":"1. Gametofit (n) je zeleno telo. 2. Na vrhu gametofit razvijaju se anteridije (muske) i arhegonija (zenske). 3. Spermatozoidi plivaju do arhegonija. 4. Oplodnjom nastaje zigot (2n). 5. Iz zigota raste sporofit — drska sa sporangijom. 6. Mejozom u sporangiji nastaju spore (n). 7. Spore se raznose vetrom. 8. Iz spore klija protonema, pa novi gametofit.","keywords":["zivotni ciklus","gametofit","anteridije","arhegonija","zigot","sporofit","sporangija","spore","protonema"]},
    {"type":"definition","title":"Sporofit kod mahovine","content":"Sporofit mahovine je mala drska sa kapsulom (sporangijom) na vrhu. Raste iz vrha gametofit. Nikad ne zivi nezavisno — zavisi od gametofit za ishranu. U sporangiji se mejozom stvaraju spore.","keywords":["sporofit","mahovine","sporangija","kapsula","drska","gametofit","mejoza"]},
    {"type":"definition","title":"Protonema","content":"Protonema je pocetni stadijum razvoja gametofit mahovine koji nastaje klijanjem spore. Izgleda kao zelena nitasta struktura slicna algi. Iz protoneme se razvija odrasli gametofit mahovine.","keywords":["protonema","mahovine","spora","klijanje","gametofit","nit"]},
  ],
  "illustrations": [
    {"title":"Gradja mahovine — dijagram","description":"Dijagram mahovine sa oznacenim delovima: gametofit (zeleno telo), rizoidi, listici, sporofit (drska sa sporangijom na vrhu).","type":"diagram","keywords":["mahovine","gametofit","rizoidi","sporofit","sporangija"],"crop":[2,5,46,50]},
    {"title":"Zivotni ciklus mahovine — dijagram","description":"Kompletni dijagram zivotnog ciklusa mahovine sa strelicama: gametofit → anteridije/arhegonija → oplodnja → zigot → sporofit → sporangija → spore → protonema → gametofit. Oznacene haploidne (n) i diploidne (2n) faze.","type":"lifecycle","keywords":["zivotni ciklus","mahovine","gametofit","sporofit","anteridije","arhegonija","spore","protonema","mejoza","mitoza"],"crop":[2,50,96,48]},
  ],
  "definitions": [
    ("Rizoidi","rizoidi","Rizoidi su nitaste strukture kod mahovine za pricvrscivanje za podlogu. Ne upijaju vodu — mahovine upijaju celom povrsinom.","Rizoidi su nozici mahovine — drze je na mestu ali ne upijaju vodu. Mahovine upijaju celim telom kao sundjer.","mahovine,nevaskularne biljke,pricvrscivanje,podloga"),
    ("Protonema","protonema","Protonema je pocetni stadijum gametofit mahovine — zelena nitasta struktura koja nastaje klijanjem spore. Iz nje se razvija odrasla mahovina.","Protonema je beba mahovine — zelena nit slicna algi iz koje izraste mahovina.","mahovine,spora,gametofit,klijanje,razvoj,nit"),
    ("Sporangija","sporangija","Sporangija je organ u kome se mejozom stvaraju spore. Kod mahovine — kapsula na vrhu sporofit. Kod paprati — grupise se u soruse na nalichju listova.","Sporangija je kutija za spore. Kod mahovine — kapsula na drsku. Kod paprati — smedje tackice na listovima.","spore,mejoza,mahovine,paprati,sorus,razmnozavanje"),
  ],
},

# ── IMAGE 3 (id=3): "Sporofit mahovine + Precice + Paprati" pp.132-133
{
  "image_id": 3,
  "title": "Sporofit mahovine, precice i paprati",
  "description": "Sporofit generacija mahovine, rasejavanje spora, precice (Lycopodiophyta) sa strobilusom, uvod u paprati.",
  "sections": [
    {"type":"info","title":"Sporofit generacija — detalji","content":"Sporofit mahovine nosi sporangiju na vrhu drske. U sporangiji nastaju spore mejozom (n). Spore se raznose vetrom. Rasejavanje mahovine zavisi od vetra.","keywords":["sporofit","sporangija","spore","mejoza","vetar","rasejavanje"]},
    {"type":"definition","title":"Precice (Lycopodiophyta)","content":"Precice su jedne od najstarijih grupa vaskularnih biljaka bez semena. U praistorii bile i do 30m visine, danas male biljke 5-30cm. Imaju sitne listiice na stablu i strobilus na vrhu (struktura nalik sisarki) sa sporangijama.","keywords":["precice","Lycopodiophyta","vaskularne","biljke bez semena","strobilus","praistorija"]},
    {"type":"definition","title":"Strobilus","content":"Strobilus je reproduktivna struktura nalik sisarki na vrhu stabla precica. U njemu se nalaze sporangije koje mejozom proizvode spore. Slican je sisarki cetinara po obliku.","keywords":["strobilus","precice","sporangija","spore","sisarka","reprodukcija"]},
    {"type":"info","title":"Biljke bez semena — pregled","content":"Vaskularne biljke bez semena obuhvataju dve glavne grupe: precice (Lycopodiophyta) i papratnjace (paprati + rastavici). Razmnozavaju se sporama, a spermatozoidima je potrebna voda.","keywords":["biljke bez semena","precice","papratnjace","paprati","rastavici","spore"]},
    {"type":"info","title":"Paprati — uvod","content":"Paprati (Polypodiophyta) su vaskularne biljke bez semena sa velikim listovima (frondovima) koji se pri vrhu uvijaju u spiralu (vernacija). Imaju prave korene i stabljiku. Sporofit je dominantan.","keywords":["paprati","Polypodiophyta","frond","vernacija","sporofit","vaskularne"]},
  ],
  "illustrations": [
    {"title":"Sporangija mahovine — uvecani prikaz","description":"Uvecani dijagram sporangije (kapsule) mahovine na vrhu drske sporofit, sa oznacenim delovima i procesom oslobadjanja spora.","type":"diagram","keywords":["sporangija","mahovine","sporofit","kapsula","spore"],"crop":[2,5,30,40]},
    {"title":"Precice — fotografije i dijagram","description":"Fotografije savremenih precica (male biljke) i rekonstrukcija praistorijskog oblika (visoko drvo). Uvecani prikaz strobilusa.","type":"photo","keywords":["precice","strobilus","praistorija","Lycopodiophyta"],"crop":[35,5,30,50]},
    {"title":"Fosili precica","description":"Fotografije fosila praistorijskog precica u steni — otisci stabla i listova. Stari preko 300 miliona godina.","type":"photo","keywords":["fosili","precice","praistorija","paleobotanika"],"crop":[65,5,33,40]},
  ],
  "definitions": [
    ("Precice","precice","Precice (Lycopodiophyta) su najstarije vaskularne biljke bez semena. Nekad do 30m, danas 5-30cm. Imaju strobilus (nalik sisarki) sa sporangijama.","Precice su praistorijske biljke — nekad visoke kao drvo, danas male. Prepoznatljive po strobilusu na vrhu.","vaskularne biljke,biljke bez semena,strobilus,sporangija,Paleozoik,Lycopodiophyta"),
    ("Strobilus","strobilus","Strobilus je reproduktivna struktura nalik sisarki na vrhu stabla precica sa sporangijama u kojima nastaju spore mejozom.","Strobilus je mala sisarka na vrhu precice puna sporangija koje prave spore.","precice,sporangija,spore,reprodukcija,sisarka,mejoza"),
    ("Frond","frond","Frond je list paprati — obicno veliki, perasto deljen, pri vrhu uvrnut u spiralu (vernacija). Na nalichju frondova nalaze se sorusi.","Frond je list paprati. Mladi frondovi se uvijaju u spiralu. Na donjoj strani su smedje tackice (sorusi).","paprat,list,sorus,sporangija,vernacija"),
  ],
},

# ── IMAGE 2 (id=2): "Paprati i rastavici" pp.134-135 ────────────────
{
  "image_id": 2,
  "title": "Paprati i rastavici — zivotni ciklus",
  "description": "Rastavici (Equisetophyta), zivotni ciklus paprati sa smenom sporofit i gametofit generacije, protalijum, sorusi, porednja sa mahovinom.",
  "sections": [
    {"type":"definition","title":"Rastavici (Equisetophyta)","content":"Rastavici su vaskularne biljke bez semena sa clankovitim stabljikama i prslenasto rasporedjenim granama. Stabljike sadrze silicijum (hrapava tekstura). Imaju strobilus na vrhu za stvaranje spora.","keywords":["rastavici","Equisetophyta","clankovito stablo","silicijum","strobilus","spore"]},
    {"type":"info","title":"Zivotni ciklus paprati — koraci","content":"1. Sporofit je velika biljka sa frondovima. 2. Na donjoj strani frondova — sorusi (grupe sporangija). 3. Mejozom u sporangijama nastaju spore (n). 4. Spore se raznose vetrom. 5. Iz spore klija gametofit — protalijum (srcolikog oblika). 6. Na protalijumu se razvijaju anteridije i arhegonija. 7. Spermatozoidi plivaju do jajne celije. 8. Oplodnjom nastaje zigot koji raste u novi sporofit.","keywords":["zivotni ciklus","paprat","sporofit","sorus","sporangija","spore","protalijum","anteridije","arhegonija","zigot"]},
    {"type":"definition","title":"Gametofit paprati — protalijum","content":"Protalijum je gametofit paprati — sitan, srcolikog oblika, velicine nokta. Ima rizoide za pricvrscivanje. Na njemu su anteridije (muske) i arhegonija (zenske). Spermatozoidima treba voda za plivanje.","keywords":["protalijum","gametofit","paprat","srcoliki","anteridije","arhegonija","rizoidi"]},
    {"type":"info","title":"Razlike mahovine vs paprati","content":"Kod mahovine dominira gametofit (zeleno telo), sporofit je mala drska. Kod paprati dominira sporofit (velika biljka sa frondovima), gametofit (protalijum) je sitan. Obe grupe trebaju vodu za oplodnju.","keywords":["mahovine","paprati","gametofit","sporofit","poredjenje","razlike"]},
  ],
  "illustrations": [
    {"title":"Rastavici — fotografije i dijagram","description":"Fotografije razlicitih rastavica sa clankovitim stabljikama i prslenastim granama. Uvecani prikaz strobilusa.","type":"photo","keywords":["rastavici","clankovito stablo","prslenaste grane","strobilus"],"crop":[2,5,30,40]},
    {"title":"Zivotni ciklus paprati — kompletni dijagram","description":"Kompletni dijagram zivotnog ciklusa paprati: sporofit sa frondovima → sorusi → sporangije → spore → protalijum (gametofit) → anteridije/arhegonija → oplodnja → zigot → novi sporofit. Oznacene n i 2n faze, mitoza i mejoza.","type":"lifecycle","keywords":["zivotni ciklus","paprat","sporofit","gametofit","protalijum","sorusi","spore","mejoza","mitoza"],"crop":[2,45,96,52]},
    {"title":"Protalijum — dijagram","description":"Dijagram protalijuma (gametofit paprati) — srcolikog oblika sa oznacenim anteridijama, arhegonijama i rizoidima.","type":"diagram","keywords":["protalijum","gametofit","anteridije","arhegonija","rizoidi"],"crop":[50,5,48,40]},
    {"title":"Sorusi na frondovima — uvecani prikaz","description":"Fotografija donje strane fronda paprati sa smedjim tackicama (sorusima). Uvecani prikaz sorusa sa sporangijama.","type":"photo","keywords":["sorusi","frond","paprat","sporangije","smedje tackice"],"crop":[35,5,30,40]},
  ],
  "definitions": [
    ("Rastavici","rastavici","Rastavici (Equisetophyta) su vaskularne biljke bez semena sa clankovitim stabljikama, prslenastim granama i silicijumom u stablima. Razmnozavaju se sporama iz strobilusa.","Rastavici imaju cudno clankovito stablo sa granama u prstenovima. Hrapavi su jer sadrze silicijum.","vaskularne biljke,biljke bez semena,strobilus,spore,silicijum,Equisetophyta"),
    ("Protalijum","protalijum","Protalijum je gametofit paprati — sitan, srcolikog oblika, velicine nokta. Nosi anteridije i arhegonija. Spermatozoidima treba voda.","Protalijum je sitan gametofit paprati koji izgleda kao zeleno srcice velicine nokta.","paprat,gametofit,anteridije,arhegonija,razmnozavanje,srcoliki"),
  ],
},

# ── IMAGE 1 (id=1): "Vezba: Biljke bez semena" pp.136-137 ───────────
{
  "image_id": 1,
  "title": "Vezba — Biljke bez semena (klasifikacija i pitanja)",
  "description": "Klasifikaciono stablo biljaka, vezbanje, pitanja o vaskularnom tkivu, gametofit/sporofit, bioloska raznovrsnost.",
  "sections": [
    {"type":"info","title":"Klasifikacija biljaka — stablo","content":"Biljke se dele na: Alge | Mahovine | Papratnjace (Precice, Rastavici, Prave paprati) | Biljke sa semenom (Goloseemenice, Skrivenosemenice/cvetnice). Vaskularne biljke su sve osim mahovine.","keywords":["klasifikacija","alge","mahovine","papratnjace","precice","rastavici","paprati","goloseemenice","skrivenosemenice"]},
    {"type":"exercise","title":"Pitanja za vezbu","content":"1. Objasnite prednosti vaskularnog tkiva za biljke na kopnu. 2. Navedite grupu biljaka sa dominantnom gametofit generacijom (mahovine). 3. Kod kojih biljaka je sporofit generacija manja od gametofit? (mahovine). 4. Sta je strobilus i u cemu se razlikuje od ploda?","keywords":["vezba","vaskularno tkivo","gametofit","sporofit","strobilus","plod"]},
    {"type":"info","title":"Prednosti vaskularnog tkiva","content":"Vaskularne biljke su mnogo rasprostranjenije od nevaskularnih jer vaskularno tkivo omogucava efikasan transport vode i minerala, porastu vece i nastane vecu biolosku raznovrsnost.","keywords":["vaskularne biljke","transport","voda","biodiverzitet","kopno"]},
  ],
  "illustrations": [
    {"title":"Klasifikaciono stablo biljaka","description":"Dijagram klasifikacije biljaka u obliku stabla: Biljke se granaju na Alge, Mahovine, Papratnjace (sa podgrupama: Precice, Rastavici, Prave paprati) i Biljke sa semenom (Goloseemenice, Skrivenosemenice).","type":"classification","keywords":["klasifikacija","stablo","alge","mahovine","papratnjace","goloseemenice","skrivenosemenice"],"crop":[2,5,96,50]},
    {"title":"Razliciti tipovi biljaka — fotografije","description":"Fotografije predstavnika razlicitih grupa biljaka: paprat (zeleni frondovi), rastavic (clankovito stablo), mahovine (zeleni tepih), precice (male biljke sa strobilusom), bor (cetinar/goloseemenica), cvetnica (skrivenosemenica).","type":"photo","keywords":["paprat","rastavic","mahovine","precice","bor","goloseemenice","skrivenosemenice","cetinar"],"crop":[2,55,96,42]},
  ],
  "definitions": [
    ("Biljke bez semena","biljke bez semena","Biljke bez semena se razmnozavaju sporama. Dele se na nevaskularne (mahovine) i vaskularne (paprati, precice, rastavici). Evoluciono starije od semenica.","Biljke bez semena ne prave seme vec spore. Spermatozoidima treba vlaga. Tu spadaju mahovine, paprati, precice i rastavici.","spore,mahovine,paprati,precice,rastavici,vaskularne biljke,nevaskularne"),
    ("Papratnjace","papratnjace","Papratnjace su vaskularne biljke bez semena — obuhvataju paprati, precice i rastavice. Razmnozavaju se sporama. Imaju pravo korenje, stabljiku i listove.","Papratnjace su grupa sa provodnim tkivom ali bez semena. Paprati, precice i rastavici.","paprati,precice,rastavici,spore,vaskularne biljke,biljke bez semena"),
  ],
},
]

# ═══════════════════════════════════════════════════════════════════════════
# POPULATE FUNCTION
# ═══════════════════════════════════════════════════════════════════════════

def populate():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    # Clear old image-derived data
    db.execute("DELETE FROM sections")
    db.execute("DELETE FROM illustrations")
    db.execute("DELETE FROM knowledge_base")
    # Clear image-linked definitions
    rows = db.execute("""
        SELECT DISTINCT d.id FROM definitions d
        JOIN definition_images di ON d.id = di.definition_id
        WHERE d.document_id IS NULL
    """).fetchall()
    for row in rows:
        db.execute("DELETE FROM related_terms WHERE definition_id=?", (row[0],))
        db.execute("DELETE FROM definition_images WHERE definition_id=?", (row[0],))
        db.execute("DELETE FROM definitions WHERE id=?", (row[0],))
    db.commit()

    total_sections = 0
    total_illustrations = 0
    total_defs = 0

    for img in IMAGES:
        image_id = img["image_id"]
        print(f"Processing image {image_id}: {img['title']}")

        # Compile full OCR text from all sections
        full_text = "\n\n".join(s["title"] + "\n" + s["content"] for s in img["sections"])

        # 1. Update image text & description
        db.execute("UPDATE images SET image_text=?, description=? WHERE id=?",
                    (full_text, img["description"], image_id))

        # 2. Knowledge base entry
        all_keywords = set()
        for s in img["sections"]:
            all_keywords.update(s.get("keywords", []))
        for il in img.get("illustrations", []):
            all_keywords.update(il.get("keywords", []))
        db.execute("""INSERT OR REPLACE INTO knowledge_base
            (image_id, title, extracted_text, description, bold_terms) VALUES (?,?,?,?,?)""",
            (image_id, img["title"], full_text, img["description"],
             json.dumps(sorted(all_keywords), ensure_ascii=False)))

        # 3. Granular SECTIONS
        for i, sec in enumerate(img["sections"]):
            db.execute("""INSERT INTO sections
                (image_id, section_type, title, content, keywords, order_num) VALUES (?,?,?,?,?,?)""",
                (image_id, sec["type"], sec["title"], sec["content"],
                 json.dumps(sec.get("keywords", []), ensure_ascii=False), i))
            total_sections += 1

        # 4. ILLUSTRATIONS (with crop coordinates)
        for il in img.get("illustrations", []):
            crop = il.get("crop", [0, 0, 100, 100])
            db.execute("""INSERT INTO illustrations
                (image_id, title, description, keywords, illustration_type, crop_x, crop_y, crop_w, crop_h) VALUES (?,?,?,?,?,?,?,?,?)""",
                (image_id, il["title"], il["description"],
                 json.dumps(il.get("keywords", []), ensure_ascii=False),
                 il.get("type", "diagram"),
                 crop[0], crop[1], crop[2], crop[3]))
            total_illustrations += 1

        # 5. DEFINITIONS with keywords
        for term, term_lower, definition, explanation, related_str in img["definitions"]:
            existing = db.execute("SELECT id FROM definitions WHERE term_lower=?", (term_lower,)).fetchone()
            if existing:
                db.execute("UPDATE definitions SET definition=?, explanation=? WHERE id=?",
                           (definition, explanation, existing[0]))
                def_id = existing[0]
                link = db.execute("SELECT id FROM definition_images WHERE definition_id=? AND image_id=?",
                                  (def_id, image_id)).fetchone()
                if not link:
                    db.execute("INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                               (def_id, image_id))
            else:
                cur = db.execute("""INSERT INTO definitions
                    (term, term_lower, definition, explanation, document_id, page_numbers)
                    VALUES (?,?,?,?,?,?)""",
                    (term, term_lower, definition, explanation, None, json.dumps([])))
                def_id = cur.lastrowid
                db.execute("INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                           (def_id, image_id))
                total_defs += 1

            # Related terms (keywords)
            db.execute("DELETE FROM related_terms WHERE definition_id=?", (def_id,))
            for rt in related_str.split(","):
                rt = rt.strip()
                if rt:
                    db.execute("INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)",
                               (def_id, rt))

    db.commit()

    # Summary
    tot_defs = db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0]
    tot_sec = db.execute("SELECT COUNT(*) FROM sections").fetchone()[0]
    tot_ill = db.execute("SELECT COUNT(*) FROM illustrations").fetchone()[0]
    tot_kb = db.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0]
    tot_links = db.execute("SELECT COUNT(*) FROM definition_images").fetchone()[0]
    tot_syn = db.execute("SELECT COUNT(*) FROM synonyms").fetchone()[0]

    print(f"\n{'='*50}")
    print(f"GRANULAR POPULATE COMPLETE")
    print(f"{'='*50}")
    print(f"  Sections:       {tot_sec}")
    print(f"  Illustrations:  {tot_ill}")
    print(f"  New definitions:{total_defs}")
    print(f"  Total defs:     {tot_defs}")
    print(f"  KB entries:     {tot_kb}")
    print(f"  Def-Image links:{tot_links}")
    print(f"  Synonyms:       {tot_syn}")
    print(f"{'='*50}")
    db.close()

if __name__ == "__main__":
    populate()
