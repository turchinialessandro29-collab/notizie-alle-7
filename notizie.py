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
CATEGORIE = [  # (categoria, etichetta, parole) - vince la categoria con piu riscontri nel titolo
    ("strada", "STRADE", "incident scontr investit autostrada a14 traffico viabilit statale tampon semafor ciclabil"),
    ("meteo", "METEO", "meteo maltempo piogg neve allerta temporal vento mareggiat alluvion smog"),
    ("cronaca", "CRONACA", "arrest carabinier polizia denunci furt rubat rapin tribunale condann indag sequestr incendi vigili "
                "truff morto morta morti soccors ferit spaccio droga addio lutto sabotagg"),
    ("calcio", "SPORT", "calcio gol partita campionato stadio recupero classifica sparta"),
    ("sport", "SPORT", "basket corsa run sport motogp torneo maratona tennis volley"),
    ("eventi", "EVENTI", "concert capodanno mostra teatro festival presepe film cinema musica spettacol evento premio passeggiat "
               "tour tombol villaggio vasco fellini"),
    ("mare", "TURISMO", "spiagg turis alberg hotel balnear mare bagnin occupazione stagione soggiorno"),
    ("citta", "CITTÀ", "comune sindaco bilancio consiglio cantiere lavori scuol opere parco porto sanita ospedale legge aeffe "
              "region tassa lavorator azienda milion cittadinanza"),
]
CATEGORIE_ITALIA = [
    ("calcio", "SPORT", "calcio gol partita campionato supercoppa coppa serie lazio inter milan juventus napoli mondial nazionale tennis sinner doppietta"),
    ("mondo", "MONDO", "trump iran israel gaza ucrain russia putin cremlino usa cina serbia europa ue bce guerra premier spagn franci nato"),
    ("politica", "POLITICA", "govern meloni camera senato manovra legge parlament campo conte schlein calenda mattarella minist region elezion registro"),
    ("economia", "ECONOMIA", "euro banc bce risparm stipend inflazion prezz impres azienda contant tasse borsa lavor milion miliard pension"),
    ("strada", "STRADE", "incident scontr autostrada traffico treni sciopero voli tampon"),
    ("meteo", "METEO", "meteo maltempo piogg neve allerta temporal terremot alluvion piena frana caldo"),
    ("spettacolo", "SPETTACOLO", "cinema film attor regist cantant concert tour festival sanremo tv serie musica vasco eastwood oscar"),
    ("cronaca", "CRONACA", "arrest carabinier polizia denunci furt rapin tribunale procura condann indag sequestr incendi truff mort crollo "
                "esplosion patteggi richiam salvat"),
]
IMPORTANTI = {"manovra": 1.2, "legge": .8, "govern": .6, "guerra": 1, "terremot": 2, "richiam": 1, "arrest": 1.5, "grave": 1.5, "mort": 1.2, "allerta": 2, "incident": 1.2, "sciopero": 2, "chius": 1, "milion": 1.2,
              "lavorator": 1.2, "ospedale": 1, "scuol": 1, "cantiere": 1, "gara": .5, "tassa": 1, "capodanno": 1, "stadio": 1,
              "alluvion": 1, "cittadinanza": .8, "incendi": 1.2, "tribunale": .6, "alberg": .6}
MINORI = ("tombol", "programma", "in breve", "brind", "lettera", "team", "poesia", "ricetta", "gallery", "smarty", "podcast", "ep.", "trailer", "ospite di", "live", "in tv", "anticipo")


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
    def __init__(self, fonte, titolo, link, data, testo, cat):
        self.fonte, self.link, self.data, self.cat = fonte, link, data, cat
        self.titolo = re.sub(r"([\s.]+(VIDEO|GALLERY|FOTO|LIVE|DIRETTA|– Il video))+$", "", pulisci(titolo))
        self.testo = pulisci(testo)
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
            out.append(Notizia(fonte, g("title"), g("link"), d, g("description"), " ".join(c.text or "" for c in it.iter("category"))))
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


def valuta(g, adesso, zona="rimini"):
    s = type("Storia", (), {})()
    s.articoli = sorted(g, key=lambda n: n.data, reverse=True)
    indip = []
    for n in s.articoli:
        if all(n.fonte != m.fonte and not stesso_testo(n, m) for m in indip):
            indip.append(n)
    s.fonti = sorted({n.fonte for n in g})
    s.conferme = len(indip)
    s.discordanze = []
    for i, a in enumerate(indip):
        for b in indip[i + 1:]:
            ca, cb = cifre(a), cifre(b)
            for u in ca.keys() & cb.keys():
                if not ca[u] & cb[u]:
                    s.discordanze.append(f"{a.fonte}: {'/'.join(sorted(ca[u]))} {u} - {b.fonte}: {'/'.join(sorted(cb[u]))} {u}")

    def bonta(n):
        L = len(n.titolo)
        return -abs(L - 72) / 20 - ("“" in n.titolo or "«" in n.titolo or '"' in n.titolo) * .8 + bool(frasi(attuali(n.testo, n, adesso))) * 2.5 \
            - 4 * (attuali(n.titolo, n, adesso) != n.titolo)
    s.scelta = max(s.articoli, key=bonta)
    s.titolo = s.scelta.titolo.rstrip(".")
    if len(s.titolo) > 110:
        capo = re.split(r"[:.] ", s.titolo)[0]
        s.titolo = capo if len(capo) >= 35 else s.titolo
    s.testo = frasi(attuali(s.scelta.testo, s.scelta, adesso))
    tit = piatto(" ".join(n.titolo for n in g)); tutto = piatto(" ".join(f"{n.titolo} {n.testo} {n.cat}" for n in g))
    conta = lambda parole, t: sum(bool(re.search(r"\b" + p, t)) for p in parole.split())
    s.cat, s.etichetta = max(((c, e, 2 * conta(p, tit) + conta(p, tutto) * .5) for c, e, p in (CATEGORIE if zona == "rimini" else CATEGORIE_ITALIA)), key=lambda x: x[2])[:2]
    s.triste = bool(re.search(r"\b(mort[oaie]|addio|lutto|grave|guerra|uccis[oaie]|vittime|femminicid[io]+|esplosion[ei]|crollo|attacch?[io]|ferit|tragedia|vittim|funeral|omicid)", tutto))
    ore = (adesso - s.articoli[0].data).total_seconds() / 3600
    s.punti = 3.0 * (s.conferme - 1) + max(0, 2 - ore / 12)
    s.punti += min(4, sum(v for k, v in IMPORTANTI.items() if re.search(r"\b" + k, tit)))
    s.punti += .8 * ("rimini" in tit and zona == "rimini")
    s.punti -= 2 * any(p in tutto for p in MINORI)
    s.dichiarazione = bool(re.search(r"[“«\"]", s.scelta.titolo))
    s.punti -= 1.5 * s.dichiarazione            # opinioni di una parte, non fatti
    s.punti -= 1.0 * (len(s.discordanze) > 0)   # le fonti non concordano sui numeri
    s.punti -= 1.0 * bool(re.search(r"\b(sarebbe|avrebbe|presunt|forse|ipotesi)", tutto)) * (s.conferme == 1)
    return s


def scegli(notizie, cfg, gia_usate=(), adesso=None, zona="rimini"):
    adesso = adesso or datetime.now(timezone.utc)
    storie = sorted((valuta(g, adesso, zona) for g in raggruppa(notizie)), key=lambda s: -s.punti)
    vecchi = set(gia_usate)
    scelte, per_cat, idf = [], Counter(), peso_idf(notizie)
    for confermate in (True, False):            # prima quelle riportate da piu testate, poi le altre
        if not confermate and cfg["solo_notizie_confermate"]:
            break
        for s in storie:
            if len(scelte) >= cfg["numero_notizie"]:
                break
            if s in scelte or (s.conferme > 1) != confermate or per_cat[s.cat] >= 2 or len(s.titolo) > 130:
                continue
            if any(n.link in vecchi for n in s.articoli):
                continue
            if any(somiglianza(a, b, idf) > .3 for x in scelte for a in x.articoli for b in s.articoli):
                continue                        # altro risvolto di un fatto gia scelto
            scelte.append(s); per_cat[s.cat] += 1
    scelte.sort(key=lambda s: (not s.triste and s.cat in ("eventi", "sport", "calcio", "spettacolo"), -s.punti))  # si chiude con la piu leggera
    return scelte, storie
