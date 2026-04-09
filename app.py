import os
import io
import json
import re
import sqlite3
import base64
from pathlib import Path

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_file
from PIL import Image as PILImage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Load .env file
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"), override=True)

app = Flask(__name__)
app.secret_key = "biology-search-secret-key-2026"

os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
CLIENT_SECRETS_FILE = "credentials.json"
BIOLOGY_FOLDER_NAME = "biologija"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biology.db")


# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drive_id TEXT UNIQUE,
            name TEXT,
            mime_type TEXT,
            text_content TEXT,
            page_count INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS document_pages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER,
            page_number INTEGER,
            text_content TEXT,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        );
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drive_id TEXT UNIQUE,
            name TEXT,
            mime_type TEXT,
            image_data BLOB,
            image_text TEXT DEFAULT '',
            description TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS definitions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            term TEXT,
            term_lower TEXT,
            definition TEXT,
            explanation TEXT,
            document_id INTEGER,
            page_numbers TEXT,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        );
        CREATE TABLE IF NOT EXISTS definition_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            definition_id INTEGER,
            image_id INTEGER,
            FOREIGN KEY (definition_id) REFERENCES definitions(id),
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS related_terms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            definition_id INTEGER,
            related_term TEXT,
            FOREIGN KEY (definition_id) REFERENCES definitions(id)
        );
        CREATE INDEX IF NOT EXISTS idx_term_lower ON definitions(term_lower);
        CREATE TABLE IF NOT EXISTS knowledge_base (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER UNIQUE,
            title TEXT,
            extracted_text TEXT,
            description TEXT,
            bold_terms TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS sections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER,
            section_type TEXT DEFAULT 'info',
            title TEXT,
            content TEXT,
            keywords TEXT DEFAULT '[]',
            order_num INTEGER DEFAULT 0,
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS illustrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER,
            title TEXT,
            description TEXT,
            keywords TEXT DEFAULT '[]',
            illustration_type TEXT DEFAULT 'diagram',
            crop_x REAL DEFAULT 0,
            crop_y REAL DEFAULT 0,
            crop_w REAL DEFAULT 100,
            crop_h REAL DEFAULT 100,
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS synonyms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            term TEXT,
            synonym TEXT,
            context TEXT DEFAULT ''
        );
        CREATE INDEX IF NOT EXISTS idx_synonyms_term ON synonyms(term);
        CREATE INDEX IF NOT EXISTS idx_synonyms_synonym ON synonyms(synonym);
        CREATE INDEX IF NOT EXISTS idx_sections_image ON sections(image_id);
        CREATE INDEX IF NOT EXISTS idx_illustrations_image ON illustrations(image_id);
    """)
    # Add columns if they don't exist (for existing databases)
    try:
        db.execute("ALTER TABLE images ADD COLUMN image_text TEXT DEFAULT ''")
    except Exception:
        pass
    try:
        db.execute("ALTER TABLE images ADD COLUMN description TEXT DEFAULT ''")
    except Exception:
        pass
    db.execute("CREATE INDEX IF NOT EXISTS idx_image_text ON images(image_text)")
    # Add crop columns to illustrations if they don't exist
    for col in ["crop_x REAL DEFAULT 0", "crop_y REAL DEFAULT 0", "crop_w REAL DEFAULT 100", "crop_h REAL DEFAULT 100"]:
        try:
            db.execute(f"ALTER TABLE illustrations ADD COLUMN {col}")
        except Exception:
            pass

    # Seed synonyms if empty
    syn_count = db.execute("SELECT COUNT(*) FROM synonyms").fetchone()[0]
    if syn_count == 0:
        _seed_synonyms(db)

    db.commit()
    db.close()


def _seed_biology_dictionary(db):
    """Populate DB with built-in Serbian biology definitions."""
    terms = [
        ("Celija", "celija", "Celija je osnovna strukturna i funkcionalna jedinica svih zivih organizama. Sastoji se od celijske membrane, citoplazme i genetskog materijala (DNK). Postoje prokaritoske (bez jedra) i eukariotske (sa jedrom) celije.", "Celija je kao mala fabrika — svaki deo ima svoju ulogu. Membrana je zid, jedro je kontrolni centar, a citoplazma je prostor gde se sve desava.", "celijska membrana,jedro,citoplazma,organele,prokarioti,eukarioti"),
        ("Mitoza", "mitoza", "Mitoza je proces deobe celije u kome jedna celija proizvodi dve genetski identicne cerke celije. Odvija se u cetiri faze: profaza, metafaza, anafaza i telofaza. Mitoza je vazna za rast, razvoj i obnavljanje tkiva.", "Zamisi da fotokopiras knjigu — dobijes dve iste kopije. Tako i celija pravi svoju kopiju kroz mitozu. Koristi se za rast tela i zarastanje rana.", "deoba celije,profaza,metafaza,anafaza,telofaza,hromozomi"),
        ("Mejoza", "mejoza", "Mejoza je specijalni tip celijske deobe koji proizvodi cetiri polne celije (gamete) sa upola manje hromozoma. Sastoji se od dve uzastopne deobe: mejoza I i mejoza II. Omogucava genetsku raznovrsnost.", "Mejoza pravi polne celije (jajne celije i spermatozoide). Za razliku od mitoze, ovde se broj hromozoma prepolovljuje i nastaju 4 razlicite celije.", "polne celije,gameti,hromozomi,genetska raznovrsnost,crossing over"),
        ("DNK", "dnk", "Dezoksiribonukleinska kiselina (DNK) je molekul koji nosi genetske informacije svih zivih organizama. Ima strukturu dvostruke zavojnice (double helix). Sastoji se od nukleotida koji sadrze baze: adenin, timin, guanin i citozin.", "DNK je kao recept za pravljenje organizma. Svaka celija u tvom telu sadrzi isti DNK, ali razlicite celije citaju razlicite delove tog recepta.", "genetika,geni,hromozomi,nukleotidi,replikacija,RNK"),
        ("RNK", "rnk", "Ribonukleinska kiselina (RNK) je molekul koji ucestvuje u prenosenju genetskih informacija iz DNK i sintezi proteina. Postoji vise tipova: iRNK (informaciona), tRNK (transportna) i rRNK (ribozomalna).", "RNK je kao kurir koji prenosi poruke iz DNK (koji je u jedru) do ribozoma (koji prave proteine). Bez RNK, celija ne bi mogla da napravi proteine.", "iRNK,tRNK,rRNK,transkripcija,translacija,proteini"),
        ("Fotosinteza", "fotosinteza", "Fotosinteza je proces kojim biljke, alge i neke bakterije koriste suncevo svetlo, ugljen-dioksid i vodu da proizvedu glukozu i kiseonik. Odvija se u hloroplastima, posebno u tilakoidima i stromi.", "Biljke koriste sunce kao izvor energije da naprave hranu (secer) od vode i vazduha. Usput oslobadjaju kiseonik koji mi udisemo. Bez fotosinteze, ne bi bilo zivota na Zemlji.", "hloroplast,hlorofil,svetla faza,Kalvinov ciklus,glukoza,kiseonik"),
        ("Celijska membrana", "celijska membrana", "Celijska membrana (plazma membrana) je tanak, fleksibilan sloj koji okruzuje svaku celiju. Sastoji se od fosfolipidnog dvosloja sa ugradjenim proteinima. Kontrolise sta ulazi u celiju i sta izlazi iz nje.", "Celijska membrana je kao cuvar na kapiji — odlucuje ko moze da udje, a ko ne. Napravljena je od masti (fosfolipida) i proteina.", "fosfolipidi,proteini,semipermeabilnost,transport,difuzija,osmoza"),
        ("Jedro", "jedro", "Jedro (nukleus) je organela koja sadrzi DNK i kontrolise sve aktivnosti celije. Okruzeno je jedarnom membranom sa porama. Unutar jedra se nalazi jedarce (nukleolus) gde se stvaraju ribozomi.", "Jedro je mozak celije — sadrzi sve instrukcije (DNK) i kontrolise sta celija radi. Kao direktor u fabrici koji daje naredbe.", "nukleus,jedarna membrana,nukleolus,hromatin,DNK"),
        ("Hromozomi", "hromozomi", "Hromozomi su strukture napravljene od DNK i proteina (histona) koje nose gene. Covek ima 46 hromozoma (23 para). Tokom celijske deobe, DNK se pakuje u vidljive hromozome.", "Hromozomi su kao fascikle u kojima su organizovani svi recepti (geni). Imas 46 fascikli — 23 od mame i 23 od tate.", "geni,DNK,histoni,kariotip,diploidan,haploidan"),
        ("Geni", "geni", "Gen je deo DNK koji nosi uputstvo za sintezu jednog proteina ili funkcionalne RNK. Geni odredjuju nasledne osobine organizma kao sto su boja ociju, krvna grupa i visina.", "Gen je kao jedan recept u velikoj kuvarskoj knjizi (DNK). Svaki gen daje uputstvo za pravljenje jednog proteina koji odredjuje neku osobinu.", "DNK,nasledjivanje,aleli,genotip,fenotip,mutacija"),
        ("Enzimi", "enzimi", "Enzimi su bioloski katalizatori — proteini koji ubrzavaju hemijske reakcije u celiji bez da se sami trose. Svaki enzim je specifican za odredjenu reakciju. Rade po principu kljuc-brava.", "Enzimi su kao radnici u fabrici — svaki ima svoj poseban posao i ubrzava ga milionima puta. Bez enzima, reakcije u telu bi bile previse spore.", "katalizatori,proteini,supstrat,aktivno mesto,inhibitori"),
        ("Proteini", "proteini", "Proteini su makromolekuli gradjeni od aminokiselina povezanih peptidnim vezama. Imaju mnogostruke funkcije: strukturnu, enzimatsku, transportnu, odbrambenu. Postoji 20 razlicitih aminokiselina.", "Proteini su gradivni materijal tela. Kao cigla za kucu — grade mislice, kozu, kosu, ali takodje rade kao enzimi i antitela.", "aminokiseline,peptidna veza,strukturni proteini,enzimi,antitela"),
        ("Celularno disanje", "celularno disanje", "Celularno disanje je proces razgradnje glukoze uz pomoc kiseonika radi dobijanja energije (ATP). Odvija se u tri faze: glikoliza, Krebsov ciklus i oksidativna fosforilacija. Desava se u mitohondrijama.", "Celularno disanje je suprotno od fotosinteze — celija sagoreva secer da dobije energiju. Kao sto auto sagoreva benzin da bi se kretao.", "ATP,glikoliza,Krebsov ciklus,mitohondrije,kiseonik,glukoza"),
        ("Mitohondrije", "mitohondrije", "Mitohondrije su organele u kojima se odvija celularno disanje i proizvodi ATP (energetska valuta celije). Imaju dvostruku membranu — spoljasnju i unutrasnju sa kristama. Imaju sopstvenu DNK.", "Mitohondrije su elektrane celije — proizvode energiju (ATP) koju celija koristi za sve aktivnosti. Sto je celija aktivnija, vise mitohondrija ima.", "ATP,celularno disanje,energija,kriste,oksidativna fosforilacija"),
        ("Hloroplast", "hloroplast", "Hloroplast je organela u biljnim celijama gde se odvija fotosinteza. Sadrzi zeleni pigment hlorofil koji apsorbuje suncevo svetlo. Ima tilakoide (gde se odvija svetla faza) i stromu (gde se odvija tamna faza).", "Hloroplast je solarna plocha celije — hvata suncevu svetlost i pretvara je u hemijsku energiju. Zato su biljke zelene — hlorofil u hloroplastima daje zelenu boju.", "fotosinteza,hlorofil,tilakoidi,stroma,biljne celije"),
        ("Osmoza", "osmoza", "Osmoza je pasivni transport vode kroz semipermeabilnu membranu iz rastvora manje koncentracije u rastvor vece koncentracije rastvorenih materija. Ne zahteva energiju.", "Zamisi da stavis suvu sundjer u vodu — sundjer upija vodu. Slicno, celija upija ili gubi vodu kroz membranu zavisno od koncentracije.", "difuzija,semipermeabilna membrana,hipertonicni rastvor,hipotonicni rastvor,turgor"),
        ("Difuzija", "difuzija", "Difuzija je kretanje cestica iz oblasti vece koncentracije u oblast manje koncentracije. To je pasivan proces koji ne zahteva energiju. Primer: sirenje mirisa parfema po sobi.", "Kad otvopis flasu parfema, miris se siri po sobi — to je difuzija. Cestice se krecu od mesta gde ih ima vise ka mestu gde ih ima manje.", "osmoza,koncentracijski gradijent,pasivni transport,celijska membrana"),
        ("Ekosistem", "ekosistem", "Ekosistem je zajednica zivih organizama (biocenoze) i njihovog neorganskog okruzenja (biotopa) koji su medjusobno povezani protocima energije i kruzenjem materije.", "Ekosistem je kao grad — svako ima svoju ulogu. Biljke prave hranu, zivotinje je jedu, bakterije razgradjuju ostatke. Svi zavise jedni od drugih.", "biocenoza,biotop,producenti,konzumenti,reducenti,lancprehrambeni lanac"),
        ("Evolucija", "evolucija", "Evolucija je proces postepene promene naslednih osobina populacija organizama tokom generacija. Carls Darvin je predlozio teoriju prirodne selekcije kao glavni mehanizam evolucije.", "Evolucija je kao igra u kojoj priroda bira najbolje prilagodjenesorganizme. Tokom miliona godina, vrste se menjaju i prilagodjavaju okruzenju.", "prirodna selekcija,adaptacija,mutacija,Darvin,specijacija,fosilni zapis"),
        ("Nasledjivanje", "nasledjivanje", "Nasledjivanje je prenos genetskih informacija sa roditelja na potomke. Gregor Mendel je otkrio osnovne zakone nasledjivanja proucavajuci grasak. Osobine se nasledjuju putem gena.", "Zasto lices na roditelje? Zato sto si nasledio gene od mame i tate. Svaki roditelj ti daje pola svojih gena, pa imas mesavinu njihovih osobina.", "Mendel,geni,aleli,dominantno,recesivno,genotip,fenotip"),
        ("Tkiva", "tkiva", "Tkiva su grupe slicnih celija koje zajedno obavljaju odredjenu funkciju. Postoje cetiri osnovna tipa tkiva: epitelijalno, vezivno, misicno i nervno tkivo.", "Kao sto se cigle slazes u zid, celije se grupisu u tkiva. Svako tkivo ima svoj posao — misicno za kretanje, nervno za signale, epitelijalno za zastitu.", "epitelijalno tkivo,vezivno tkivo,misicno tkivo,nervno tkivo,organi"),
        ("Organi", "organi", "Organ je struktura sastavljena od dva ili vise tkiva koja zajedno obavljaju specificnu funkciju. Primeri organa su srce, pluca, mozak, jetra, bubrezi.", "Organ je kao odeljenje u fabrici — svako odeljenje (organ) ima poseban zadatak. Srce pumpa krv, pluca razmenjuju gasove, mozak kontrolise sve.", "tkiva,organski sistemi,srce,pluca,mozak,jetra"),
        ("Krvotok", "krvotok", "Krvotok (kardiovaskularni sistem) je sistem koji transportuje krv kroz telo pomocu srca i krvnih sudova (arterije, vene, kapilari). Prenosi kiseonik, hranljive materije i odnosi otpadne produkte.", "Krvotok je kao autoput u telu — krv je kamion koji donosi kiseonik i hranu svakoj celiji i odnosi smece. Srce je pumpa koja pokrece sve.", "srce,arterije,vene,kapilari,eritrociti,hemoglobin"),
        ("Nervni sistem", "nervni sistem", "Nervni sistem je sistem organa koji koordinise aktivnosti tela primanjem, prenosenjem i obradom nervnih impulsa. Sastoji se od centralnog (mozak i kicmena mozdina) i perifernog nervnog sistema.", "Nervni sistem je kao internet u telu — prenosi poruke munjevitom brzinom. Mozak je server, nervi su kablovi, a celije tela su kompjuteri koji primaju signale.", "mozak,kicmena mozdina,neuroni,sinapsa,nervni impuls,reflex"),
        ("Hormoni", "hormoni", "Hormoni su hemijski glasnici koje proizvode endokrine zlezde i koji se krvlju prenose do ciljnih organa gde regulisu razlicite funkcije tela. Primeri: insulin, adrenalin, tiroksin.", "Hormoni su kao SMS poruke u telu — zlezde ih salju kroz krv, a organi ih citaju i reaguju. Insulin regulise secer, adrenalin te priprema za akciju.", "endokrini sistem,insulin,adrenalin,tiroksin,hipofiza,zlezde"),
        ("Imunitet", "imunitet", "Imunitet je sposobnost organizma da se brani od patogena (bakterija, virusa, parazita). Postoji urodjeni (nespecificni) i steceni (specificni) imunitet. Kljucnu ulogu igraju bela krvna zrnca.", "Imunitet je vojska tvog tela. Bela krvna zrnca su vojnici koji prepoznaju i unistavaaju neprijatelje (viruse, bakterije). Vakcine treniraju tu vojsku unapred.", "antitela,leukociti,limfociti,vakcina,antigen,alergija"),
        ("Bakterije", "bakterije", "Bakterije su jednocelijski prokarioti bez pravog jedra. Mogu biti korisne (probiotici, razgradnja) ili stetne (uzrocnici bolesti). Razmnozavaju se binarnom deobom veoma brzo.", "Bakterije su najjednostavniji zivi organizmi — nemaju jedro i mnogo su manje od nasih celija. Neke su korisne (u jogurtu), a neke izazivaju bolesti.", "prokarioti,binarna deoba,antibiotici,patogeni,probiotici"),
        ("Virusi", "virusi", "Virusi su necelijeski infektivni agensi koji se mogu razmnozavati samo unutar zive celije domacina. Sastoje se od genetskog materijala (DNK ili RNK) okruzenog proteinskim omotacem (kapsidom).", "Virusi su kao kompjuterski virusi — ne mogu nista sami, ali kad udju u celiju, preuzimaju kontrolu i primoravaju je da pravi kopije virusa. Zato nas razboljevamo.", "kapsid,infekcija,vakcina,pandemija,retrovirus,bakteriofag"),
        ("Ekologija", "ekologija", "Ekologija je nauka koja proucava odnose izmedju zivih organizama i njihovog okruzenja. Bavi se ekosistemima, populacijama, zajednicama i protocima energije u prirodi.", "Ekologija proucava kako ziva bica zive zajedno i kako uticu jedni na druge i na okruzenje. Kao da proucavas pravila jednog velikog grada prirode.", "ekosistem,populacija,biocenoza,biotop,biodiverzitet,zagadjenje"),
        ("Fotosinteza svetla faza", "fotosinteza svetla faza", "Svetla faza fotosinteze se odvija u tilakoidima hloroplasta. Sunceva svetlost se koristi za razlaganje vode (fotolizu), proizvodnju ATP-a i NADPH, i oslobadjanje kiseonika.", "U svetloj fazi, hlorofil hvata suncevu energiju i koristi je da razlozi vodu. Od toga dobija energiju (ATP) i 'punjac' (NADPH), a kiseonik se oslobadja.", "tilakoidi,hlorofil,fotoliza,ATP,NADPH,fotosistem"),
        ("Fotosinteza tamna faza", "fotosinteza tamna faza", "Tamna faza (Kalvinov ciklus) se odvija u stromi hloroplasta. Koristi ATP i NADPH iz svetle faze da fiksira CO2 i proizvede glukozu. Ne zahteva direktno svetlost.", "U tamnoj fazi, celija koristi energiju iz svetle faze da 'uhvati' ugljen-dioksid iz vazduha i napravi secer (glukozu). Kao da od vazduha pravi hranu.", "Kalvinov ciklus,stroma,fiksacija CO2,glukoza,RuBisCO"),
        ("Genetski kod", "genetski kod", "Genetski kod je skup pravila po kojima se informacija zapisana u DNK/RNK prevodi u proteine. Triplet nukleotida (kodon) kodira jednu aminokiselinu. Kod je univerzalan za gotovo sve organizme.", "Genetski kod je jezik celije — svake tri 'slova' (nukleotida) u DNK znace jednu aminokiselinu. Kao Morzeova azbuka, ali za pravljenje proteina.", "kodon,aminokiseline,transkripcija,translacija,univerzalnost koda"),
        # --- Biljke ---
        ("Paprat", "paprat", "Paprati (Pteridophyta) su vaskularne biljke bez semena koje se razmnozavaju sporama. Imaju prave korene, stabljiku i listove (frondove). Spadaju u najstarije kopnene biljke — postoje vise od 350 miliona godina.", "Paprati su biljke koje neces videti da cvetaju jer nemaju cvetove ni seme. Umesto toga, na nalichju listova imaju smedje tackice (soruse) pune spora kojima se razmnozavaju. Vole vlazna i senkovita mesta.", "spore,vaskularno tkivo,frond,sorus,razmnozavanje,biljke bez semena,pteridofite"),
        ("Mahovine", "mahovine", "Mahovine (Bryophyta) su male nevaskularne biljke koje nemaju pravo korenje, stabljiku ni listove. Razmnozavaju se sporama i zahtevaju vodu za oplodnju. Spadaju u najjednostavnije kopnene biljke.", "Mahovine su one male zelene 'tepih' biljke koje rastu na vlaznim stenama i drvecima. Nemaju korene ni cevasti sistem — upijaju vodu celom povrsinom kao sundjer.", "nevaskularne biljke,spore,gametofit,sporofit,rizoid,vlazna stanista"),
        ("Seme", "seme", "Seme je reproduktivna struktura biljaka semenica. Sadrzi embrion, zalihe hrane (endosperm) i zastitu omotac (semenjaca). Omogucava biljkama da se razmnozavaju i prezive nepovoljne uslove.", "Seme je kao paketik za prezivljavanje — unutra je beba biljka (embrion) sa zalihama hrane, zastitena omotacem. Kad uslovi budu dobri, klija i izrasta nova biljka.", "embrion,endosperm,semenjaca,klijanje,semenice,goloseemnice,skrivenosemenice"),
        ("Cvet", "cvet", "Cvet je reproduktivni organ skrivenosemenica (Angiospermae). Sastoji se od casice (sepala), krunice (petala), prasnika (muski deo) i tucka (zenski deo). Sluzi za oprashivanje i stvaranje ploda.", "Cvet je zapravo organ za razmnozavanje biljke. Prasnici prave polen (kao spermatozoidi), a tucak sadrzi jajne celije. Kad polen dodje na tucak, nastaje plod sa semenom.", "oprashivanje,polen,tucak,prasnik,petale,plod,skrivenosemenice"),
        ("Koren", "koren", "Koren je podzemni organ biljke koji sluzi za ucvrscivanje u zemljiste i upijanje vode i mineralnih materija. Moze biti glavni (osovinski) ili razgranat (zilicast).", "Koren je sidro i usta biljke u jednom — drzi biljku na mestu i upija vodu i hranu iz zemlje. Neki koreni (sargarepa, cvekla) skladiste hranu.", "apsorpcija,korenov sistem,korenove dlacice,minerali,voda,zemljiste"),
        ("Stablo", "stablo", "Stablo (stabljika) je nadzemni osovinski organ biljke koji nosi listove, cvetove i plodove. Kroz stabljiku se provode voda i minerali navis (ksilem) i organske materije nize (floem).", "Stabljika je kao autoput biljke — kroz nju putuje voda od korena do listova i hrana od listova do celog tela biljke.", "ksilem,floem,provodne snopice,nodusi,internodije,rast"),
        ("List", "list", "List je biljni organ specijalizovan za fotosintezu. Sastoji se od lisne plojke, peteljke i osnove. Sadrzi hloroplaste u mezofilnim celijama i stome za razmenu gasova.", "List je solarna ploca biljke — hvata sunce i pravi hranu. Ima male rupice (stome) kroz koje 'dise' — upija CO2 i izbacuje kiseonik i vodu.", "fotosinteza,hloroplast,stome,transpiracija,lisna plojka,mezofil"),
        ("Stome", "stome", "Stome su mikroskopski otvori na povrsini lista okruzeni celijama zatvaracicama. Regulisu razmenu gasova (CO2 i O2) i transpiraciju (gubitak vode). Vecina biljaka ima stome na donjoj strani lista.", "Stome su kao mala vrata na listovima — otvaraju se da puste CO2 unutra za fotosintezu i ispuste kiseonik i vodu napolje. Nocu se zatvaraju.", "transpiracija,razmena gasova,celije zatvaracice,fotosinteza,list"),
        ("Oprashivanje", "oprashivanje", "Oprashivanje je prenos polena sa prasnika na zigove tucka. Moze biti samooprashivanje ili unakrsno oprashivanje (pomocu vetra, insekata, ptica, vode).", "Oprashivanje je kad polen sa jednog cveta dodje na drugi — insekti, vetar ili ptice to rade. To je prvi korak da biljka napravi plod i seme.", "polen,prasnik,tucak,insekti,vetar,plod,seme,cvet"),
        ("Transpiracija", "transpiracija", "Transpiracija je proces isparavanja vode sa povrsine biljke, uglavnom kroz stome listova. Pogoni transport vode od korena do listova i hladi biljku.", "Transpiracija je kad biljka 'znoji se' — ispusta vodu kroz listove. To vuce novu vodu iz korena navise, kao kad pije slamcicu. Takodje hladi biljku.", "stome,isparavanje,voda,koren,list,provodne snopice"),
        # --- Zivotinje i sistemi ---
        ("Kraljeznjaici", "kraljeznjaci", "Kraljeznjaici (Vertebrata) su zivotinje koje imaju kicmeni stub. Dele se na pet klasa: ribe, vodozemce, gmizavce, ptice i sisare. Imaju unutrasnji kostur i razvijen nervni sistem.", "Kraljeznjaici su zivotinje sa kicmom — od riba do ljudi. Kicmeni stub stiti kicmenu mozdinu i daje oslonac telu. Ti si takodje kraljeznjak!", "kicmeni stub,ribe,vodozemci,gmizavci,ptice,sisari,kostur"),
        ("Beskicmenjaci", "beskicmenjaci", "Beskicmenjaci su zivotinje bez kicmenog stuba. Cine preko 95% svih zivotinjskih vrsta. Ukljucuju insekte, pauke, crve, mekusce, sundjeraste i bodljokozce.", "Beskicmenjaci su ogromna grupa zivotinja bez kicme — od mrava i bubasvaba do hobotnica i meduza. Ima ih mnogo vise vrsta nego kraljeznnjaka.", "insekti,mekusci,crvi,zglavkari,bodljokosci,sundjeri"),
        ("Ribe", "ribe", "Ribe su vodeni kraljeznjaci koji disu skrgama i imaju peraja za kretanje. Vecina je hladnokrvna (ektotermna). Dele se na kostaljke i hrskavicave ribe (ajkule, raze).", "Ribe zive u vodi i disu skrgama — voda prolazi preko skrga i kiseonik ulazi u krv. Vecina polaze jaja, a temperatura tela im zavisi od okoline.", "skrge,peraja,hladnokrvne,kostaljke,hrskavicave,vodeni kraljeznjaci"),
        ("Vodozemci", "vodozemci", "Vodozemci (Amphibia) su kraljeznjaci koji provode deo zivota u vodi, a deo na kopnu. Ukljucuju zabe, dazdevnjake i moreuzove. Prolaze kroz metamorfozu (punoglavac -> odrasla jedinka).", "Vodozemci su zivotinje poput zaba koje se radjaju u vodi kao punoglavci, pa se transformisu u odrasle oblike koji zive na kopnu. Disu i plucima i kozom.", "metamorfoza,zabe,dazdevnjaci,punoglavac,pluca,koza,amfibije"),
        ("Gmizavci", "gmizavci", "Gmizavci (Reptilia) su hladnokrvni kraljeznjaci sa suvom kozom prekrivenom krljustima. Ukljucuju zmije, gustere, kornjace i krokodile. Polazu jaja sa ljuskom na kopnu.", "Gmizavci su zivotinje sa ljuspama — zmije, gusteri, kornjace. Za razliku od vodozemaca, ne moraju u vodu da polazu jaja jer jaja imaju zastitu ljusku.", "ljuspe,jaja,zmije,gusteri,kornjace,krokodili,hladnokrvni"),
        ("Ptice", "ptice", "Ptice (Aves) su toplokrvni kraljeznjaci sa perjem, kljunom bez zuba i prednjim udovima prilagodjenim za letenje. Polazu jaja sa tvrdom ljuskom i imaju veoma efikasan respiratorni sistem.", "Ptice su jedine zivotinje sa perjem. Perje ih greje i omogucava letenje. Imaju suplje kosti koje su laksse, i veoma efikasna pluca za dovoljno kiseonika tokom leta.", "perje,letenje,kljun,toplokrvne,jaja,suplje kosti,ptica"),
        ("Sisari", "sisari", "Sisari (Mammalia) su toplokrvni kraljeznjaci koji imaju dlaku, mlechne zlezde za hranjenje mladunaca i veoma razvijen mozak. Vecina radja zive mladunce (osim kljunara).", "Sisari su grupa u koju spadamo i mi — imamo dlaku, mama hrani bebe mlekom, i imamo najrazvijeniji mozak. Od miseva do kitova, svi su sisari.", "mlecne zlezde,dlaka,toplokrvni,placenta,mozak,kljunari"),
        ("Disanje", "disanje", "Disanje (respiracija) je proces razmene gasova — unosa kiseonika i izbacivanja ugljen-dioksida. Kod coveka se odvija u plucima gde se u alveolama vrsi razmena gasova izmedju vazduha i krvi.", "Kad udahnes, kiseonik ulazi u pluca i prelazi u krv. Krv ga nosi do celija koje ga koriste za energiju, a vracaju ugljen-dioksid koji izdahnes.", "pluca,alveole,dijafragma,kiseonik,ugljen-dioksid,razmena gasova"),
        ("Varenje", "varenje", "Varenje (digestija) je proces razlaganja hrane na jednostavne molekule koje telo moze da apsorbuje. Sistem za varenje se sastoji od usne duplje, jednjaka, zeluca, tankog i debelog creva.", "Varenje je kao fabrika za reciklazu hrane — usta secka, zeludac mesi i rastvara kiselinom, creva upijaju korisne materije, a ostatak se izbacuje.", "zeludac,creva,enzimi,apsorpcija,jednjak,pankreas,jetra"),
        ("Krv", "krv", "Krv je tecno vezivno tkivo koje cirkulise telom kroz krvne sudove. Sastoji se od plazme, eritrocita (crvena zrnca — nose kiseonik), leukocita (bela zrnca — odbrana) i trombocita (zgrusavanje).", "Krv je tecni autoput tela — crvena zrnca nose kiseonik kao kamioni, bela zrnca su policija koja lovi viruse, a trombociti su radnici koji krpe rupe (rane).", "eritrociti,leukociti,trombociti,plazma,hemoglobin,krvne grupe"),
        # --- Genetika i nasledjivanje ---
        ("Aleli", "aleli", "Aleli su razlicite varijante istog gena. Svaki organizam nasledjuje dva alela za svaku osobinu — po jedan od svakog roditelja. Aleli mogu biti dominantni ili recesivni.", "Aleli su razlicite verzije istog gena. Npr. gen za boju ociju moze imati alel za braon i alel za plave oci. Dominantni alel (braon) 'pobedi' recesivni (plav).", "geni,dominantno,recesivno,heterozigot,homozigot,Mendel"),
        ("Genotip", "genotip", "Genotip je genetski sastav organizma — kombinacija alela koju poseduje za odredjenu osobinu. Oznacava se slovima (npr. Aa, AA, aa). Odredjuje potencijal za razvoj osobina.", "Genotip je tvoj 'genetski kod' za neku osobinu — npr. Aa znaci da imas jedan dominantan i jedan recesivan alel. Genotip odredjuje koji fenotip ces imati.", "aleli,fenotip,homozigot,heterozigot,DNK"),
        ("Fenotip", "fenotip", "Fenotip je vidljiva osobina organizma nastala ekspresijom genotipa u interakciji sa okolinom. Primeri fenotipa su boja ociju, visina, krvna grupa.", "Fenotip je ono sto vidis — boja ociju, kose, visina. To je rezultat tvojih gena (genotipa) plus uticaja okoline (ishrana, sunce, itd).", "genotip,geni,aleli,ekspresija gena,okolina"),
        ("Mutacija", "mutacija", "Mutacija je trajna promena u sekvenci DNK. Moze biti uzrokovana greskama pri replikaciji, zracenjem ili hemijskim agensima. Moze biti neutralna, stetna ili korisna za organizam.", "Mutacija je greska pri kopiranju DNK — kao pravopisna greska u tekstu. Vecina nema efekat, neke su stetne (bolesti), a retke su korisne i pokrecu evoluciju.", "DNK,geni,replikacija,kancer,evolucija,mutageni"),
        # --- Mikrobiologija ---
        ("Gljive", "gljive", "Gljive (Fungi) su eukariotski organizmi koji se hrane razlaganjem organskih materija (heterotrofi). Telo gljive cini micelija sastavljena od hifa. Razmnozavaju se sporama.", "Gljive nisu ni biljke ni zivotinje — posebno su carstvo. Pecurke su samo plod gljive, a pravo telo (micelija) je podzemna mreza niti. Neke su jestive, neke otrovne.", "micelija,hife,spore,razlagaci,pecurke,kvasac,plesni"),
        ("Alge", "alge", "Alge su fotosintetski organizmi koji zive uglavnom u vodi. Mogu biti jednocelijske (fitoplankton) ili visecelijske (morske trave). Proizvode veliki deo kiseonika na Zemlji.", "Alge su vodene biljke (mada nisu prave biljke). Proizvode vise kiseonika nego sve sume sveta zajedno! Fitoplankton u okeanu je osnova morskog lanca ishrane.", "fitoplankton,fotosinteza,hlorofil,morske trave,kiseonik,jednocelijske"),
        # --- Klasifikacija ---
        ("Taksonomija", "taksonomija", "Taksonomija je nauka o klasifikaciji zivih organizama. Organizmi se klasifikuju u hijerarhijske kategorije: domen, carstvo, tip, klasa, red, porodica, rod, vrsta.", "Taksonomija je sistem za organizovanje svih zivih bica u grupe — kao sortiranje knjiga u biblioteci. Najpoznatiji sistem je: Carstvo → Tip → Klasa → Red → Porodica → Rod → Vrsta.", "klasifikacija,Linne,carstva,vrsta,binomna nomenklatura"),
        ("Biodiverzitet", "biodiverzitet", "Biodiverzitet (bioloska raznovrsnost) je ukupna raznolikost zivih organizama na Zemlji. Obuhvata genetsku raznolikost, raznolikost vrsta i raznolikost ekosistema.", "Biodiverzitet znaci koliko razlicitih vrsta i ekosistema postoji. Sto je veci biodiverzitet, to je priroda zdravija i otpornija na promene.", "raznolikost vrsta,ekosistem,ugrozene vrste,izumiranje,zastita prirode"),
        # --- Spoljna anatomija biljaka ---
        ("Plod", "plod", "Plod je zreo oplodeni tucak cveta koji sadrzi seme. Sluzi za zastitu semena i njegovo sirenje. Delimo ih na suve (orah, pasulj) i socne (jabuka, paradajz).", "Plod je 'paketik' u koji biljka umota seme. Neke biljke prave ukusne plodove (voce) da ih zivotinje jedu i raznose seme na nova mesta.", "seme,cvet,tucak,oprashivanje,voce,rasejavanje"),
        ("Goloseemenice", "goloseemenice", "Goloseemenice (Gymnospermae) su biljke semenice cije seme nije zatvoreno u plod. Najppoznatiji predstavnici su cetinari (bor, jela, smrca). Stvaraju semene luspe umesto plodova.", "Goloseemenice su biljke poput borova i jela — imaju seme ali ne prave plodove. Seme je 'golo' na ljuspama sisarki. Vecina su zimzeleni cetinari.", "cetinari,bor,jela,sisarka,seme,semenice"),
        ("Skrivenosemenice", "skrivenosemenice", "Skrivenosemenice (Angiospermae) su najrazvijenija i najbrojnija grupa biljaka. Imaju cvetove i stvaraju plodove u kojima je seme. Dele se na jednosupnice i dvosupnice.", "Skrivenosemenice su biljke koje imaju cvetove i plodove — sve voce, povrce i vecina cveca. Seme je 'skriveno' unutar ploda. Najbrojnija su grupa biljaka.", "cvet,plod,seme,jednosupnice,dvosupnice,oprashivanje"),
    ]

    for term, term_lower, definition, explanation, related_str in terms:
        related = related_str.split(",")
        cur = db.execute(
            "INSERT INTO definitions (term, term_lower, definition, explanation, document_id, page_numbers) VALUES (?,?,?,?,?,?)",
            (term, term_lower, definition, explanation, None, json.dumps([1]))
        )
        def_id = cur.lastrowid
        for rt in related:
            db.execute(
                "INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)",
                (def_id, rt.strip())
            )
    print(f"Seeded {len(terms)} biology definitions.", flush=True)


def _seed_synonyms(db):
    """Seed synonym mappings for semantic search."""
    syns = [
        # Concept phrases → formal terms
        ("biljke sa golim semenom", "golosemenice", "botanika"),
        ("biljke sa skrivenim semenom", "skrivenosemenice", "botanika"),
        ("biljke bez semena", "paprat", "botanika"),
        ("biljke bez semena", "mahovine", "botanika"),
        ("biljke bez semena", "papratnjace", "botanika"),
        ("biljke bez semena", "precice", "botanika"),
        ("biljke bez semena", "rastavici", "botanika"),
        ("deoba celije", "mitoza", "citologija"),
        ("deoba celije", "mejoza", "citologija"),
        ("celijska deoba", "mitoza", "citologija"),
        ("celijska deoba", "mejoza", "citologija"),
        ("nasledni materijal", "DNK", "genetika"),
        ("genetski materijal", "DNK", "genetika"),
        ("dezoksiribonukleinska kiselina", "DNK", "genetika"),
        ("ribonukleinska kiselina", "RNK", "genetika"),
        ("bioloski katalizatori", "enzimi", "biohemija"),
        ("polne celije", "gameti", "reprodukcija"),
        ("polne celije", "mejoza", "reprodukcija"),
        ("razmnozavanje biljaka", "oprashivanje", "botanika"),
        ("razmnozavanje biljaka", "seme", "botanika"),
        ("razmnozavanje biljaka", "spore", "botanika"),
        ("provodna tkiva", "ksilem", "botanika"),
        ("provodna tkiva", "floem", "botanika"),
        ("provodna tkiva", "vaskularne biljke", "botanika"),
        ("transport vode", "ksilem", "botanika"),
        ("transport vode", "transpiracija", "botanika"),
        ("zeleni pigment", "hlorofil", "botanika"),
        ("zeleni pigment", "hloroplast", "botanika"),
        ("proizvodnja hrane biljaka", "fotosinteza", "botanika"),
        ("proizvodnja energije", "celularno disanje", "citologija"),
        ("proizvodnja energije", "mitohondrije", "citologija"),
        ("zasticeni sloj biljke", "kutikula", "botanika"),
        ("vostani sloj", "kutikula", "botanika"),
        ("rupice na listu", "stome", "botanika"),
        ("otvori na listu", "stome", "botanika"),
        ("potporno tkivo", "kolenhim", "botanika"),
        ("potporno tkivo", "sklerenhim", "botanika"),
        ("mehanicko tkivo", "kolenhim", "botanika"),
        ("mehanicko tkivo", "sklerenhim", "botanika"),
        ("rast biljke", "meristem", "botanika"),
        ("zona rasta", "meristem", "botanika"),
        ("obrazovno tkivo", "meristem", "botanika"),
        ("muski reproduktivni organ biljke", "anteridije", "botanika"),
        ("zenski reproduktivni organ biljke", "arhegonija", "botanika"),
        ("spoljna zastita biljke", "epidermis", "botanika"),
        ("pokrovno tkivo", "epidermis", "botanika"),
        ("unutrasnjost lista", "mezofil", "botanika"),
        ("tkivo lista", "mezofil", "botanika"),
        ("zilice lista", "provodne snopice", "botanika"),
        ("nervatura", "provodne snopice", "botanika"),
        ("smena generacija", "gametofit", "botanika"),
        ("smena generacija", "sporofit", "botanika"),
        ("tackice na paprati", "sorusi", "botanika"),
        ("smedje tackice na listu", "sorusi", "botanika"),
        ("cetinari", "golosemenice", "botanika"),
        ("cvetnice", "skrivenosemenice", "botanika"),
        ("pecurke", "gljive", "mikologija"),
        ("elektrana celije", "mitohondrije", "citologija"),
        ("kontrolni centar celije", "jedro", "citologija"),
        ("gradja biljaka", "biljna tkiva", "botanika"),
        ("organi biljaka", "vegetativni organi", "botanika"),
        ("organi biljaka", "generativni organi", "botanika"),
        ("podzemni organ", "koren", "botanika"),
        ("nadzemni organ", "stablo", "botanika"),
        ("fotosintetski organ", "list", "botanika"),
        ("upijanje vode", "korenove dlacice", "botanika"),
        ("drveni zidovi", "sklerenhim", "botanika"),
        ("lignin", "sklerenhim", "botanika"),
        ("golo seme", "golosemenice", "botanika"),
        ("skriveno seme", "skrivenosemenice", "botanika"),
        ("prenos polena", "oprashivanje", "botanika"),
        ("isparavanje vode biljke", "transpiracija", "botanika"),
        ("pritisak vode u celiji", "turgor", "botanika"),
        ("kopnene adaptacije", "kutikula", "botanika"),
        ("kopnene adaptacije", "stome", "botanika"),
        ("kopnene adaptacije", "vaskularne biljke", "botanika"),
        ("evolucija biljaka", "filogenija biljaka", "botanika"),
        ("klasifikacija organizama", "taksonomija", "sistematika"),
        ("bioloska raznovrsnost", "biodiverzitet", "ekologija"),
    ]
    for term, synonym, context in syns:
        db.execute(
            "INSERT INTO synonyms (term, synonym, context) VALUES (?,?,?)",
            (term.lower(), synonym.lower(), context)
        )
    print(f"Seeded {len(syns)} synonym mappings.", flush=True)


# ---------------------------------------------------------------------------
# Transliteration: Serbian Cyrillic <-> Latin
# ---------------------------------------------------------------------------

_CYR_TO_LAT_MAP = [
    ('Љ', 'Lj'), ('Њ', 'Nj'), ('Џ', 'Dž'),
    ('љ', 'lj'), ('њ', 'nj'), ('џ', 'dž'),
    ('А', 'A'), ('Б', 'B'), ('В', 'V'), ('Г', 'G'), ('Д', 'D'), ('Ђ', 'Đ'),
    ('Е', 'E'), ('Ж', 'Ž'), ('З', 'Z'), ('И', 'I'), ('Ј', 'J'), ('К', 'K'),
    ('Л', 'L'), ('М', 'M'), ('Н', 'N'), ('О', 'O'), ('П', 'P'), ('Р', 'R'),
    ('С', 'S'), ('Т', 'T'), ('Ћ', 'Ć'), ('У', 'U'), ('Ф', 'F'), ('Х', 'H'),
    ('Ц', 'C'), ('Ч', 'Č'), ('Ш', 'Š'),
    ('а', 'a'), ('б', 'b'), ('в', 'v'), ('г', 'g'), ('д', 'd'), ('ђ', 'đ'),
    ('е', 'e'), ('ж', 'ž'), ('з', 'z'), ('и', 'i'), ('ј', 'j'), ('к', 'k'),
    ('л', 'l'), ('м', 'm'), ('н', 'n'), ('о', 'o'), ('п', 'p'), ('р', 'r'),
    ('с', 's'), ('т', 't'), ('ћ', 'ć'), ('у', 'u'), ('ф', 'f'), ('х', 'h'),
    ('ц', 'c'), ('ч', 'č'), ('ш', 'š'),
]

_LAT_TO_CYR_MAP = [
    ('Lj', 'Љ'), ('LJ', 'Љ'), ('Nj', 'Њ'), ('NJ', 'Њ'), ('Dž', 'Џ'), ('DŽ', 'Џ'),
    ('lj', 'љ'), ('nj', 'њ'), ('dž', 'џ'),
    ('A', 'А'), ('B', 'Б'), ('V', 'В'), ('G', 'Г'), ('D', 'Д'), ('Đ', 'Ђ'),
    ('E', 'Е'), ('Ž', 'Ж'), ('Z', 'З'), ('I', 'И'), ('J', 'Ј'), ('K', 'К'),
    ('L', 'Л'), ('M', 'М'), ('N', 'Н'), ('O', 'О'), ('P', 'П'), ('R', 'Р'),
    ('S', 'С'), ('T', 'Т'), ('Ć', 'Ћ'), ('U', 'У'), ('F', 'Ф'), ('H', 'Х'),
    ('C', 'Ц'), ('Č', 'Ч'), ('Š', 'Ш'),
    ('a', 'а'), ('b', 'б'), ('v', 'в'), ('g', 'г'), ('d', 'д'), ('đ', 'ђ'),
    ('e', 'е'), ('ž', 'ж'), ('z', 'з'), ('i', 'и'), ('j', 'ј'), ('k', 'к'),
    ('l', 'л'), ('m', 'м'), ('n', 'н'), ('o', 'о'), ('p', 'п'), ('r', 'р'),
    ('s', 'с'), ('t', 'т'), ('ć', 'ћ'), ('u', 'у'), ('f', 'ф'), ('h', 'х'),
    ('c', 'ц'), ('č', 'ч'), ('š', 'ш'),
]


def cyr_to_lat(text):
    """Convert Serbian Cyrillic text to Latin."""
    for cyr, lat in _CYR_TO_LAT_MAP:
        text = text.replace(cyr, lat)
    return text


def lat_to_cyr(text):
    """Convert Serbian Latin text to Cyrillic."""
    for lat, cyr in _LAT_TO_CYR_MAP:
        text = text.replace(lat, cyr)
    return text


def normalize_query(query):
    """Normalize query: transliterate to Latin lowercase and also return Cyrillic variant."""
    latin = cyr_to_lat(query).lower()
    cyrillic = lat_to_cyr(query).lower()
    # Also strip diacritics for fuzzy matching: š→s, č→c, ć→c, ž→z, đ→dj
    plain = latin.replace('š', 's').replace('č', 'c').replace('ć', 'c').replace('ž', 'z').replace('đ', 'dj')
    return latin, cyrillic, plain


def expand_query_with_synonyms(db, query_lower):
    """Find synonym expansions for query. Returns list of (term, priority) tuples sorted by priority."""
    expanded = {}  # synonym -> priority (lower = better)

    # 1. Exact phrase match — highest priority
    rows = db.execute("SELECT synonym FROM synonyms WHERE term = ?", (query_lower,)).fetchall()
    for r in rows:
        expanded[r["synonym"]] = 0

    # 2. Phrase contains match
    rows = db.execute("SELECT synonym FROM synonyms WHERE term LIKE ? AND term != ?",
                       (f"%{query_lower}%", query_lower)).fetchall()
    for r in rows:
        if r["synonym"] not in expanded:
            expanded[r["synonym"]] = 1

    # 3. Reverse lookup
    rows2 = db.execute("SELECT term FROM synonyms WHERE synonym LIKE ?",
                        (f"%{query_lower}%",)).fetchall()
    for r in rows2:
        if r["term"] not in expanded:
            expanded[r["term"]] = 2

    # 4. Individual significant words (only if query is multi-word, lower priority)
    words = query_lower.split()
    if len(words) > 1:
        for w in words:
            if len(w) < 4:  # skip short words
                continue
            rows3 = db.execute("SELECT synonym FROM synonyms WHERE term LIKE ?",
                               (f"%{w}%",)).fetchall()
            for r in rows3:
                if r["synonym"] not in expanded:
                    expanded[r["synonym"]] = 3

    # Sort by priority and return
    sorted_syns = sorted(expanded.items(), key=lambda x: x[1])
    return [s[0] for s in sorted_syns]


init_db()


# ---------------------------------------------------------------------------
# Google OAuth config
# ---------------------------------------------------------------------------

def get_client_config():
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "")
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "")
    if client_id and client_secret:
        return {
            "web": {
                "client_id": client_id,
                "client_secret": client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "redirect_uris": ["http://localhost:5000/oauth2callback"],
            }
        }
    if os.path.exists(CLIENT_SECRETS_FILE):
        with open(CLIENT_SECRETS_FILE) as f:
            return json.load(f)
    import glob
    secret_files = glob.glob("client_secret_*.json")
    if secret_files:
        with open(secret_files[0]) as f:
            return json.load(f)
    return None


CREDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_creds.json")


def get_credentials():
    # Try session first, then file
    cd = session.get("credentials")
    if not cd and os.path.exists(CREDS_FILE):
        with open(CREDS_FILE, "r") as f:
            cd = json.load(f)
    if not cd:
        return None
    return Credentials(
        token=cd["token"], refresh_token=cd.get("refresh_token"),
        token_uri=cd["token_uri"], client_id=cd["client_id"],
        client_secret=cd["client_secret"], scopes=cd["scopes"],
    )


def save_credentials(creds):
    creds_data = {
        "token": creds.token, "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri, "client_id": creds.client_id,
        "client_secret": creds.client_secret, "scopes": creds.scopes,
    }
    session["credentials"] = creds_data
    with open(CREDS_FILE, "w") as f:
        json.dump(creds_data, f)


# ---------------------------------------------------------------------------
# AI helpers — supports Claude, OpenAI (ChatGPT), and Gemini as fallbacks
# ---------------------------------------------------------------------------

import urllib.request


def _clean_json_response(text):
    """Strip markdown code fences and parse JSON."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def _call_anthropic(prompt, max_tokens=4000):
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return None
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({
            "model": "claude-haiku-4-5-20251001",
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["content"][0]["text"].strip()


def _call_openai(prompt, max_tokens=4000):
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        return None
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps({
            "model": "gpt-4o-mini",
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


def _call_gemini(prompt, max_tokens=4000):
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        return None
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}",
        data=json.dumps({
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": max_tokens},
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def call_ai(prompt, max_tokens=4000):
    """Call AI with fallback: Claude -> OpenAI -> Gemini."""
    for name, fn in [("Claude", _call_anthropic), ("OpenAI", _call_openai), ("Gemini", _call_gemini)]:
        try:
            result = fn(prompt, max_tokens)
            if result:
                print(f"AI response from {name}", flush=True)
                return _clean_json_response(result)
        except Exception as e:
            error_body = ""
            if hasattr(e, "read"):
                try:
                    error_body = e.read().decode("utf-8")
                except Exception:
                    pass
            print(f"{name} API error: {e} | {error_body}", flush=True)
            continue
    return None


def _call_anthropic_vision(b64_image, mime_type, prompt):
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return None
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({
            "model": "claude-haiku-4-5-20251001",
            "max_tokens": 4000,
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": mime_type, "data": b64_image}},
                {"type": "text", "text": prompt},
            ]}],
        }).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["content"][0]["text"].strip()


def _call_openai_vision(b64_image, mime_type, prompt):
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        return None
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps({
            "model": "gpt-4o-mini",
            "max_tokens": 4000,
            "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64_image}"}},
                {"type": "text", "text": prompt},
            ]}],
        }).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


def _call_gemini_vision(b64_image, mime_type, prompt):
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        return None
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}",
        data=json.dumps({
            "contents": [{"parts": [
                {"inline_data": {"mime_type": mime_type, "data": b64_image}},
                {"text": prompt},
            ]}],
            "generationConfig": {"maxOutputTokens": 4000},
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def call_ai_vision(image_data, mime_type):
    """Analyze an image with AI vision. Fallback: Claude -> OpenAI -> Gemini."""
    b64_image = base64.b64encode(image_data).decode("utf-8")
    if mime_type not in ("image/jpeg", "image/png", "image/gif", "image/webp"):
        mime_type = "image/png"

    prompt = """Analiziraj ovu sliku iz udzbenika/belezaka biologije.

Vrati JSON:
{
  "text": "Sav tekst koji vidis na slici - prepisi ga tacno kako je napisan (OCR). Ako nema teksta, stavi prazan string.",
  "description": "Kratak opis slike na srpskom jeziku (1-2 recenice). Sta se vidi na slici? Koji bioloski koncept prikazuje?",
  "terms": [
    {
      "term": "naziv bioloskog pojma",
      "definition": "definicija pojma na srpskom (2-3 recenice)",
      "explanation": "kratko objasnjenje za ucenika",
      "related_terms": ["povezan1", "povezan2"]
    }
  ]
}

Pravila:
- Izvuci SVE bioloske pojmove koji su vidljivi na slici ili koje slika prikazuje
- Ako je slika dijagram (npr. celija, mitoza, fotosinteza), imenuj sve delove/faze
- Definicije MORAJU biti na SRPSKOM jeziku
- Ako slika nema bioloske sadrzaje, vrati prazan niz za terms
- Vrati SAMO JSON, nista drugo"""

    for name, fn in [("Claude", _call_anthropic_vision), ("OpenAI", _call_openai_vision), ("Gemini", _call_gemini_vision)]:
        try:
            result = fn(b64_image, mime_type, prompt)
            if result:
                print(f"Vision response from {name}", flush=True)
                return _clean_json_response(result)
        except Exception as e:
            error_body = ""
            if hasattr(e, "read"):
                try:
                    error_body = e.read().decode("utf-8")
                except Exception:
                    pass
            print(f"{name} Vision error: {e} | {error_body}", flush=True)
            continue
    return None


def extract_definitions_from_text(doc_name, text_content, page_num=None):
    """Use AI to extract all biology definitions from a piece of text."""
    page_info = f" (strana {page_num})" if page_num else ""
    prompt = f"""Analiziraj sledeci tekst iz dokumenta "{doc_name}"{page_info} i izvuci SVE bioloske pojmove i njihove definicije.

Tekst:
{text_content[:6000]}

Vrati JSON niz sa svim pronadjenim pojmovima:
[
  {{
    "term": "naziv pojma",
    "definition": "definicija pojma na srpskom (2-3 recenice)",
    "explanation": "kratko objasnjenje za ucenika na srpskom",
    "related_terms": ["povezan1", "povezan2"],
    "page": {page_num or 1}
  }}
]

Pravila:
- Izvuci SVE bioloske pojmove, ne samo one koji su eksplicitno definisani
- Ako tekst pominje pojam ali ga ne definise, daj kratku definiciju na osnovu konteksta i opsteg znanja
- Definicije MORAJU biti na SRPSKOM jeziku
- Ako nema bioloskih pojmova, vrati prazan niz []
- Vrati SAMO JSON niz, nista drugo"""

    return call_ai(prompt, max_tokens=4000)


def ai_search_query(query, db):
    """Use AI to understand the query and find the best matches in the database."""
    # Get all terms from DB
    terms = db.execute("SELECT id, term, definition, explanation FROM definitions").fetchall()
    # Get image descriptions too
    img_descs = db.execute("SELECT id, name, description, image_text FROM images WHERE description != '' OR image_text != ''").fetchall()

    if not terms and not img_descs:
        return None

    term_list = "\n".join(f"- ID:{t['id']} | {t['term']}: {t['definition'][:100]}..." for t in terms[:200])
    img_list = "\n".join(f"- IMG_ID:{i['id']} | {i['name']}: {(i['description'] or '')[:80]}" for i in img_descs[:50])

    prompt = f"""Korisnik pretrazuje bazu bioloskih pojmova i slika.

Dostupni pojmovi u bazi:
{term_list}

Dostupne slike sa opisima:
{img_list}

Korisnikov upit: "{query}"

Pronadji NAJRELEVANTNIJE pojmove za ovaj upit. Korisnik je mozda napisao pogresno, koristio sinonim, ili trazi srodan pojam.
Na primer: "fotosintesa" = "fotosinteza", "deoba celije" = "mitoza" ili "mejoza", "rnk" = "RNK"

Vrati JSON:
{{
  "matched_ids": [lista ID-eva najrelevantnijih pojmova iz baze, max 5],
  "matched_image_ids": [lista IMG_ID-eva najrelevantnijih slika, max 5],
  "custom_definition": "Ako nijadan pojam iz baze ne odgovara, daj svoju definiciju na srpskom. Ako pojmovi postoje u bazi, stavi null.",
  "custom_explanation": "Dodatno objasnjenje na srpskom ako treba, inace null"
}}

Vrati SAMO JSON."""

    return call_ai(prompt, max_tokens=1000)


# ---------------------------------------------------------------------------
# Drive helpers
# ---------------------------------------------------------------------------

def find_folder_id(service, folder_name):
    query = "mimeType='application/vnd.google-apps.folder' and trashed=false"
    response = service.files().list(
        q=query, spaces="drive", fields="files(id, name)", pageSize=100
    ).execute()
    files = response.get("files", [])
    for f in files:
        if f["name"] == folder_name:
            return f["id"]
    for f in files:
        if f["name"].lower() == folder_name.lower():
            return f["id"]
    return None


def list_all_files(service, query):
    files = []
    page_token = None
    while True:
        response = service.files().list(
            q=query, spaces="drive",
            fields="nextPageToken, files(id, name, mimeType, parents, thumbnailLink, webViewLink)",
            pageToken=page_token, pageSize=100,
        ).execute()
        files.extend(response.get("files", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break
    return files


def download_file_bytes(service, file_id):
    req = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, req)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    fh.seek(0)
    return fh


def extract_text(service, file_info):
    file_id = file_info["id"]
    mime_type = file_info["mimeType"]
    try:
        if mime_type == "application/vnd.google-apps.document":
            content = service.files().export(fileId=file_id, mimeType="text/plain").execute()
            return content.decode("utf-8") if isinstance(content, bytes) else content
        elif mime_type == "application/pdf":
            fh = download_file_bytes(service, file_id)
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(fh)
                return "".join(page.extract_text() or "" for page in reader.pages)
            except Exception:
                return ""
        elif mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            fh = download_file_bytes(service, file_id)
            try:
                from docx import Document
                doc = Document(fh)
                return "\n".join(p.text for p in doc.paragraphs)
            except Exception:
                return ""
        elif mime_type == "text/plain":
            fh = download_file_bytes(service, file_id)
            return fh.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Error extracting text from {file_info['name']}: {e}", flush=True)
        return ""
    return ""


def extract_pages(service, file_info):
    """Extract text page by page (for PDFs). Returns list of {page, text}."""
    mime_type = file_info["mimeType"]
    if mime_type == "application/pdf":
        try:
            fh = download_file_bytes(service, file_info["id"])
            from PyPDF2 import PdfReader
            reader = PdfReader(fh)
            pages = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if text.strip():
                    pages.append({"page": i + 1, "text": text})
            return pages
        except Exception:
            pass
    # For non-PDF, return whole text as page 1
    text = extract_text(service, file_info)
    if text:
        return [{"page": 1, "text": text}]
    return []


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    creds = get_credentials()
    authenticated = creds is not None
    db = get_db()
    doc_count = db.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    img_count = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    def_count = db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0]
    db.close()
    return render_template("index.html",
                           authenticated=authenticated,
                           has_google_config=get_client_config() is not None,
                           doc_count=doc_count, img_count=img_count, def_count=def_count)


@app.route("/authorize")
def authorize():
    # Block OAuth from non-localhost (phones/LAN) since Google blocks private IPs
    if request.host.split(":")[0] not in ("localhost", "127.0.0.1"):
        return "<h2>Prijava je moguca samo sa localhost.</h2><p>Prijavite se sa racunara koristeci SSH tunel, a zatim ce svi uredjaji na mrezi automatski imati pristup.</p><a href='/'>Nazad</a>", 403
    config = get_client_config()
    if not config:
        return jsonify({"error": "Google kredencijali nisu konfigurisani."}), 400
    flow = Flow.from_client_config(config, scopes=SCOPES)
    flow.redirect_uri = "http://localhost:5000/oauth2callback"
    authorization_url, state = flow.authorization_url(
        access_type="offline", include_granted_scopes="true", prompt="consent")
    session["state"] = state
    return redirect(authorization_url)


@app.route("/oauth2callback")
def oauth2callback():
    config = get_client_config()
    state = session.get("state")
    flow = Flow.from_client_config(config, scopes=SCOPES, state=state)
    flow.redirect_uri = "http://localhost:5000/oauth2callback"
    authorization_response = request.url.replace(request.host_url, "http://localhost:5000/")
    flow.fetch_token(authorization_response=authorization_response)
    save_credentials(flow.credentials)
    return redirect(url_for("index"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/scan")
def scan_drive():
    creds = get_credentials()
    if not creds:
        return jsonify({"error": "Niste prijavljeni"}), 401

    service = build("drive", "v3", credentials=creds)

    has_api_key = bool(os.environ.get("ANTHROPIC_API_KEY", "") or os.environ.get("OPENAI_API_KEY", "") or os.environ.get("GEMINI_API_KEY", ""))

    folder_id = find_folder_id(service, BIOLOGY_FOLDER_NAME)
    if not folder_id:
        return jsonify({
            "error": f'Folder "{BIOLOGY_FOLDER_NAME}" nije pronadjen na vasem Drive-u. '
                     f'Napravite folder "{BIOLOGY_FOLDER_NAME}" i stavite materijale unutra.',
            "documents_indexed": 0, "images_found": 0, "definitions_found": 0,
        })

    db = get_db()

    # Collect all files from biologija folder + subfolders
    folder_filter = f"'{folder_id}' in parents and trashed=false"
    doc_mimes = (
        "mimeType='application/vnd.google-apps.document' "
        "or mimeType='application/pdf' "
        "or mimeType='application/vnd.openxmlformats-officedocument.wordprocessingml.document' "
        "or mimeType='text/plain'"
    )
    docs = list_all_files(service, f"({folder_filter}) and ({doc_mimes})")
    images = list_all_files(service, f"({folder_filter}) and (mimeType contains 'image/')")

    subfolder_query = f"'{folder_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
    for sub in list_all_files(service, subfolder_query):
        sf = f"'{sub['id']}' in parents and trashed=false"
        docs.extend(list_all_files(service, f"({sf}) and ({doc_mimes})"))
        images.extend(list_all_files(service, f"({sf}) and (mimeType contains 'image/')"))

    # --- Index documents ---
    new_docs = 0
    for doc in docs:
        existing = db.execute("SELECT id FROM documents WHERE drive_id=?", (doc["id"],)).fetchone()
        if existing:
            continue

        pages = extract_pages(service, doc)
        full_text = "\n\n".join(p["text"] for p in pages)
        if not full_text.strip():
            continue

        cursor = db.execute(
            "INSERT INTO documents (drive_id, name, mime_type, text_content, page_count) VALUES (?,?,?,?,?)",
            (doc["id"], doc["name"], doc["mimeType"], full_text, len(pages))
        )
        doc_db_id = cursor.lastrowid

        for p in pages:
            db.execute(
                "INSERT INTO document_pages (document_id, page_number, text_content) VALUES (?,?,?)",
                (doc_db_id, p["page"], p["text"])
            )

        # Extract definitions using AI
        if has_api_key:
            for p in pages:
                if len(p["text"].strip()) < 50:
                    continue
                defs = extract_definitions_from_text(doc["name"], p["text"], p["page"])
                if defs and isinstance(defs, list):
                    for d in defs:
                        term = d.get("term", "").strip()
                        if not term:
                            continue
                        cur = db.execute(
                            "INSERT INTO definitions (term, term_lower, definition, explanation, document_id, page_numbers) VALUES (?,?,?,?,?,?)",
                            (term, term.lower(), d.get("definition", ""),
                             d.get("explanation", ""), doc_db_id,
                             json.dumps([d.get("page", p["page"])]))
                        )
                        def_id = cur.lastrowid
                        for rt in d.get("related_terms", []):
                            db.execute(
                                "INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)",
                                (def_id, rt)
                            )

        new_docs += 1
        db.commit()

    # --- Index images (with AI vision analysis) ---
    new_imgs = 0
    has_ai = has_api_key
    for img in images:
        existing = db.execute("SELECT id, image_text, description FROM images WHERE drive_id=?", (img["id"],)).fetchone()
        if existing and (existing["image_text"] or existing["description"]):
            # Already analyzed — skip
            continue

        if existing:
            # Image exists but was never analyzed by AI — re-analyze it
            img_db_id = existing["id"]
            img_row = db.execute("SELECT image_data, mime_type FROM images WHERE id=?", (img_db_id,)).fetchone()
            image_data = img_row["image_data"]
            img_mime = img_row["mime_type"]
        else:
            # New image — download it
            try:
                fh = download_file_bytes(service, img["id"])
                image_data = fh.read()
                file_meta = service.files().get(fileId=img["id"], fields="mimeType").execute()
                img_mime = file_meta.get("mimeType", "image/png")
            except Exception as e:
                print(f"Error downloading image {img['name']}: {e}", flush=True)
                continue

        try:

            image_text = ""
            description = ""
            vision_terms = []

            # Use Claude Vision to analyze the image
            if has_ai and len(image_data) < 20 * 1024 * 1024:  # Skip files > 20MB
                print(f"Analyzing image with AI: {img['name']}...", flush=True)
                vision_result = call_ai_vision(image_data, img_mime)
                if vision_result:
                    image_text = vision_result.get("text", "")
                    description = vision_result.get("description", "")
                    vision_terms = vision_result.get("terms", [])

            if existing:
                # Update existing image with AI analysis
                db.execute(
                    "UPDATE images SET image_text=?, description=? WHERE id=?",
                    (image_text, description, img_db_id)
                )
            else:
                cursor = db.execute(
                    "INSERT INTO images (drive_id, name, mime_type, image_data, image_text, description) VALUES (?,?,?,?,?,?)",
                    (img["id"], img["name"], img_mime, image_data, image_text, description)
                )
                img_db_id = cursor.lastrowid

            # Extract definitions found in the image
            if vision_terms and isinstance(vision_terms, list):
                for d in vision_terms:
                    term = d.get("term", "").strip()
                    if not term:
                        continue
                    cur = db.execute(
                        "INSERT INTO definitions (term, term_lower, definition, explanation, document_id, page_numbers) VALUES (?,?,?,?,?,?)",
                        (term, term.lower(), d.get("definition", ""),
                         d.get("explanation", ""), None,
                         json.dumps([1]))
                    )
                    def_id = cur.lastrowid
                    # Link definition to its source image
                    db.execute(
                        "INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                        (def_id, img_db_id)
                    )
                    for rt in d.get("related_terms", []):
                        db.execute(
                            "INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)",
                            (def_id, rt)
                        )

            new_imgs += 1
        except Exception as e:
            print(f"Error downloading image {img['name']}: {e}", flush=True)

    db.commit()

    # Associate images with definitions by name similarity
    all_defs = db.execute("SELECT id, term_lower FROM definitions").fetchall()
    all_imgs = db.execute("SELECT id, name FROM images").fetchall()
    for defn in all_defs:
        for img in all_imgs:
            img_name_lower = img["name"].lower()
            term_words = defn["term_lower"].split()
            if any(w in img_name_lower for w in term_words if len(w) > 3):
                exists = db.execute(
                    "SELECT 1 FROM definition_images WHERE definition_id=? AND image_id=?",
                    (defn["id"], img["id"])
                ).fetchone()
                if not exists:
                    db.execute(
                        "INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                        (defn["id"], img["id"])
                    )
    db.commit()

    total_docs = db.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    total_imgs = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    total_defs = db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0]
    db.close()

    return jsonify({
        "documents_indexed": total_docs,
        "images_found": total_imgs,
        "definitions_found": total_defs,
        "new_documents": new_docs,
        "new_images": new_imgs,
    })


def _levenshtein(s1, s2):
    """Calculate Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"results": []})

    # Always use resources mode — only search through Drive content
    return _search_resources_mode(query)


def _search_ai_mode(query):
    """AI mode: get a live answer from AI (or fallback to built-in DB).
    Now with transliteration, synonym expansion, and keyword display."""
    db = get_db()
    latin_q, cyrillic_q, plain_q = normalize_query(query)

    # 1. Synonym expansion FIRST (highest priority — semantic match)
    synonym_defs = []
    synonyms = expand_query_with_synonyms(db, latin_q)
    for syn in synonyms:
        rows = db.execute(
            "SELECT * FROM definitions WHERE term_lower = ? OR term_lower LIKE ?",
            (syn.lower(), f"%{syn.lower()}%")
        ).fetchall()
        synonym_defs.extend(rows)

    # 2. Direct match (try both scripts + plain)
    defs = list(synonym_defs)  # synonyms go first
    for q in set([latin_q, cyrillic_q, plain_q]):
        rows = db.execute(
            "SELECT * FROM definitions WHERE term_lower = ? OR term_lower LIKE ?",
            (q, f"%{q}%")
        ).fetchall()
        defs.extend(rows)

    # 3. Fuzzy (Levenshtein)
    if not defs:
        all_terms = db.execute("SELECT id, term_lower FROM definitions").fetchall()
        scored = []
        for t in all_terms:
            for q in set([latin_q, plain_q]):
                dist = _levenshtein(q, t["term_lower"])
                max_dist = 2 if len(q) <= 6 else 3
                if dist <= max_dist:
                    scored.append((dist, t["id"]))
                    break
        scored.sort(key=lambda x: x[0])
        if scored:
            best_ids = [s[1] for s in scored[:5]]
            placeholders = ",".join("?" for _ in best_ids)
            defs = db.execute(f"SELECT * FROM definitions WHERE id IN ({placeholders})", best_ids).fetchall()

    # 4. Search in sections too
    section_results = []
    for q in set([latin_q, plain_q]):
        sec_rows = db.execute(
            "SELECT s.*, i.name as image_name FROM sections s JOIN images i ON i.id = s.image_id WHERE LOWER(s.title) LIKE ? OR LOWER(s.content) LIKE ?",
            (f"%{q}%", f"%{q}%")
        ).fetchall()
        section_results.extend(sec_rows)

    # Deduplicate definitions
    seen = set()
    unique_defs = []
    for d in defs:
        if d["id"] not in seen:
            seen.add(d["id"])
            unique_defs.append(d)
    defs = unique_defs

    # If still nothing, try AI live
    any_api_key = bool(os.environ.get("ANTHROPIC_API_KEY", "") or os.environ.get("OPENAI_API_KEY", "") or os.environ.get("GEMINI_API_KEY", ""))
    ai_custom = None
    if not defs and not section_results and any_api_key:
        ai_direct = call_ai(f'Korisnik pita za bioloski pojam: "{query}"\nDaj detaljnu definiciju i objasnjenje na SRPSKOM jeziku.\nVrati JSON: {{"term":"naziv","definition":"definicija","explanation":"objasnjenje","related_terms":["pojam1","pojam2"]}}\nVrati SAMO JSON.', max_tokens=1500)
        if ai_direct:
            ai_custom = {
                "term": ai_direct.get("term", query.capitalize()),
                "definition": ai_direct.get("definition", ""),
                "explanation": ai_direct.get("explanation", ""),
                "related_terms": ai_direct.get("related_terms", []),
            }

    # Build results with keywords
    results = []
    for d in defs:
        related = db.execute("SELECT related_term FROM related_terms WHERE definition_id=?", (d["id"],)).fetchall()
        # Get linked images
        def_imgs = db.execute("""
            SELECT i.id, i.name, i.description FROM images i
            JOIN definition_images di ON di.image_id = i.id WHERE di.definition_id = ?
        """, (d["id"],)).fetchall()
        has_img = db.execute("SELECT 1 FROM definition_images WHERE definition_id=?", (d["id"],)).fetchone()
        source = "Iz slike" if has_img else "Ugradjena baza"
        results.append({
            "id": d["id"], "term": d["term"], "definition": d["definition"],
            "explanation": d["explanation"],
            "related_terms": [r["related_term"] for r in related],
            "keywords": [r["related_term"] for r in related],
            "source_type": "image" if has_img else "database",
            "document_name": source,
            "images": [{"id": img["id"], "name": img["name"], "description": img["description"] or ""} for img in def_imgs],
            "page_numbers": [], "pages_text": [],
        })

    db.close()
    return jsonify({
        "query": query, "mode": "ai",
        "ai_powered": True,
        "results": results,
        "custom_answer": ai_custom,
        "extra_images": [],
        "total_results": len(results),
        "total_images": sum(len(r["images"]) for r in results),
    })


def _search_resources_mode(query):
    """Resources mode: ONLY Drive-extracted content. Cross-script + semantic + granular sections + illustrations."""
    db = get_db()
    latin_q, cyrillic_q, plain_q = normalize_query(query)
    search_variants = list(set([latin_q, cyrillic_q, plain_q]))

    # ── 1. Synonym expansion FIRST (semantic match — highest priority) ──
    synonym_defs = []
    synonyms = expand_query_with_synonyms(db, latin_q)
    for syn in synonyms:
        rows = db.execute(
            """SELECT * FROM definitions WHERE (term_lower = ? OR term_lower LIKE ?)
               AND (document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images))""",
            (syn.lower(), f"%{syn.lower()}%")
        ).fetchall()
        synonym_defs.extend(rows)

    # ── 2. Direct definition match (both scripts) ──
    defs = list(synonym_defs)  # synonyms go first
    for q in search_variants:
        rows = db.execute(
            """SELECT * FROM definitions WHERE (term_lower = ? OR term_lower LIKE ?)
               AND (document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images))""",
            (q, f"%{q}%")
        ).fetchall()
        defs.extend(rows)

    # ── 3. Fuzzy word search in definitions + image text ──
    if not defs:
        words = latin_q.split()
        fuzzy = set(words)
        for w in words:
            if len(w) > 4:
                fuzzy.add(w[:-1])
                fuzzy.add(w[:-2])
        for fw in fuzzy:
            if len(fw) < 3:
                continue
            more = db.execute(
                """SELECT * FROM definitions WHERE (term_lower LIKE ? OR LOWER(definition) LIKE ?)
                   AND (document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images))""",
                (f"%{fw}%", f"%{fw}%")
            ).fetchall()
            defs.extend(more)
            img_defs = db.execute("""
                SELECT DISTINCT d.* FROM definitions d
                JOIN definition_images di ON di.definition_id = d.id
                JOIN images i ON i.id = di.image_id
                WHERE LOWER(i.image_text) LIKE ? OR LOWER(i.description) LIKE ?
            """, (f"%{fw}%", f"%{fw}%")).fetchall()
            defs.extend(img_defs)

    # ── 4. Levenshtein fuzzy for typos ──
    if not defs:
        drive_terms = db.execute(
            """SELECT id, term_lower FROM definitions
               WHERE document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images)"""
        ).fetchall()
        scored = []
        for t in drive_terms:
            for q in search_variants:
                dist = _levenshtein(q, t["term_lower"])
                max_dist = 2 if len(q) <= 6 else 3
                if dist <= max_dist:
                    scored.append((dist, t["id"]))
                    break
        scored.sort(key=lambda x: x[0])
        if scored:
            best_ids = [s[1] for s in scored[:5]]
            placeholders = ",".join("?" for _ in best_ids)
            defs = db.execute(f"SELECT * FROM definitions WHERE id IN ({placeholders})", best_ids).fetchall()

    # Deduplicate
    seen = set()
    unique = []
    for d in defs:
        if d["id"] not in seen:
            seen.add(d["id"])
            unique.append(d)
    defs = unique

    # ── 5. Search granular SECTIONS ──
    matched_sections = []
    for q in search_variants:
        sec_rows = db.execute(
            """SELECT s.*, i.name as image_name FROM sections s
               JOIN images i ON i.id = s.image_id
               WHERE LOWER(s.title) LIKE ? OR LOWER(s.content) LIKE ?""",
            (f"%{q}%", f"%{q}%")
        ).fetchall()
        matched_sections.extend(sec_rows)
    # Deduplicate sections
    sec_seen = set()
    unique_sections = []
    for s in matched_sections:
        if s["id"] not in sec_seen:
            sec_seen.add(s["id"])
            unique_sections.append(s)
    matched_sections = unique_sections[:10]

    # ── 6. Search ILLUSTRATIONS ──
    matched_illustrations = []
    for q in search_variants:
        ill_rows = db.execute(
            """SELECT il.*, i.name as image_name FROM illustrations il
               JOIN images i ON i.id = il.image_id
               WHERE LOWER(il.title) LIKE ? OR LOWER(il.description) LIKE ? OR il.keywords LIKE ?""",
            (f"%{q}%", f"%{q}%", f"%{q}%")
        ).fetchall()
        matched_illustrations.extend(ill_rows)
    ill_seen = set()
    unique_ills = []
    for il in matched_illustrations:
        if il["id"] not in ill_seen:
            ill_seen.add(il["id"])
            unique_ills.append(il)
    matched_illustrations = unique_ills[:10]

    # ── Build response ──
    results = []
    all_image_ids = set()

    for d in defs:
        related = db.execute("SELECT related_term FROM related_terms WHERE definition_id=?", (d["id"],)).fetchall()
        def_imgs = db.execute("""
            SELECT i.id, i.drive_id, i.name, i.description FROM images i
            JOIN definition_images di ON di.image_id = i.id WHERE di.definition_id = ?
        """, (d["id"],)).fetchall()

        for img in def_imgs:
            all_image_ids.add(img["id"])

        source_type = "image" if def_imgs else "drive"
        source_name = def_imgs[0]["name"] if def_imgs else "Drive resurs"

        results.append({
            "id": d["id"], "term": d["term"], "definition": d["definition"],
            "explanation": d["explanation"], "document_name": source_name,
            "source_type": source_type,
            "document_drive_id": "",
            "page_numbers": [], "pages_text": [],
            "related_terms": [r["related_term"] for r in related],
            "keywords": [r["related_term"] for r in related],
            "images": [{"id": img["id"], "drive_id": img["drive_id"], "name": img["name"], "description": img["description"] or ""} for img in def_imgs],
        })

    # Extra images from OCR text matching
    name_matched_imgs = []
    for q in search_variants:
        for w in q.split():
            if len(w) > 2:
                imgs = db.execute(
                    "SELECT id, drive_id, name, description FROM images WHERE LOWER(image_text) LIKE ? OR LOWER(description) LIKE ?",
                    (f"%{w}%", f"%{w}%")
                ).fetchall()
                for img in imgs:
                    if img["id"] not in all_image_ids:
                        name_matched_imgs.append({
                            "id": img["id"], "drive_id": img["drive_id"],
                            "name": img["name"], "description": img["description"] or "",
                        })
                        all_image_ids.add(img["id"])

    # Format sections for response
    sections_resp = [
        {"id": s["id"], "title": s["title"], "content": s["content"],
         "type": s["section_type"], "keywords": json.loads(s["keywords"]) if s["keywords"] else [],
         "image_id": s["image_id"], "image_name": s["image_name"]}
        for s in matched_sections
    ]

    # Format illustrations for response (include crop info)
    illustrations_resp = []
    for il in matched_illustrations:
        has_crop = (il["crop_x"] != 0 or il["crop_y"] != 0 or il["crop_w"] < 100 or il["crop_h"] < 100) if "crop_x" in il.keys() else False
        illustrations_resp.append({
            "id": il["id"], "title": il["title"], "description": il["description"],
            "type": il["illustration_type"], "keywords": json.loads(il["keywords"]) if il["keywords"] else [],
            "image_id": il["image_id"], "image_name": il["image_name"],
            "has_crop": has_crop,
        })

    db.close()
    return jsonify({
        "query": query, "mode": "resources",
        "ai_powered": False,
        "results": results,
        "sections": sections_resp,
        "illustrations": illustrations_resp,
        "extra_images": name_matched_imgs,
        "custom_answer": None,
        "total_results": len(results),
        "total_images": len(all_image_ids),
    })


@app.route("/definition/<int:def_id>", methods=["PUT"])
def update_definition(def_id):
    """Edit an existing definition."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Nema podataka"}), 400
    db = get_db()
    existing = db.execute("SELECT * FROM definitions WHERE id=?", (def_id,)).fetchone()
    if not existing:
        db.close()
        return jsonify({"error": "Definicija nije pronadjena"}), 404

    term = data.get("term", existing["term"])
    definition = data.get("definition", existing["definition"])
    explanation = data.get("explanation", existing["explanation"])

    db.execute(
        "UPDATE definitions SET term=?, term_lower=?, definition=?, explanation=? WHERE id=?",
        (term, term.lower(), definition, explanation, def_id)
    )

    # Update related terms if provided
    if "related_terms" in data:
        db.execute("DELETE FROM related_terms WHERE definition_id=?", (def_id,))
        for rt in data["related_terms"]:
            if rt and isinstance(rt, str):
                db.execute("INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)", (def_id, rt.strip()))

    db.commit()
    db.close()
    return jsonify({"status": "ok", "message": f"Definicija '{term}' azurirana."})


@app.route("/definition/<int:def_id>", methods=["DELETE"])
def delete_definition(def_id):
    """Delete a definition."""
    db = get_db()
    existing = db.execute("SELECT term FROM definitions WHERE id=?", (def_id,)).fetchone()
    if not existing:
        db.close()
        return jsonify({"error": "Definicija nije pronadjena"}), 404

    db.execute("DELETE FROM related_terms WHERE definition_id=?", (def_id,))
    db.execute("DELETE FROM definition_images WHERE definition_id=?", (def_id,))
    db.execute("DELETE FROM definitions WHERE id=?", (def_id,))
    db.commit()
    db.close()
    return jsonify({"status": "ok", "message": f"Definicija '{existing['term']}' obrisana."})


@app.route("/image/<int:image_id>")
def get_image(image_id):
    db = get_db()
    img = db.execute("SELECT image_data, mime_type FROM images WHERE id=?", (image_id,)).fetchone()
    db.close()
    if not img:
        return jsonify({"error": "Slika nije pronadjena"}), 404
    return send_file(io.BytesIO(img["image_data"]), mimetype=img["mime_type"])


@app.route("/image/drive/<drive_id>")
def get_image_by_drive_id(drive_id):
    db = get_db()
    img = db.execute("SELECT image_data, mime_type FROM images WHERE drive_id=?", (drive_id,)).fetchone()
    db.close()
    if not img:
        return jsonify({"error": "Slika nije pronadjena"}), 404
    return send_file(io.BytesIO(img["image_data"]), mimetype=img["mime_type"])


@app.route("/illustration-image/<int:ill_id>")
def get_illustration_image(ill_id):
    """Serve a cropped illustration from the source page image."""
    db = get_db()
    ill = db.execute(
        "SELECT il.image_id, il.crop_x, il.crop_y, il.crop_w, il.crop_h, i.image_data, i.mime_type "
        "FROM illustrations il JOIN images i ON i.id = il.image_id WHERE il.id=?",
        (ill_id,)
    ).fetchone()
    db.close()
    if not ill or not ill["image_data"]:
        return jsonify({"error": "Ilustracija nije pronadjena"}), 404

    # If crop covers the whole image (default), just return the original
    if ill["crop_x"] == 0 and ill["crop_y"] == 0 and ill["crop_w"] >= 100 and ill["crop_h"] >= 100:
        return send_file(io.BytesIO(ill["image_data"]), mimetype=ill["mime_type"])

    # Crop the image using PIL
    try:
        img = PILImage.open(io.BytesIO(ill["image_data"]))
        w, h = img.size
        left = int(w * ill["crop_x"] / 100)
        top = int(h * ill["crop_y"] / 100)
        right = int(w * (ill["crop_x"] + ill["crop_w"]) / 100)
        bottom = int(h * (ill["crop_y"] + ill["crop_h"]) / 100)
        # Clamp to image bounds
        left = max(0, min(left, w))
        top = max(0, min(top, h))
        right = max(left + 1, min(right, w))
        bottom = max(top + 1, min(bottom, h))
        cropped = img.crop((left, top, right, bottom))
        buf = io.BytesIO()
        fmt = "JPEG" if ill["mime_type"] == "image/jpeg" else "PNG"
        cropped.save(buf, format=fmt, quality=92)
        buf.seek(0)
        return send_file(buf, mimetype=ill["mime_type"])
    except Exception as e:
        print(f"Crop error: {e}", flush=True)
        return send_file(io.BytesIO(ill["image_data"]), mimetype=ill["mime_type"])


@app.route("/database")
def database_page():
    return render_template("database.html")


@app.route("/database/api")
def database_api():
    db = get_db()
    defs = db.execute("""
        SELECT d.id, d.term, d.definition, d.explanation, d.document_id,
               doc.name as doc_name
        FROM definitions d
        LEFT JOIN documents doc ON d.document_id = doc.id
        ORDER BY d.term
    """).fetchall()

    definitions = []
    for d in defs:
        has_img = db.execute("SELECT 1 FROM definition_images WHERE definition_id=?", (d["id"],)).fetchone()
        source = d["doc_name"] if d["doc_name"] else ("Iz slike" if has_img else "Ugradjena baza")
        definitions.append({
            "id": d["id"], "term": d["term"], "definition": d["definition"],
            "explanation": d["explanation"] or "", "source": source,
            "has_image": bool(has_img),
        })

    imgs = db.execute("SELECT id, name, description, image_text FROM images ORDER BY name").fetchall()
    images = [{"id": i["id"], "name": i["name"], "description": i["description"] or "",
               "has_text": bool(i["image_text"])} for i in imgs]

    stats = {
        "definitions": db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0],
        "images": db.execute("SELECT COUNT(*) FROM images").fetchone()[0],
        "documents": db.execute("SELECT COUNT(*) FROM documents").fetchone()[0],
    }
    db.close()
    return jsonify({"definitions": definitions, "images": images, "stats": stats})


@app.route("/stats")
def stats():
    db = get_db()
    docs = db.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    imgs = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    defs = db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0]
    terms = db.execute("SELECT term FROM definitions ORDER BY term").fetchall()
    db.close()
    return jsonify({
        "documents": docs, "images": imgs, "definitions": defs,
        "terms": [t["term"] for t in terms],
    })


@app.route("/clear-db", methods=["POST"])
def clear_db():
    db = get_db()
    db.executescript("""
        DELETE FROM definition_images;
        DELETE FROM related_terms;
        DELETE FROM definitions;
        DELETE FROM document_pages;
        DELETE FROM documents;
        DELETE FROM images;
    """)
    db.commit()
    db.close()
    return jsonify({"status": "ok"})


# ---------------------------------------------------------------------------
# Step 1: Vision and Mapping — Analyze images, convert to text, title = filename
# Step 2: Document Aggregation — Compile into knowledge base
# Step 3: Data Extraction — Extract bold terms and definitions
# Step 4: Database — Retrieve and generate definitions on demand
# ---------------------------------------------------------------------------

@app.route("/analyze-images", methods=["POST"])
def analyze_images():
    """Process all unanalyzed images: OCR -> knowledge base -> extract terms."""
    db = get_db()
    # Find images not yet in knowledge base
    unprocessed = db.execute("""
        SELECT i.id, i.name, i.mime_type, i.image_data, i.image_text, i.description
        FROM images i
        LEFT JOIN knowledge_base kb ON kb.image_id = i.id
        WHERE kb.id IS NULL
    """).fetchall()

    if not unprocessed:
        already = db.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0]
        db.close()
        return jsonify({"status": "ok", "message": f"Sve slike su vec analizirane. ({already} u bazi znanja)", "processed": 0})

    processed = 0
    errors = []

    for img in unprocessed:
        img_name = img["name"]
        title = os.path.splitext(img_name)[0]  # filename without extension = title

        # Step 1: Vision — analyze image with AI
        if img["image_text"] and img["description"]:
            # Already has OCR data, reuse it
            extracted_text = img["image_text"]
            description = img["description"]
        else:
            # Need AI vision analysis
            vision_result = call_ai_vision(img["image_data"], img["mime_type"])
            if not vision_result:
                errors.append(f"Nije moguce analizirati: {img_name}")
                continue

            extracted_text = vision_result.get("text", "")
            description = vision_result.get("description", "")

            # Update the image record with OCR data
            db.execute(
                "UPDATE images SET image_text=?, description=? WHERE id=?",
                (extracted_text, description, img["id"])
            )

            # Step 3: Extract terms from the image
            vision_terms = vision_result.get("terms", [])
            if vision_terms and isinstance(vision_terms, list):
                for d in vision_terms:
                    term = d.get("term", "").strip()
                    if not term:
                        continue
                    # Check if term already exists
                    existing = db.execute("SELECT id FROM definitions WHERE term_lower=?", (term.lower(),)).fetchone()
                    if existing:
                        # Just link image to existing definition
                        link_exists = db.execute(
                            "SELECT 1 FROM definition_images WHERE definition_id=? AND image_id=?",
                            (existing["id"], img["id"])
                        ).fetchone()
                        if not link_exists:
                            db.execute("INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                                       (existing["id"], img["id"]))
                        continue
                    cur = db.execute(
                        "INSERT INTO definitions (term, term_lower, definition, explanation, document_id, page_numbers) VALUES (?,?,?,?,?,?)",
                        (term, term.lower(), d.get("definition", ""), d.get("explanation", ""), None, json.dumps([1]))
                    )
                    def_id = cur.lastrowid
                    db.execute("INSERT INTO definition_images (definition_id, image_id) VALUES (?,?)",
                               (def_id, img["id"]))
                    for rt in d.get("related_terms", []):
                        if rt and isinstance(rt, str):
                            db.execute("INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)",
                                       (def_id, rt.strip()))

        # Step 2: Aggregate into knowledge base — title = filename
        bold_terms_list = []
        # Extract bold/important terms from OCR text (words in caps or after ':')
        if extracted_text:
            import re as _re
            # Find capitalized multi-word terms and terms before colons
            bold_candidates = _re.findall(r'[A-ZŠĐČĆŽ][A-ZŠĐČĆŽa-zšđčćž]{2,}(?:\s+[A-ZŠĐČĆŽa-zšđčćž]+)*', extracted_text)
            bold_terms_list = list(set(bold_candidates))[:20]

        db.execute(
            "INSERT OR REPLACE INTO knowledge_base (image_id, title, extracted_text, description, bold_terms) VALUES (?,?,?,?,?)",
            (img["id"], title, extracted_text, description, json.dumps(bold_terms_list, ensure_ascii=False))
        )

        processed += 1
        db.commit()
        print(f"Processed image: {title} ({processed}/{len(unprocessed)})", flush=True)

    db.close()
    return jsonify({
        "status": "ok",
        "processed": processed,
        "errors": errors,
        "message": f"Analizirano {processed} slika." + (f" Greske: {len(errors)}" if errors else ""),
    })


@app.route("/knowledge-base")
def knowledge_base_page():
    return render_template("knowledge_base.html")


@app.route("/knowledge-base/api")
def knowledge_base_api():
    """Return the complete compiled knowledge base."""
    db = get_db()
    entries = db.execute("""
        SELECT kb.id, kb.title, kb.extracted_text, kb.description, kb.bold_terms, kb.created_at,
               i.id as image_id, i.name as image_name
        FROM knowledge_base kb
        JOIN images i ON i.id = kb.image_id
        ORDER BY kb.title
    """).fetchall()

    result = []
    for e in entries:
        bold_terms = json.loads(e["bold_terms"]) if e["bold_terms"] else []
        # Find definitions linked to this image
        linked_defs = db.execute("""
            SELECT d.term, d.definition FROM definitions d
            JOIN definition_images di ON di.definition_id = d.id
            WHERE di.image_id = ?
        """, (e["image_id"],)).fetchall()

        result.append({
            "id": e["id"],
            "title": e["title"],
            "image_id": e["image_id"],
            "image_name": e["image_name"],
            "extracted_text": e["extracted_text"] or "",
            "description": e["description"] or "",
            "bold_terms": bold_terms,
            "linked_definitions": [{"term": d["term"], "definition": d["definition"][:150]} for d in linked_defs],
            "created_at": e["created_at"],
        })

    total_text = sum(len(e["extracted_text"]) for e in result)
    total_terms = sum(len(e["bold_terms"]) for e in result)
    total_defs = sum(len(e["linked_definitions"]) for e in result)

    db.close()
    return jsonify({
        "entries": result,
        "stats": {
            "total_images": len(result),
            "total_characters": total_text,
            "total_bold_terms": total_terms,
            "total_linked_definitions": total_defs,
        }
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
