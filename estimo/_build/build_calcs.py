#!/usr/bin/env python3
"""Builds the free calculator pages (PL + EN) under estimo/.

Run from anywhere: python3 estimo/_build/build_calcs.py
The maths lives in estimo/calc/engine.js (a 1:1 port of the app's calculators); this only writes the pages.
Jekyll skips folders starting with "_", so this script is not served.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # estimo/
BASE = "https://jgcoders.github.io/estimo/"
APP_STORE = "https://apps.apple.com/app/estimo-quotes-estimates/id6831534068"
PLAY = "https://play.google.com/store/apps/details?id=com.jgc.estimo"

SLUGS = {
    "paint": {"pl": "kalkulator-farby", "en": "paint-calculator"},
    "tiles": {"pl": "kalkulator-plytek", "en": "tile-calculator"},
    "screed": {"pl": "kalkulator-wylewki", "en": "screed-calculator"},
}

UI = {
    "pl": {
        "length": "Długość (m)", "width": "Szerokość (m)", "height": "Wysokość (m)",
        "result": "Wynik", "how": "Jak liczymy", "faq": "Pytania", "others": "Inne darmowe kalkulatory",
        "get": "Pobierz z", "langlink": "English", "home": "Aplikacja Estimo",
        "cta_h": "Z wyniku do wyceny dla klienta",
        "cta_p": "Te same kalkulatory są w aplikacji Estimo. Mierzysz pokój raz, a farba, płytki i wylewka liczą się z tych samych wymiarów. Dodajesz swoje stawki i wysyłasz klientowi czytelną wycenę w PDF mailem albo WhatsAppem, zanim odjedziesz spod domu.",
        "cta_free": "Wyceny i kalkulatory są za darmo, bez limitu. Pro (wynik kalkulatora prosto do wyceny, Twoje logo na PDF) ma 7 dni za darmo.",
        "names": {"paint": "Kalkulator farby", "tiles": "Kalkulator płytek i paneli", "screed": "Kalkulator wylewki i betonu"},
        "area_room": "Z wymiarów pokoju", "area_manual": "Znam metraż", "area": "Powierzchnia (m²)",
        "waste": "Zapas (%)",
    },
    "en": {
        "length": "Length (m)", "width": "Width (m)", "height": "Height (m)",
        "result": "Result", "how": "How it works", "faq": "Questions", "others": "More free calculators",
        "get": "Get it on", "langlink": "Polski", "home": "Estimo app",
        "cta_h": "From the result to a quote for your customer",
        "cta_p": "The same calculators are in the Estimo app. Measure a room once and paint, tiles and screed all work from it. Add your rates and send the customer a clean PDF quote by email or WhatsApp before you leave the drive.",
        "cta_free": "Quotes and calculators are free with no limit. Pro (calculator straight into the quote, your logo on the PDF) has a 7-day free trial.",
        "names": {"paint": "Paint calculator", "tiles": "Tile & flooring calculator", "screed": "Screed & concrete calculator"},
        "area_room": "From the room size", "area_manual": "I know the area", "area": "Area (m²)",
        "waste": "Spare (%)",
    },
}

PAGES = {
    ("paint", "pl"): {
        "title": "Kalkulator farby – ile farby na pokój? | Estimo",
        "desc": "Darmowy kalkulator farby. Podaj wymiary pokoju, drzwi, okna i liczbę warstw, a dostaniesz litry i puszki do kupienia (1; 2,5; 5; 10 l).",
        "h1": "Kalkulator farby: ile farby na pokój?",
        "lead": "Wpisz wymiary pokoju, odejmij drzwi i okna, a kalkulator policzy litry i dobierze puszki tak, żeby zostało jak najmniej farby.",
        "how": [
            "Powierzchnia ścian = 2 × (długość + szerokość) × wysokość, minus drzwi i okna. Sufit = długość × szerokość.",
            "Litry = powierzchnia × liczba warstw ÷ wydajność farby (m² z litra, jest na puszce) + zapas.",
            "Puszki dobieramy tak, żeby zostało jak najmniej farby, ale bez kupowania kilku małych zamiast jednej dużej. Na 8,4 l weźmiesz jedną puszkę 10 l, a nie 5 + 2,5 + 1.",
        ],
        "faq": [
            ("Ile farby na 1 m² ściany?", "Przy wydajności 10 m²/l jedna warstwa to ok. 0,1 l na m², dwie warstwy ok. 0,2 l. Wydajność sprawdź na puszce, bo bywa różna."),
            ("Ile farby na pokój 5 × 4 m?", "Przy wysokości 2,5 m, jednych drzwiach (0,9 × 2 m) i jednym oknie (1,2 × 1,5 m) ściany mają 41,4 m². Dwie warstwy farby o wydajności 10 m²/l z 10% zapasu to 9,11 l, czyli jedna puszka 10 l."),
            ("Ile warstw malować?", "Zwykle dwie. Trzecią dokłada się np. przy zmianie ciemnego koloru na jasny. Zmień liczbę warstw w kalkulatorze, a wynik przeliczy się od razu."),
            ("Po co zapas?", "Zapas pokrywa poprawki, chłonne podłoże i farbę, która zostaje na wałku i w kuwecie. Domyślnie 10%, możesz go zmienić."),
        ],
    },
    ("paint", "en"): {
        "title": "Paint calculator – how much paint for a room? | Estimo",
        "desc": "Free paint calculator. Enter the room size, doors, windows and coats and get the litres and the tins to buy (1, 2.5, 5, 10 L).",
        "h1": "Paint calculator: how much paint do I need?",
        "lead": "Enter the room size, take off the doors and windows, and the calculator works out the litres and picks the tins so you're left with as little as possible.",
        "how": [
            "Wall area = 2 × (length + width) × height, minus doors and windows. Ceiling = length × width.",
            "Litres = area × coats ÷ coverage (m² per litre, printed on the tin) + spare.",
            "Tins are picked for the least paint left over, without buying several small tins instead of one big one. For 8.4 L you get one 10 L tin, not 5 + 2.5 + 1.",
        ],
        "faq": [
            ("How much paint per m² of wall?", "At a coverage of 10 m²/L, one coat takes about 0.1 L per m² and two coats about 0.2 L. Check the coverage on the tin, it varies."),
            ("How much paint for a 5 × 4 m room?", "With a 2.5 m ceiling height, one door (0.9 × 2 m) and one window (1.2 × 1.5 m) the walls are 41.4 m². Two coats at 10 m²/L with 10% spare is 9.11 L, so one 10 L tin."),
            ("How many coats?", "Usually two. A third is common when going from a dark colour to a light one. Change the coats in the calculator and the result updates straight away."),
            ("Why add spare?", "Spare covers touch-ups, thirsty surfaces and the paint left in the roller and tray. It's 10% by default and you can change it."),
        ],
    },
    ("tiles", "pl"): {
        "title": "Kalkulator płytek i paneli – ile płytek na m²? | Estimo",
        "desc": "Darmowy kalkulator płytek i paneli. Podaj metraż, format płytki, fugę i układ (prosto, skos, jodełka). Wynik w sztukach i pełnych opakowaniach.",
        "h1": "Kalkulator płytek: ile płytek na podłogę?",
        "lead": "Podaj metraż albo wymiary pokoju, format płytki i fugę. Kalkulator doliczy zapas na docinki według układu i policzy sztuki oraz pełne opakowania.",
        "how": [
            "Każda płytka zajmuje swoją powierzchnię plus fugę: (długość + fuga) × (szerokość + fuga).",
            "Sztuki = metraż + zapas na docinki ÷ powierzchnia jednej płytki z fugą, zaokrąglone w górę.",
            "Zapas zależy od układu: prosto 10%, po skosie 15%, jodełka 20%. Podaj, ile m² jest w opakowaniu, a policzymy pełne paczki.",
        ],
        "faq": [
            ("Ile płytek 60 × 60 na 10 m²?", "Z fugą 3 mm i układem prostym (10% zapasu) wychodzi 31 płytek. W jodełkę (20% zapasu) 34 płytki."),
            ("O ile więcej płytek na jodełkę?", "Na 21,32 m² płytek 60 × 60 z fugą 3 mm: prosto 65 sztuk, po skosie 68, w jodełkę 71. Różnica to zapas na docinki."),
            ("Ile zapasu na płytki?", "Typowo 10% przy układzie prostym, 15% po skosie i 20% w jodełkę. Przy dużych formatach i wielu narożnikach warto dać więcej."),
            ("Czy kalkulator liczy panele?", "Tak. Wybierz panele: domyślnie 120 × 20 cm bez fugi. Wpisz metraż z opakowania, a dostaniesz liczbę paczek."),
        ],
    },
    ("tiles", "en"): {
        "title": "Tile calculator – how many tiles do I need? | Estimo",
        "desc": "Free tile and flooring calculator. Enter the area, tile size, joint and pattern (straight, diagonal, herringbone). Get tiles and full boxes to buy.",
        "h1": "Tile calculator: how many tiles do I need?",
        "lead": "Enter the area or room size, the tile size and the joint. The calculator adds cutting waste for the pattern and works out the tiles and full boxes.",
        "how": [
            "Each tile takes its own face plus one joint: (length + joint) × (width + joint).",
            "Tiles = area + cutting waste ÷ one tile with its joint, rounded up.",
            "Waste depends on the pattern: straight 10%, diagonal 15%, herringbone 20%. Enter the m² per box and you get full boxes.",
        ],
        "faq": [
            ("How many 60 × 60 tiles for 10 m²?", "With a 3 mm joint laid straight (10% waste) it's 31 tiles. In herringbone (20% waste) it's 34."),
            ("How many more tiles for herringbone?", "For 21.32 m² of 60 × 60 tiles with a 3 mm joint: straight 65 tiles, diagonal 68, herringbone 71. The difference is the cutting waste."),
            ("How much waste should I allow?", "Typically 10% laid straight, 15% diagonal and 20% herringbone. Large formats and lots of corners need more."),
            ("Does it work for laminate or wood flooring?", "Yes. Choose flooring: it starts at 120 × 20 cm boards with no joint. Enter the m² per pack to get the packs to buy."),
        ],
    },
    ("screed", "pl"): {
        "title": "Kalkulator wylewki i betonu – ile worków? | Estimo",
        "desc": "Darmowy kalkulator wylewki i betonu. Podaj metraż i grubość, a policzymy m³, kilogramy i worki (np. 25 kg) albo ile betonu towarowego zamówić.",
        "h1": "Kalkulator wylewki: ile worków na podłogę?",
        "lead": "Podaj metraż i grubość wylewki. Kalkulator policzy objętość z zapasem i powie, ile worków kupić albo ile m³ betonu towarowego zamówić.",
        "how": [
            "Objętość = powierzchnia × grubość + zapas (domyślnie 5%).",
            "Worki z gęstości: objętość × gęstość mieszanki (domyślnie 2000 kg/m³) ÷ waga worka. Albo z wydajności worka, jeśli producent podaje litry.",
            "Beton towarowy zamawia się w krokach (np. co 0,1 m³), więc wynik zaokrąglamy w górę do pełnego kroku.",
        ],
        "faq": [
            ("Ile worków wylewki na 20 m² przy 5 cm?", "20 m² × 5 cm z 5% zapasu to 1,05 m³. Przy gęstości 2000 kg/m³ to 2100 kg, czyli 84 worki po 25 kg."),
            ("Ile betonu na 1 m² przy 10 cm?", "0,1 m³ na każdy m² (bez zapasu). Przy 5% zapasu 0,105 m³."),
            ("Skąd wziąć gęstość lub wydajność?", "Z worka lub karty technicznej. Jeśli producent podaje, ile litrów zaprawy daje worek, wybierz liczenie z wydajności."),
            ("Beton towarowy czy worki?", "Przy większych powierzchniach zwykle opłaca się beton towarowy. Przełącz tryb, a kalkulator poda, ile m³ zamówić."),
        ],
    },
    ("screed", "en"): {
        "title": "Screed calculator – how many bags? | Estimo",
        "desc": "Free screed and concrete calculator. Enter the area and depth and get the m³, kilograms and bags (e.g. 25 kg) or the ready-mix to order.",
        "h1": "Screed calculator: how many bags do I need?",
        "lead": "Enter the floor area and the screed depth. The calculator works out the volume with spare and tells you the bags to buy or the ready-mix to order.",
        "how": [
            "Volume = area × depth + spare (5% by default).",
            "Bags by density: volume × mix density (2000 kg/m³ by default) ÷ bag weight. Or by yield, if the bag says how many litres it makes.",
            "Ready-mix is ordered in steps (e.g. 0.1 m³), so the result is rounded up to a full step.",
        ],
        "faq": [
            ("How many bags of screed for 20 m² at 50 mm?", "20 m² × 5 cm with 5% spare is 1.05 m³. At 2000 kg/m³ that's 2100 kg, or 84 bags of 25 kg."),
            ("How much concrete per m² at 100 mm?", "0.1 m³ for every m² (without spare). With 5% spare, 0.105 m³."),
            ("Where do I find the density or yield?", "On the bag or the data sheet. If the maker gives the litres one bag makes, switch to yield."),
            ("Ready-mix or bags?", "For bigger floors ready-mix usually pays off. Switch the mode and the calculator tells you how many m³ to order."),
        ],
    },
}


def e(s):
    return html.escape(s, quote=True)


def field(name, label, value, extra=""):
    return f'<label class="f">{e(label)}<input name="{name}" inputmode="decimal" value="{e(value)}"{extra}></label>'


def area_fields(lang, length="5", width="4"):
    u = UI[lang]
    return f"""
      <fieldset><div class="chips">
        <label><input type="radio" name="areaMode" value="room" checked> {e(u['area_room'])}</label>
        <label><input type="radio" name="areaMode" value="manual"> {e(u['area_manual'])}</label>
      </div></fieldset>
      <div class="grid" style="margin-top:12px" data-show="areaMode=room">
        {field('roomLength', u['length'], length)}
        {field('width', u['width'], width)}
      </div>
      <div class="grid" style="margin-top:12px" data-show="areaMode=manual">
        {field('area', u['area'], '20')}
      </div>"""


def form_paint(lang):
    u = UI[lang]
    pl = lang == "pl"
    dec = (lambda v: v.replace(".", ",")) if pl else (lambda v: v)
    cans = ["0.75", "1", "2.5", "3", "5", "10", "15"]
    default = {"1", "2.5", "5", "10"}
    chips = "".join(
        f'<label><input type="checkbox" name="can" value="{c}"{" checked" if c in default else ""}> {dec(c)} {"l" if pl else "L"}</label>'
        for c in cans
    )
    return f"""
    <form id="calc" class="card" data-calc="paint" autocomplete="off">
      <div class="grid">
        {field('roomLength', u['length'], dec('5'))}
        {field('width', u['width'], dec('4'))}
        {field('height', u['height'], dec('2.5'))}
      </div>
      <div class="row">
        {field('doors', 'Drzwi (szt.)' if pl else 'Doors', '1')}
        {field('doorW', 'Szer. drzwi (m)' if pl else 'Door width (m)', dec('0.9'))}
        {field('doorH', 'Wys. drzwi (m)' if pl else 'Door height (m)', dec('2'))}
      </div>
      <div class="row">
        {field('windows', 'Okna (szt.)' if pl else 'Windows', '1')}
        {field('winW', 'Szer. okna (m)' if pl else 'Window width (m)', dec('1.2'))}
        {field('winH', 'Wys. okna (m)' if pl else 'Window height (m)', dec('1.5'))}
      </div>
      <fieldset><legend>{'Co malujesz' if pl else 'Surfaces'}</legend><div class="chips">
        <label><input type="checkbox" name="walls" checked> {'Ściany' if pl else 'Walls'}</label>
        <label><input type="checkbox" name="ceiling"> {'Sufit' if pl else 'Ceiling'}</label>
      </div></fieldset>
      <div class="row">
        {field('coats', 'Warstwy' if pl else 'Coats', '2')}
        {field('coverage', 'Wydajność (m²/l)' if pl else 'Coverage (m²/L)', '10')}
        {field('waste', u['waste'], '10')}
      </div>
      <fieldset><legend>{'Dostępne puszki' if pl else 'Tin sizes on sale'}</legend><div class="chips">{chips}</div></fieldset>
    </form>"""


def form_tiles(lang):
    u = UI[lang]
    pl = lang == "pl"
    return f"""
    <form id="calc" class="card" data-calc="tiles" autocomplete="off">
      <div class="row" style="margin-top:0">
        <label class="f">{'Materiał' if pl else 'Material'}<select name="material">
          <option value="tiles">{'Płytki' if pl else 'Tiles'}</option>
          <option value="panels">{'Panele' if pl else 'Flooring boards'}</option>
        </select></label>
        <label class="f">{'Układ' if pl else 'Pattern'}<select name="pattern">
          <option value="straight">{'Prosto' if pl else 'Straight'}</option>
          <option value="diagonal">{'Po skosie' if pl else 'Diagonal'}</option>
          <option value="herringbone">{'Jodełka' if pl else 'Herringbone'}</option>
        </select></label>
      </div>
      {area_fields(lang)}
      <div class="row">
        {field('tileLength', 'Długość płytki (cm)' if pl else 'Tile length (cm)', '60')}
        {field('tileWidth', 'Szerokość płytki (cm)' if pl else 'Tile width (cm)', '60')}
        <div data-show="material=tiles">{field('joint', 'Fuga (mm)' if pl else 'Joint (mm)', '3')}</div>
      </div>
      <div class="row">
        {field('waste', u['waste'], '10')}
        {field('boxArea', 'm² w opakowaniu (opcjonalnie)' if pl else 'm² per box (optional)', '', ' placeholder="1,44"' if pl else ' placeholder="1.44"')}
      </div>
    </form>"""


def form_screed(lang):
    u = UI[lang]
    pl = lang == "pl"
    return f"""
    <form id="calc" class="card" data-calc="screed" autocomplete="off">
      {area_fields(lang)}
      <div class="row">
        {field('thickness', 'Grubość (cm)' if pl else 'Depth (cm)', '5')}
        {field('waste', u['waste'], '5')}
      </div>
      <fieldset><legend>{'Jak kupujesz' if pl else 'How you buy it'}</legend><div class="chips">
        <label><input type="radio" name="mode" value="bags" checked> {'Worki' if pl else 'Bags'}</label>
        <label><input type="radio" name="mode" value="readymix"> {'Beton towarowy' if pl else 'Ready-mix'}</label>
      </div></fieldset>
      <div data-show="mode=bags">
        <div class="row">
          {field('bagWeight', 'Waga worka (kg)' if pl else 'Bag weight (kg)', '25')}
          <label class="f">{'Liczenie' if pl else 'Work out by'}<select name="yieldMode">
            <option value="density">{'Gęstość' if pl else 'Density'}</option>
            <option value="bag">{'Wydajność' if pl else 'Bag yield'}</option>
          </select></label>
          <div data-show="yieldMode=density">{field('density', 'Gęstość (kg/m³)' if pl else 'Density (kg/m³)', '2000')}</div>
          <div data-show="yieldMode=bag">{field('bagYield', 'Litrów z worka' if pl else 'Litres per bag', '12,5' if pl else '12.5')}</div>
        </div>
      </div>
      <div data-show="mode=readymix">
        <div class="row">{field('orderStep', 'Zamawiane co (m³)' if pl else 'Ordered in steps of (m³)', '0,1' if pl else '0.1')}</div>
      </div>
    </form>"""


FORMS = {"paint": form_paint, "tiles": form_tiles, "screed": form_screed}


def page(kind, lang):
    u = UI[lang]
    p = PAGES[(kind, lang)]
    other = "en" if lang == "pl" else "pl"
    url = BASE + SLUGS[kind][lang] + "/"
    other_url = BASE + SLUGS[kind][other] + "/"
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]
        ],
    }
    app_ld = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": u["names"][kind],
        "url": url,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Any",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "PLN" if lang == "pl" else "GBP"},
        "inLanguage": lang,
    }
    how = "".join(f"<li>{e(x)}</li>" for x in p["how"])
    faq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in p["faq"])
    others = "".join(
        f'<a href="../{SLUGS[k][lang]}/">{e(u["names"][k])}</a>' for k in SLUGS if k != kind
    )
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(p['title'])}</title>
  <meta name="description" content="{e(p['desc'])}">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="{lang}" href="{url}">
  <link rel="alternate" hreflang="{other}" href="{other_url}">
  <meta property="og:title" content="{e(p['title'])}">
  <meta property="og:description" content="{e(p['desc'])}">
  <meta property="og:image" content="{BASE}icon.png">
  <meta property="og:url" content="{url}">
  <link rel="icon" href="../icon.png">
  <link rel="stylesheet" href="../calc/calc.css">
  <script type="application/ld+json">{json.dumps(app_ld, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
</head>
<body>
  <header class="top"><div class="wrap">
    <a class="brand" href="../"><img src="../icon.png" alt="">Estimo</a>
    <a class="lang" href="../{SLUGS[kind][other]}/" hreflang="{other}">{u['langlink']}</a>
  </div></header>
  <main>
    <h1>{e(p['h1'])}</h1>
    <p class="lead">{e(p['lead'])}</p>
{FORMS[kind](lang)}
    <div id="result" class="result" aria-live="polite"></div>

    <section class="cta">
      <h2>{e(u['cta_h'])}</h2>
      <p>{e(u['cta_p'])}</p>
      <p>{e(u['cta_free'])}</p>
      <div class="stores">
        <a class="store" href="{APP_STORE}"><small>{'Pobierz z' if lang == 'pl' else 'Download on the'}</small><b>App Store</b></a>
        <a class="store" href="{PLAY}"><small>{e(u['get'])}</small><b>Google Play</b></a>
      </div>
    </section>

    <h2>{e(u['how'])}</h2>
    <ul>{how}</ul>

    <h2>{e(u['faq'])}</h2>
    {faq}

    <h2>{e(u['others'])}</h2>
    <p class="others">{others}</p>
  </main>
  <footer>© 2026 JGCoders · <a href="../">{e(u['home'])}</a> · <a href="../privacy.html">Privacy</a></footer>
  <script src="../calc/engine.js"></script>
  <script src="../calc/ui.js"></script>
</body>
</html>
"""


def main():
    written = []
    for kind, slugs in SLUGS.items():
        for lang, slug in slugs.items():
            out = ROOT / slug / "index.html"
            out.parent.mkdir(exist_ok=True)
            out.write_text(page(kind, lang), encoding="utf-8")
            written.append(str(out.relative_to(ROOT.parent)))
    print("\n".join(written))


if __name__ == "__main__":
    main()
