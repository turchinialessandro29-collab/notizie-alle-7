"""Raccolta delle notizie, confronto tra le fonti e scelta delle principali."""
import html, math, re, unicodedata, urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

UA = "Mozilla/5.0 (compatible; NotizieAlle7/2.0; lettore RSS personale)"
LUOGHI = ("rimin", "riccion", "cattolica", "bellaria", "igea marina", "santarcangelo", "misano", "coriano",
          "san giovanni in marignano", "novafeltria", "verucchio", "valmarecchia", "valconca", "morciano",
          "montefiore conca", "pennabilli", "san leo", "poggio torriana", "talamello", "viserba", "miramare",
          "torre pedrera", "gemmano", "mondaino", "saludecio", "montescudo", "aeffe")
STOP = set("""a ad al allo alla alle agli ai anche ancora che chi ci come con contro cosa cui da dal dallo dalla dalle dagli dai
 degli dei del dell della delle dello di dopo dove due e ed era essere fino fra gia gli ha hanno ho i il in l la le lo loro ma
 nei nel nell nella nelle negli nello non nostro o ogni oggi ieri domani per perche piu poi prima quale quando quattro quella
 quello questa questo qui se sono sua sue sugli sui sul sulla sulle suo suoi tra tre tutti tutto un una uno verso via anni anno
 ore dicembre gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre lunedi martedi mercoledi
 giovedi venerdi sabato domenica stato stata stati sara nuovo nuova nuovi presso euro mila 2025 2026 2027 2028
 rimini riminese riminesi provincia romagna emilia comune citta torna tornano natale natalizia""".split())
CATEGORIE = [  # (illustrazione, etichetta, quanto e adatta ai ragazzi, parole)
    ("gioco", "GAMING", 1.6, "videogioc videogam gta ps5 playstation xbox nintendo gameplay steam gamer fortnite minecraft pokemon"),
    ("tech", "TECH", 1.3, "iphone app android instagram tiktok whatsapp intelligenza robot smartphone chatgpt social youtube"),
    ("animali", "ANIMALI", 2.0, "cane cani gatto gatti delfin tartarug lontr orso panda animal elefant lupo lupi balen zanzar pinguin api"),
    ("scienza", "CURIOSITÀ", 1.9, "scopert scopron spazio spacex starship razzo nasa pianet scienz studio supernova astrofil dinosaur tomba egitt archeolog record cervello raffreddore percezione tempo nave etrusc vulcan"),
    ("musica", "MUSICA", 1.8, "concert tour cantant canzon album vasco dj brano sanremo popstar band discotec rapper musica musical"),
    ("cinema", "FILM E SERIE", 1.6, "film serie cinema netflix attor attric regist disney oscar cartone animazione fellini"),
    ("cibo", "DA MANGIARE", 2.0, "piadin pizza ristorant cuoco chef gelat dolc cucina panettone banana sapori gastronom"),
    ("calcio", "CALCIO", 1.2, "calcio gol partita campionato supercoppa lazio inter milan juventus napoli stadio doppietta"),
    ("sport", "SPORT", 1.2, "basket corsa run sport motogp maratona tennis sinner volley surf skate olimpiad"),
    ("eventi", "DA FARE", 1.8, "capodanno festa feste mercatin mostra presepe evento eventi villaggio esperienze tombol passeggiat spettacol teatro museo festival luminarie mural"),
    ("mare", "RIVIERA", 1.2, "spiagg mare alberg hotel turis bagnin"),
    ("citta", "IN CITTÀ", .3, "scuol student parco porto piazza quartiere"),
]
CURIOSE = "record scop segret incredibil gratis prim unic mister leggendar sorpres perch mai impazzi strano curios milion fan magi"
PESANTI = re.compile(r"\b(drone\b|droni\b|abbatt|spazio aereo|militar|missil|esercit|armi\b|nuclear|mort[oaie]|morire|muore|uccis|omicid|femminicid|arrest|tribunale|indag|incendi|rogo\b|incident|investit|ferit|guerra|attacch|attaccat|"
    r"attentat|esplo[sd]|govern|manovra|bilancio|ministr|parlament|senato|partito|pd\b|fdi\b|lega\b|meloni|trump|putin|schlein|sindaco|assessor|consiglio|regione|"
    r"region[ie]\b|scioper|licenzi|crisi|truff|drog|denunc|malat|tumor|cancro|infez|sintom|vaccin|strage|mafi|croll|terremot|alluvion|smog|tass[ae]\b|"
    r"elezion|violenz|condann|carabinier|polizia|procura|addio|lutto|funeral|cordoglio|eredita|hacker|infettat|sequestr|estorsion|sfrutt|"
    r"bugiard|nudo|sacrific|massacr|cadaver|ricover|soccors|pensionat|inps|emendament|legge\b|bce\b|ucrain|russia|iran\b|israel|gaza|"
    r"covid|influenza\b|virus|rubat[oaie]\b|\bruba(no)?\b|furt[oi]\b|ladr[oi]\b|rapin|minacci|"
    r"richiam|ritir[oi]|patteggi|processo|accus|insorg|impren|azienda|vertenza|insegui|manutenz|edilizi)")


# mai nel video, nemmeno se se ne parla molto
MAI = re.compile(r"suicid|si butta|si toglie la vita|stupr|abusi\b|pedofil|prostituz|sessual|bimb[oa]\b|neonat|minorenn|su minori|bambin[oaie] (mort|uccis)")
# articoli di contorno: si ignora l'articolo, non il fatto
CONTORNO = re.compile(r"podcast|puntata|oggi in tv|scommess|slot\b|\bdown\b|ospite di|citazioni|patrimonio|frasi celebri|in \d+ immagini|le reazioni|cordoglio|fotogallery|quiz|editoriale")
GRAVI = re.compile(r"\b(uccis|omicid|femminicid|strage|attentat|esplosion|terremot|alluvion|croll|incendi|rogo\b|emergenza|evacuat|disastr|guerra)")
SENTITI = re.compile(r"\b(mort[oaie]\b|addio|lutto|grave|feriti|arrest|scioper|allerta|crisi|licenzi)")
TEMI_SERI = [("strada", "incident investit scontr autostrada tampon"), ("meteo", "alluvion maltempo terremot allerta frana smog"), ("mondo", "guerra ucrain russia iran israel gaza trump putin nato"),
             ("politica", "govern manovra bilancio ministr parlament senato camera elezion legge meloni schlein"), ("cronaca", "")]


ITALIA = re.compile(r"\b(itali|roma\b|milan|napol|torin|venezi|firenz|bologna|palerm|genov|bari\b|catani|sicili|sardegn|pugli|toscan|lombard|venet|emilia|romagn|rimin|umbri|marche|"
    r"calabri|campani|abruzz|liguri|piemont|trentin|stelvio|supercoppa|serie a|sanremo|vasco|cappella sistina|etrusc|rai\b|autostrad|casello|como\b|pescar)")
ESTERO = re.compile(r"\b(usa\b|stati uniti|americ|trump|russi|ucrain|kiev|cina|cines|giappon|tokyo|core[ae]|seoul|india|francia|frances|parigi|german|berlin|spagn|spagnol|madrid|londra|ingles|"
    r"regno unito|europ|brasil|argentin|messic|colombi|peru|cile|bolivia|egitt|afric|austral|canad|turchi|iran|israel|gaza|baku|mozambic|islanda|norveg|svez|spacex|nasa|hollywood|new york|"
    r"mondial|nel mondo|al mondo|gta|playstation|ps5|nintendo|xbox|netflix|grecia|svizzer|austria|serbi|cuba)")


def luogo_giusto(testo, zona):
    """Punti in piu o in meno se la storia riguarda davvero la zona; None se e fuori posto."""
    i, e = len(set(ITALIA.findall(testo))), len(set(ESTERO.findall(testo)))
    if zona == "mondo":
        return None if i and not e else 1.0 if e > i else -.6
    if zona == "italia":
        return .8 if i else -2.0 if e else 0
    return 0


def italiano(t):
    """Alcuni feed hanno riassunti in inglese: non vanno letti ad alta voce."""
    return "" if len(re.findall(r"\b(the|and|with|from|after|says|for|of)\b", t.lower())) >= 2 else t


def pulisci(t):
    t = html.unescape(html.unescape(t or ""))
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def piatto(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c)).replace("’", " ").replace("'", " ")


def radici(t):
    out = []
    for p in re.findall(r"[a-z0-9]+", piatto(t)):
        if p in STOP or len(p) < 3 and not p.isdigit():
            continue
        out.append(p if p.isdigit() else p[:6] if len(p) > 6 else p[:-1] if len(p) > 4 else p)
    return out


class Notizia:
    def __init__(self, fonte, titolo, link, data, testo, cat, esteso=""):
        self.fonte, self.link, self.data, self.cat = fonte, link, data, cat
        self.titolo = re.sub(r"([\s.]+(VIDEO|GALLERY|FOTO|LIVE|DIRETTA|– Il video))+$", "", pulisci(titolo))
        self.testo = pulisci(testo)
        self.esteso = pulisci(esteso)[:1100]
        self.rt = set(radici(self.titolo))
        self.r = self.rt | set(radici(self.testo[:260]))


def leggi_data(t):
    """Date RSS, anche con giorni e mesi scritti in italiano."""
    t = re.sub(r"^\s*[^\d,]+,\s*", "", t.strip())
    for a, b in zip("gen feb mar apr mag giu lug ago set ott nov dic".split(), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()):
        t = re.sub(rf"\b{a}[a-z]*\b", b, t, flags=re.I)
    d = parsedate_to_datetime(t)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def scarica(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(8_000_000)


def leggi_feed(xml, fonte):
    out = []
    for it in ET.fromstring(xml).iter("item"):
        g = lambda n: (it.findtext(n) or "").strip()
        try:
            d = leggi_data(g("pubDate"))
        except Exception:
            continue
        if g("title") and g("link").startswith("http"):
            out.append(Notizia(fonte, g("title"), g("link"), d, g("description"), " ".join(c.text or "" for c in it.iter("category")),
                               g("{http://purl.org/rss/1.0/modules/content/}encoded")))
    return out


def raccogli(cfg, log, scaricatore=scarica, adesso=None):
    adesso = adesso or datetime.now(timezone.utc)
    dal = adesso - timedelta(hours=cfg["ore_da_considerare"])
    tutte, visti, attive = [], set(), set()
    for f in cfg["fonti"]:
        try:
            voci = leggi_feed(scaricatore(f["url"]), f["nome"])
        except Exception as e:
            log(f"  {f['nome']}: non raggiungibile ({e})")
            continue
        attive.add(f["nome"])
        tenute = 0
        for n in voci:
            base = piatto(f"{n.titolo} {n.testo} {n.cat}")
            if n.link in visti or not dal <= n.data <= adesso + timedelta(hours=1):
                continue
            if not f.get("locale") and not any(l in base for l in LUOGHI):
                continue
            if any(piatto(p) in base for p in cfg["parole_escluse"]):
                log(f"  esclusa per argomento delicato o non adatto: {n.titolo}")
                continue
            visti.add(n.link); tutte.append(n); tenute += 1
        log(f"  {f['nome']}: {len(voci)} articoli letti, {tenute} utili")
    return tutte, attive


def peso_idf(notizie):
    df = Counter(r for n in notizie for r in n.r)
    return {r: math.log((len(notizie) + 1) / c) for r, c in df.items()}


def somiglianza(a, b, idf):
    """0..1: quanto due articoli parlano dello stesso fatto (parole rare in comune, soprattutto nei titoli)."""
    p = lambda s: sum(idf.get(r, 3) for r in s)
    inc = a.rt & b.rt
    cross = (a.rt & b.r) | (b.rt & a.r)
    if len(cross) < 2:
        return 0
    st = p(cross) / max(1e-6, min(p(a.rt), p(b.rt)))
    return min(1, st) * (1 if inc else .6)


def raggruppa(notizie, soglia=.42):
    idf = peso_idf(notizie)
    gruppi = []
    for n in sorted(notizie, key=lambda n: n.data):
        best, bs = None, soglia
        for g in gruppi:
            s = sum(somiglianza(n, m, idf) for m in g) / len(g)
            if s > bs:
                best, bs = g, s
        best.append(n) if best is not None else gruppi.append([n])
    return gruppi


def stesso_testo(a, b):
    """Due testate che ripubblicano lo stesso comunicato non sono due conferme."""
    wa, wb = set(radici(a.testo)), set(radici(b.testo))
    return min(len(wa), len(wb)) >= 8 and len(wa & wb) / len(wa | wb) > .8


def cifre(n):
    """Importi, percentuali, eta: le quantita che due testate dovrebbero riportare uguali."""
    t = piatto(f"{n.titolo} {n.testo}").replace(".000", "mila")
    out = {}
    for v, u in re.findall(r"(\d+(?:[.,]\d+)?)\s*(milioni|mila|per cento|%|euro|enne|feriti|arresti|posti)", t):
        out.setdefault({"%": "per cento"}.get(u, u), set()).add(v.replace(".", ","))
    return out


def frasi(testo, massimo=165):
    """Solo frasi intere: i feed tagliano spesso a meta."""
    tagliato = bool(re.search(r"(\[?…\]?|\[\.\.\.\]|\.\.\.)\s*$", testo))
    testo = re.sub(r"\s*(\[?…\]?|\[\.\.\.\]|\.\.\.)\s*$", "", testo).strip()
    pezzi = re.split(r"(?<=[.!?])\s+(?=[A-ZÈÉÀ“«\"])", testo)
    if tagliato and pezzi and pezzi[-1][-1:] not in ".!?":
        pezzi = pezzi[:-1]
    out = ""
    for p in pezzi:
        if len(out) + len(p) + 1 > massimo:
            break
        out = f"{out} {p}".strip()
    return out


RELATIVE = re.compile(r"\b(oggi|ieri|domani|stamattina|stamani|stasera|stanotte|quest[ao] (mattina|notte|sera|pomeriggio))\b", re.I)


def attuali(testo, n, adesso):
    """Un 'oggi' scritto ieri stamattina sarebbe falso: quelle frasi si tolgono."""
    if n.data.astimezone().date() == adesso.astimezone().date():
        return testo
    return " ".join(p for p in re.split(r"(?<=[.!?])\s+(?=[A-ZÈÉÀ“«\"])", testo) if not RELATIVE.search(p))


INTERE = set("app inter gol run film serie api cane cani gatto lupo lupi nave mare mai fan street band dj brano ps5 gta festa feste surf corsa tempo porto parco piazza evento sport social musica record milan nasa".split())


def presente(p, t):
    return bool(re.search(r"\b" + p + (r"\b" if p in INTERE else ""), t))


def categoria(tit, tutto):
    conta = lambda parole, t: sum(presente(p, t) for p in parole.split())
    voti = [(2 * conta(p, tit) + .4 * conta(p, tutto), c, e, v) for c, e, v, p in CATEGORIE]
    m = max(voti, key=lambda x: x[0])
    parole = next(p for c, _, _, p in CATEGORIE if c == m[1])
    if m[0] >= .8 and not conta(parole, tit): return "citta", "OGGI", min(m[3], 1.2)   # il titolo parla d'altro: etichetta e disegno neutri
    return m[1:] if m[0] >= .8 else ("citta", "OGGI", .1)   # fatto qualunque ma leggero: entra solo se mancano storie migliori


def valuta_seria(g, adesso, soglia):
    """Un fatto di cronaca, politica o un lutto: entra solo se ne parlano piu testate."""
    g = [n for n in g if not CONTORNO.search(piatto(n.titolo))]
    tutto = piatto(" ".join(f"{n.titolo} {n.testo}" for n in g))
    if not g or MAI.search(tutto):
        return None
    if 2 * sum(bool(PESANTI.search(piatto(n.titolo))) for n in g) < len(g):
        return None                             # una parola pesante di passaggio non fa una notizia seria
    s = type("Storia", (), {})()
    s.seria, s.articoli, s.fonti = True, sorted(g, key=lambda n: n.data, reverse=True), sorted({n.fonte for n in g})
    if len(s.fonti) < 2:
        return None
    molte = len(s.fonti) >= 3
    s.grossa = molte or bool(GRAVI.search(tutto)) and len(s.fonti) >= soglia
    if not s.grossa and not SENTITI.search(tutto) and not GRAVI.search(tutto):
        return None                             # bilanci, polemiche e dichiarazioni qualsiasi
    s.cat = next(c for c, p in TEMI_SERI if not p or any(re.search(r"\b" + q, tutto) for q in p.split()))
    s.etichetta = "DA SAPERE"
    s.scelta = max(s.articoli, key=lambda n: min(500, len(n.esteso or n.testo)) / 250 - 3 * (attuali(n.titolo, n, adesso) != n.titolo) - (len(n.titolo) > 100)
                   - 1.5 * bool(re.search(r"[“«\":]", n.titolo)))
    s.titolo, s.testo = s.scelta.titolo.rstrip("."), frasi(italiano(attuali(s.scelta.testo, s.scelta, adesso)), 150)
    s.materiale = attuali((s.scelta.esteso if len(s.scelta.esteso) > len(s.scelta.testo) else s.scelta.testo), s.scelta, adesso)[:480]
    s.punti = 2 * len(s.fonti) + .3 * min(6, len(g)) - (adesso - s.articoli[0].data).total_seconds() / 3600 / 24
    return s


def valuta(g, adesso):
    """Una storia leggera, con un punteggio di quanto puo incuriosire. None se e cronaca, politica o altro di pesante."""
    g = [n for n in g if not CONTORNO.search(piatto(n.titolo))]
    if not g:
        return None
    s = type("Storia", (), {})(); s.seria = s.grossa = False
    s.articoli = sorted(g, key=lambda n: n.data, reverse=True)
    tit = piatto(" . ".join(n.titolo for n in g)); tutto = piatto(" ".join(f"{n.titolo} {n.testo} {n.cat}" for n in g))
    c = categoria(tit, tutto)
    if not c or PESANTI.search(tit) or GRAVI.search(tutto) or MAI.search(tutto) or len(set(PESANTI.findall(tutto))) >= 2:
        return None
    s.cat, s.etichetta, base = c
    s.fonti = sorted({n.fonte for n in g})
    s.scelta = max(s.articoli, key=lambda n: min(500, len(n.esteso or n.testo)) / 250 - 3 * (attuali(n.titolo, n, adesso) != n.titolo) - (len(n.titolo) > 100))
    s.titolo = s.scelta.titolo.rstrip(".")
    s.testo = frasi(italiano(attuali(s.scelta.testo, s.scelta, adesso)), 150)
    s.materiale = attuali((s.scelta.esteso if len(s.scelta.esteso) > len(s.scelta.testo) else s.scelta.testo), s.scelta, adesso)[:480]
    ore = (adesso - s.articoli[0].data).total_seconds() / 3600
    s.punti = base + min(2.1, .7 * sum(presente(p, tit) for p in CURIOSE.split())) + .8 * (len(s.fonti) - 1) + max(0, 1 - ore / 48)
    s.punti -= .9 * bool(re.search(r"\b(quali sono|top \d+|i migliori|le migliori|migliori del|classifica|le \d+ piu grandi)", tit))   # elenchi: poco da raccontare
    s.punti -= 1 * bool(re.search(r"[“«\"]", s.titolo)) + .8 * (len(s.materiale) < 60)
    return s


def candidate(notizie, cfg, gia_usate=(), adesso=None, quante=8, soglia=3, zona="italia"):
    """Le storie leggere migliori e, in testa, al massimo una seria."""
    adesso = adesso or datetime.now(timezone.utc); vecchi, idf = set(gia_usate), peso_idf(notizie)
    gruppi = raggruppa(notizie); testo = lambda g: piatto(" ".join(n.titolo + " " + n.testo for n in g))

    def in_zona(s):
        if s is None: return None
        p = luogo_giusto(testo(s.articoli), zona)
        if p is None or s.seria and p < 0: return None
        s.punti += p; return s
    serie = sorted(filter(None, (in_zona(valuta_seria(g, adesso, soglia)) for g in gruppi if PESANTI.search(testo(g)))), key=lambda s: -s.punti)
    serie = [s for s in serie if not any(n.link in vecchi for n in s.articoli)][:1]
    storie = sorted(filter(None, (in_zona(valuta(g, adesso)) for g in gruppi if not all("?" in x.titolo for x in g))), key=lambda s: -s.punti)
    out, per_cat = [], Counter()
    for s in storie + storie:                   # al secondo giro si accettano piu storie dello stesso tema
        if len(out) >= quante:
            break
        if s in out or per_cat[s.cat] >= (2 if len(per_cat) and sum(per_cat.values()) < 5 else 3) or any(n.link in vecchi for n in s.articoli) or any(somiglianza(a, b, idf) > .3 for x in out for a in x.articoli for b in s.articoli):
            continue
        out.append(s); per_cat[s.cat] += 1
    return serie + out
