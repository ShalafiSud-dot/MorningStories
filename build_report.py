"""Sestaví dva soubory:
   pribeh.txt - pozdrav, datum a náhodný ranní příběh,
   report.txt - počasí (Open-Meteo) a titulky z RSS kanálů.
Jsou dva, protože Android čte najednou nejvýš zhruba čtyři tisíce znaků."""
import json
import random
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo

# --- NASTAVENÍ --------------------------------------------------------------
FEEDS = [
    "https://DOSAD-ADRESU-RSS-KANALU-1",
    "https://DOSAD-ADRESU-RSS-KANALU-2",
]
LAT, LON = 50.08, 14.43      # dosaď souřadnice svého místa
MAX_PER_FEED = 3             # kolik titulků z jednoho kanálu
MAX_TOTAL = 5                # kolik titulků celkem
# ----------------------------------------------------------------------------

STORIES = [
"""
Na okraji malého městečka stála pekárna, kterou vedla žena jménem Marta. Každé ráno vstávala ve tři hodiny, kdy ještě spaly i kočky na střechách. Nikdo ji k tomu nenutil. Nikdo ji za to nepochválil. Přesto se v té tmavé hodině zvedla z postele, obula si staré papuče a sešla po schodech do dílny.

Nejtěžší byla vždycky první minuta. Postel byla teplá, dům tichý a v hlavě se hned ozval hlásek, který uměl vymyslet padesát důvodů, proč dnes výjimečně zůstat ležet. Marta ten hlásek znala dobře. Nehádala se s ním. Nepřemlouvala ho. Jen se zeptala sama sebe, jestli dokáže udělat jediný krok. Ne celé ráno, ne celý den, jen jeden krok k podlaze. A ten krok vždycky dokázala.

Druhý krok už šel skoro sám. Rozsvítila malou lampu, nasypala mouku do velké dřevěné díže a dolila vlažnou vodu. Když ponořila ruce do těsta, najednou cítila, že je vzhůru. Ne ze síly vůle, ale protože se její tělo zapojilo do práce, kterou dobře znalo. Hlásek v hlavě se ztišil a přestal být důležitý.

Jednou se k ní do pekárny přišel učit mladý chlapec. Díval se, jak Marta pracuje, a po hodině se zeptal: Jak to děláš, že se ti chce? Marta se zasmála. Řekla mu, že se jí nechce skoro nikdy. Že se jí chce až potom, co začne. Že chuť nepřichází před prací, ale uprostřed ní, jako vůně, která se začne šířit teprve tehdy, když je chléb v peci.

Chlapec chvíli přemýšlel a pak se zeptal, proč tedy vstává tak brzy. Marta ukázala k oknu. Venku se právě rozednívalo a na dlažbě před pekárnou se objevili první lidé. Dělník s termoskou, zdravotní sestra po noční službě, babička s nákupní taškou. Každý z nich si vzal svůj chléb a každý odešel o trochu spokojenější, než přišel. Marta řekla, že nevstává kvůli chlebu. Vstává kvůli tomu, aby ten, kdo ráno vyjde z domu, našel něco teplého a hotového.

Ty dnes nemusíš péct pro celé město. Možná nemáš žádnou pec ani žádné těsto. Ale máš něco, co se hotové samo neudělá: svůj den. Je jako těsto, které čeká na ruce. Pokud ho necháš ležet, zůstane studené a lepkavé. Pokud ho začneš zpracovávat, i kdyby jen pár minut, začne se měnit pod tvýma rukama.

Proto se dnes ráno nesnaž vyhrát celý den. Zeptej se jen sebe, jestli dokážeš udělat jeden jediný krok. Posadit se na posteli. Postavit nohy na zem. Napít se vody. Otevřít okno a nadechnout se. Jeden krok je malý a skoro nic neváží. Ale je to přesně ten krok, který rozhoduje, jestli se den stane tvým, nebo ti jen proteče kolem.

A pak udělej druhý. Ten už půjde skoro sám, přesně jako u Marty. Až se jednou večer ohlédneš, uvidíš, že celý dobrý den se skládal z takových malých rozhodnutí, která nikdo neviděl a nikdo nepochválil. Ale tobě patří a nikdo ti je nevezme.
""",
"""
Na kraji vesnice žil zahradník jménem Josef, o kterém se říkalo, že má zelené ruce. Každé ráno ještě před snídaní vycházel na zahradu s plechovou konví a zaléval. Mezi záhony zeleniny, kterou sklidí za pár týdnů, stál i malý dubový stromek, sotva vyšší než jeho koleno. Josef ho zaléval stejně pečlivě jako rajčata, i když dobře věděl, že z toho stromku vyroste rozložitá koruna teprve za sto let.

Sousedé se tomu smáli. Říkali mu, že zalévá budoucnost, kterou nikdy neuvidí. Že strom, který on dnes zalije, bude jednou dávat stín lidem, kteří o něm nebudou nic vědět. Josef se na ně vždycky jen usmál a šel dál. Jednou ho ale zastavila mladá učitelka, která se přistěhovala do vsi, a zeptala se vážně: Nezdá se vám to zbytečné?

Josef odložil konev a chvíli mlčel. Pak ukázal na strom na druhém konci zahrady, mohutný, rozložitý, s větvemi tak širokými, že pod nimi mohlo sedět deset lidí. Řekl jí, že ten strom zasadil jeho dědeček dávno před jeho narozením. Josef ho tedy nikdy neviděl jako sazenici. Přesto každé léto dával jeho rodině chladný stín, a to přesně proto, že někdo kdysi vstával ráno a zaléval, i když na výsledek nikdo nečekal.

Učitelka se zamyslela. Zeptala se, jak vydrží denně dělat něco, co nepřináší okamžitou radost. Josef odpověděl, že radost nehledá v dubu, ale v samotném zalévání. Že každé ráno, kdy drží konev, voda teče, země se sytě zbarví a stromek se v ranním světle chvěje, je malý a úplný zážitek sám o sobě. Že v tom není žádné čekání na odměnu. Odměna je v tom, že dělá věc, kterou považuje za správnou.

Lidé často čekají, že se z velkých změn stane velký okamžik. Že jednoho dne se zvednou a budou jiní. Ale změna se skoro nikdy neděje takhle. Děje se pomalu, v malých ranních rozhodnutích, která nikdo nevidí. Ve sklenici vody. V deseti minutách protažení. V jedné stránce knihy. V jedné větě napsané do sešitu. Dnes to vypadá nepatrně, ale za rok z toho jsou kořeny a za deset let strom.

Josefovi sousedé po letech zjistili, že z jeho dubu vyrostla nejkrásnější věc široko daleko. Lidé z okolí přicházeli o prázdninách pod jeho korunu a děti se houpaly na jeho větvích. Nikdo se už nesmál. A Josef, už velmi starý, seděl na lavičce pod ním a říkal, že největší zázrak byl ten, že se na nic nečekalo. Jen se každé ráno vstalo a zalilo.

Dnešní ráno je tvoje zalévání. Nemusíš zalévat všechno najednou. Vyber jednu věc, na které ti záleží a kterou dlouho odkládáš. Možná je to jazyk, který se učíš. Cvičení. Psaní. Úklid, který ti brání v klidu. Dej jí dnes jen malou dávku vody. Pět minut. Jednu stránku. Jeden telefonát. A pak jdi dál, bez netrpělivého koukání, jestli už něco roste. Roste. Jen to neumí růst, když se na to díváš.
""",
"""
Eva stála před úsvitem u základního tábora a dívala se na horu, na kterou se chystala už tři roky. Hora byla celá schovaná v mlze, jen občas se z oparu vynořil bílý hřeben a zase zmizel. Eva měla v batohu všechno, co potřebovala, ale uvnitř cítila tíhu. Cesta nahoru trvá několik dní. Je dlouhá, studená a plná míst, kde se člověk může zastavit nebo vrátit.

Starý průvodce jménem Pasang seděl vedle ní u malého ohně a pil čaj. Všiml si jejího výrazu a nic neříkal. Teprve po chvíli se zeptal, na co se dívá. Eva odpověděla, že na vrchol. Pasang přikývl a řekl, že právě to dělá většina lidí, kteří nikdy nedojdou. Dívají se na vrchol tak dlouho, až je jeho vzdálenost úplně ochromí.

Eva se zasmála, ale hned potom pochopila, že to není vtip. Pasang vstal a ukázal jí cestu před nimi. Řekl, že on na žádnou horu nikdy nevystupuje. Jde jen prvních sto kroků. Pak dalších sto. Nemyslí na výšku, protože na ni z blízka stejně nevidí. Myslí na kámen před botou, na rytmus dechu a na tvar dalšího kroku. A to je celé tajemství.

Vyrazili za svítání. Prvních sto kroků bylo těžkých, protože tělo nechtělo opustit teplo ohně. Druhých sto už bylo snazších. U třetí stovky se Eva přistihla, že přestala přemýšlet o celé hoře. Počítala jen kroky. Dech, krok, dech, krok. Vrchol zmizel z její mysli a nahradil ho jednoduchý rytmus.

Odpoledne je zasáhla vichřice. Museli se schovat za velký balvan a čekat. Eva na té cestě poprvé pocítila skutečný strach a chtěla se vrátit. Pasang jí ale tiše řekl, že strach není znamení, že má zastavit. Je to jen znamení, že dělá něco, na čem jí záleží. Dodal, že hory lidem neberou odvahu. Berou jim iluzi, že mohou všechno přeskočit.

V noci, v malém stanu, se Eva zeptala Pasanga, kolik hor už vystoupal. Pasang pokrčil rameny a řekl, že nepočítá hory, ale rána. Že každé z nich začalo stejně: chodidly na studené zemi, dlouhým výdechem a rozhodnutím udělat první krok dřív, než přijde přesvědčivá výmluva. Hora se prý nemění. Mění se jen to, jak se člověk ráno rozhodne.

Když vichřice ustala, pokračovali. Za tři dny stála Eva na vrcholu. Nebyl to největší okamžik jejího života, jak čekala. Byl to klidný, tichý okamžik, jako když dokončíš větu. A když se ohlédla dolů, viděla jedinou dlouhou stezku, složenou z tisíců drobných rozhodnutí.

Dnešní ráno ti možná také připadá jako úpatí velké hory. Práce, povinnosti, lidé, kteří čekají. Jakmile se podíváš na celou horu, bude těžká. Proto se na ni nedívej. Podívej se jen na prvních sto kroků. Vstát. Napít se vody. Protáhnout záda. Nadechnout se u otevřeného okna. To zvládneš, i když se ti nechce. A potom dalších sto kroků, třeba osprchovat se a obléknout. A další.

Večer se ohlédneš a uvidíš, jak dlouhá cesta je za tebou. Hory se nevyhrávají silou ani velkou odvahou. Vyhrávají se tím, že člověk udělá další krok, i když nevidí cíl.
""",
"""
V úzké uličce staré čtvrti stála kovárna, ve které pracoval kovář jménem Anton. Jeho dílnu poznali lidé podle zvuku. Každé ráno, ještě než se město úplně probudilo, se z ní ozývaly pravidelné údery kladiva, hluboké a klidné jako tlukot srdce. Říkalo se, že podle Antona se dají řídit hodiny.

Kovář měl jedno pravidlo, které opakoval každému učni. Železo se musí kout, dokud je žhavé. Když vychladne, už se nedá tvarovat, jenom lámat. Proto začínal vždycky hned, jakmile oheň dostatečně rozhořel. Ne později, ne po kávě, ne až se uklidí dílna. Hned, dokud je kov poddajný.

Jednou za ním přišla dívka, která se chtěla stát kovářkou. Byla nadšená, plná plánů a nápadů, a hned první ráno se pustila do práce. Po hodině ale zjistila, že jí kladivo klouže z ruky. Dílna byla horká, ruce se jí třásly a v hlavě jí běžel zástup myšlenek. Co si o ní řeknou ostatní, jestli to dokáže, jestli to má smysl. Odložila kladivo a řekla Antonovi, že dnes na to nemá náladu.

Anton se usmál a podal jí kleště s rozžhaveným kusem železa. Řekl, že nálada je jako počasí. Přichází a odchází a člověk ji neovládá. Ale kladivo ovládat může. Prostě udeř, řekl. Jednou. Pak ještě jednou. Dívka neochotně udeřila. Železo se pod úderem lehce prohnulo. Udeřila znovu. A potom ještě, a ještě, a po chvíli zjistila, že se jí třes rukou ztratil a nálada se vrátila. Nepřišla před prací. Přišla s ní.

Anton jí vysvětlil, že tohle je největší omyl, kterého se lidé dopouštějí. Čekají, až budou mít dobrou náladu, a teprve potom začnou. Ve skutečnosti to funguje opačně. Nálada následuje čin, nikoli naopak. Kdo čeká na chuť, čeká někdy celý život.

Dívka u Antona zůstala dalších deset let a kovářství se stalo jejím řemeslem. Když se jí někdo ptal, v čem je tajemství dobrého kováře, odpovídala pokaždé stejně. Že není v síle paží ani v nejlepším železe. Je ve zvyku začít, i když se nechce, a v ochotě udělat první úder nedokonale. Dokonalý úder prý přijde až po stovkách těch nedokonalých.

Ráno je tvoje žhavé železo. První hodina dne je chvíle, kdy jsi nejpoddajnější, protože ti ještě nezaplnily hlavu cizí starosti, cizí zprávy ani cizí očekávání. Je to krátké okno, ve kterém můžeš vtisknout dni tvar. Pokud ho použiješ pro sebe, zbytek dne se podle něj narovná. Pokud ho necháš zaplnit telefonem, poštou a cizími prioritami, vychladne dřív, než ho vezmeš do ruky.

Nemusíš dělat nic velkého. Stačí, když si první hodinu vezmeš jako dílnu. Posadíš se, rozsvítíš a uděláš jednu věc, která je tvoje. Třeba si napíšeš tři řádky. Protáhneš se. Naplánuješ nejdůležitější úkol dne a začneš na něm pracovat dřív, než tě něco vyruší.

Až budeš mít pocit, že se ti nechce, vzpomeň si na dívku s kladivem. Nálada není podmínka. Je jen vedlejší produkt práce. Udeř poprvé a nech železo, aby ti ukázalo, co z něj může být.
""",
"""
V horském městečku stála na náměstí věž s velkými hodinami a o ty se starala hodinářka jménem Helena. Nebyla to snadná práce. Mechanismus byl starý, ozubená kola se daly dát dohromady jen s trpělivostí a jeden špatný pohyb znamenal, že celé městečko bude mít zpoždění. Helena přesto své hodiny milovala.

Každé ráno vstávala před svítáním a jako první věc vyšla po devadesáti dvou schodech nahoru do věže. Neměla na to žádný pádný důvod. Mohla natahovat hodiny později, nikdo by si nevšiml. Jenže ona věděla, že lidé se dívají na věž, aniž o tom přemýšlejí. Řídí se podle ní. Pekař odhaduje, kdy otevřít. Děti vědí, kdy vyrazit do školy. Staří lidé poznávají, že je čas na polévku. Celé městečko si zvyklo, že věž ukazuje správný čas.

Jednoho dne se jí zeptal mladý učeň, proč nezačne den radši pomalu, třeba kávou a časopisem, a na věž nejde později. Helena se dlouze podívala z okna věže a řekla, že hodiny jsou jako ráno každého z nás. To, jak je nastavíme na začátku, rozhoduje o tom, jak půjdou celý den. Když ráno uspěchaně tlačíš a nestíháš, den se rozsype na malá zpoždění, která se postupně nasčítají. Když ráno začneš klidně, den má rytmus.

Učeň se zeptal, jestli to znamená, že každé ráno musí být dokonalé. Helena se zasmála. Řekla, že ne. Že hodiny se někdy zpozdí, někdy předbíhají a občas je vítr rozhodí. Neznamená to, že jsou špatné. Znamená to, že je potřeba je každý den znovu naladit. Žádné ráno nemusí být bezchybné. Musí být jen úmyslné.

To je rozdíl, který Helena vždycky zdůrazňovala. Úmyslné ráno není to, ve kterém všechno stihneš. Je to to, ve kterém víš, kam míříš. Je v něm chvíle ticha, nádech, pohled z okna. Jedna věta, kterou si řekneš, než se pustíš do světa. A tvoje ruce se pak chovají, jako by věděly, co dělají.

Jednou v zimě zasáhla městečko sněhová bouře a věžní hodiny zamrzly. Helena šla nahoru i tak, celá promrzlá, a ručně je rozhýbala. Lidé dole nevěděli, jak těžké to bylo. Viděli jen, že věž ukazuje správný čas a že se dá spolehnout, že den začne. Právě tehdy pochopila, že její práce není o dokonalých hodinách, ale o tom, že se člověk objeví a pokusí se, i když je mu zima a nikdo se nedívá.

Dnešní ráno je taková věž. Nemusíš dnes předběhnout nikoho, ani sebe. Stačí, když si nastavíš tempo, které chceš. Zpomal. Pomalu se nadechni. Nech si pět minut jen pro sebe, než na tebe dolehne první zpráva. Protáhni se, napij se vody a dej si jeden záměr. Jednu větu o tom, jaký den chceš mít. Možná klidný. Možná soustředěný. Možná laskavý k sobě i k ostatním.

A potom jdi. Hodiny tvého dne se naladí podle toho, co jsi mu dala na začátku. Ostatní lidé možná nikdy nezjistí, co se stalo na začátku tvého dne. Ale celé městečko tvého dne to pozná, protože tiše půjde podle tebe.
""",
]

DNY = ["pondělí", "úterý", "středa", "čtvrtek", "pátek", "sobota", "neděle"]
MESICE = ["ledna", "února", "března", "dubna", "května", "června",
          "července", "srpna", "září", "října", "listopadu", "prosince"]
ATOM = "{http://www.w3.org/2005/Atom}"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "report-bot"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def titles(url):
    root = ET.fromstring(get(url))
    items = root.findall(".//item") or root.findall(".//" + ATOM + "entry")
    out = []
    for it in items[:MAX_PER_FEED]:
        t = it.find("title")
        if t is None:
            t = it.find(ATOM + "title")
        if t is not None and t.text:
            out.append(re.sub(r"\s+", " ", t.text).strip().rstrip("."))
    return out


def weather():
    url = ("https://api.open-meteo.com/v1/forecast"
           f"?latitude={LAT}&longitude={LON}"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
           "&timezone=Europe%2FPrague&forecast_days=1")
    d = json.loads(get(url))["daily"]
    lo, hi = round(d["temperature_2m_min"][0]), round(d["temperature_2m_max"][0])
    rain = d["precipitation_probability_max"][0]
    return f"Počasí: teploty mezi {lo} a {hi} stupni, pravděpodobnost srážek {rain} procent."


def main():
    now = datetime.now(ZoneInfo("Europe/Prague"))
    story = random.choice(STORIES).strip()
    head = f"Dobré ráno. Dnes je {DNY[now.weekday()]} {now.day}. {MESICE[now.month - 1]}. Ranní příběh.\n\n"
    text = head + story + "\n"
    if len(text) > 3900:
        print("POZOR: příběh je delší než 3900 znaků, Android ho nemusí přečíst celý")
    with open("pribeh.txt", "w", encoding="utf-8") as f:
        f.write(text)

    parts = []
    try:
        parts.append(weather())
    except Exception as e:
        print("počasí selhalo:", e)
    news = []
    for url in FEEDS:
        try:
            news += titles(url)
        except Exception as e:
            print("kanál selhal:", url, e)
    if news:
        parts.append("Zprávy. " + " ".join(n + "." for n in news[:MAX_TOTAL]))
    if not parts:
        parts.append("Dnes se nepodařilo stáhnout počasí ani zprávy.")
    with open("report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")


if __name__ == "__main__":
    main()
