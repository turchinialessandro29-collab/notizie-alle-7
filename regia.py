"""La regia: decide cosa si vede, frase per frase, seguendo quello che dice la voce. Luogo, figure (nel momento in cui vengono nominate), numeri, cartelli e movimenti."""
import math, re
from pathlib import Path
from random import Random
import figure as F, luoghi, stili
from disegni import *
from notizie import piatto

QUI = Path(__file__).resolve().parent


def _leggi():
    esatte, radici, coppie, debole = {}, [], [], False
    for l in (QUI / "parole_figure.txt").read_text(encoding="utf-8-sig").splitlines():
        if l.startswith("@"): debole = l.startswith("@deboli"); continue
        if ":" not in l or l[0] == "#": continue
        k, p = l.split(":", 1)
        if not F.esiste(k): continue
        for x in re.findall(r'"([^"]+)"', p): coppie.append((x.split(), k, debole))
        for x in re.sub(r'"[^"]+"', "", p).split():
            if x.endswith("*"): radici.append((x[:-1], k, debole))
            else: esatte.setdefault(x, (k, debole))
    radici.sort(key=lambda r: -len(r[0]))
    return esatte, radici, coppie


ESATTE, RADICI, COPPIE = _leggi()
# in una notizia seria restano solo figure sobrie
SOBRIE = {"police-car", "man-police-officer", "judge", "classical-building", "hospital", "ambulance", "dove", "handshake", "candle", "houses", "motorway", "automobile", "hotel", "military-helmet", "microphone", "scroll", "newspaper", "ballot-box-with-ballot", "wind-face",
          "office-building", "cloud-with-rain", "warning", "firefighter", "fire-engine", "globe-showing-europe-africa", "man-office-worker", "fork-and-knife-with-plate", "money-bag", "church", "clapper-board", "high-speed-train", "bus", "passenger-ship", "airplane", "stadium", "school", "health-worker", "balance-scale"}
VIETATE = {"coffin", "funeral-urn", "bomb", "dagger", "skull", "skull-and-crossbones", "drop-of-blood", "kitchen-knife", "water-pistol", "cigarette", "syringe", "pill", "headstone", "face-vomiting", "kaaba", "latin-cross", "star-of-david", "star-and-crescent"}

PAESI = "italia francia spagna germania inghilterra londra parigi berlino madrid lisbona portogallo grecia atene egitto cairo cina giappone tokyo corea seul seoul india russia mosca ucraina kiev america brasile argentina messico canada australia svizzera austria vienna olanda amsterdam belgio " \
        "bruxelles svezia norvegia danimarca finlandia islanda irlanda scozia edimburgo polonia turchia istanbul marocco israele iran bosnia sarajevo peru cile colombia cuba california hollywood york texas florida antartide roma milano napoli torino venezia firenze bologna palermo genova bari catania " \
        "sicilia sardegna puglia toscana lombardia veneto rimini riccione cattolica misano bellaria santarcangelo cesenatico cesena forli ravenna pesaro cesenatico verucchio montefiore coriano novafeltria saqqara nazare betlemme caserta padova verona pisa siena perugia ancona pescara trieste trento bolzano augusta".split()

ATTREZZI = {"alarm-clock", "man-raising-hand", "woman-raising-hand", "magnifying-glass-tilted-left", "calendar", "hourglass-done", "money-bag", "sparkles", "thinking-face", "trophy", "ring-buoy", "ticket", "globe-showing-europe-africa", "name-badge", "light-bulb", "speech-balloon", "busts-in-silhouette", "chart-increasing", "chart-decreasing", "clapper-board", "star", "shopping-cart", "microscope", "stopwatch", "hammer", "wood", "bookmark-tabs", "speech-balloon", "sun", "scroll"}
# luogo: parole
LUOGHI = [("spazio", "razzo starship spacex pianet orbit galassi astronaut luna marte= venere saturno stella telescop astronom cometa universo"), ("sottomare", "polpo polpi squal balen delfin coralli fondal sommers immersion"), ("onde", "surf onda onde nazare barca barche vela nave navi crocier oceano"),
          ("spiaggia", "spiagg ombrellon bagnin mare riviera lido balnear"), ("deserto", "egitt cairo saqqara ramses faraon piramid deserto tomba archeolog cammell"), ("neve", "neve nevic sci sciare ghiaccio natal presep babbo antartid pinguin capodann"), ("stadio", "stadio calcio gol partita campionat squadra portier maraton corsa olimpiad supercoppa juventus inter allenat ippic basket canestr volley tennis"),
          ("palco", "concert tour palasport cantant canzon festival teatro musica rapper karaoke discotec"), ("cinema", "cinema film regist attor attric hollywood serie netflix oscar"), ("ristorante", "ristorant pizz cuoco chef piadin cena pranz cenon cucinar birra vino gelat colazion brioch mangi ricett"),
          ("albergo", "hotel alberg cassafort arredi asta"), ("schermo", "videogioc videogam gta playstation ps5 ps6 xbox nintendo console npc computer internet app smartphone intelligenza robot chatbot software digital brevett altman"), ("laboratorio", "scienziat ricercator studio dna laborator medic cervell esperiment calcoli"),
          ("scuola", "scuol student universit docente laurea insegnant"), ("museo", "museo mostra picasso opere quadr pittor statu artist scultur mosaic"), ("strada", "strad auto autostrad casello traffico camion moto guidare"), ("palazzo", "governo parlament ministr premier president tribunal processo legge= leggi= agenzia politic putin zelensk trump"),
          ("montagna", "montagn alpi appennin vetta trekking lago"), ("bosco", "bosco forest anim zoo giardin parco dinosaur lupo orso albero vombat"), ("notte", "notte capodanno fuochi stelle mistero ladr furto ruba"), ("casa", "casa televisor divano famigli nonna letto dorm gatto cane cani gatti"), ("citta", "citta quartier palazz piazza cantiere edific murale centro affitto metromare strade")]
LUOGHI = LUOGHI[:-2] + luoghi.PAROLE + LUOGHI[-2:]       # casa e citta solo se non c'è niente di più preciso
AZIONI = [("vola", r"vol[aioe]\w*|decoll\w+|lanci\w+|orbit\w+"), ("corre", r"corr[eoia]\w*|corsa|scapp\w+|fugg\w+|insegu\w+"), ("cade", r"cad[eu]\w*|croll\w+|precipit\w+|flop|male|perde|perso|perse"), ("cresce", r"cresc\w+|aument\w+|supera\w*|boom|record|gigant\w+|enorm\w+|lunghissim\w+|più di"), ("trova", r"trov\w+|scop[er]\w+|ritrov\w+|riemers\w+|cerca\w*"),
          ("vince", r"vinc\w+|vinto|vittori\w+|trionf\w+|espugn\w+|festegg\w+|campion\w+"), ("sparisce", r"rub\w+|spar\w+|scompar\w+|spari\w+|sciol\w+"), ("balla", r"ball\w+|cant\w+|suon\w+|concert\w+|musica|spacc\w+"), ("trema", r"paur\w+|urla\w*|arrabbi\w+|esplo\w+|terremot\w+|litig\w+")]
NUMERO = re.compile(r"^\d[\d.,]*%?°?$"); SCALA = {"mila", "milioni", "milione", "miliardi", "miliardo", "euro", "anni", "metri", "chili", "biglietti", "centesimi", "secondi", "minuti", "ore", "giorni", "tonnellate", "film", "opere", "km", "chilometri", "gradi", "volte", "persone"}


def _parole(t):
    return [re.sub(r"^\w{1,5}['’](?=\w)", "", w).strip("«»\"'’.,:;!?()…") for w in t.split()]


def figure_di(testo):
    """[(posto della parola, figura, debole)] nell'ordine in cui le nomina la voce."""
    out, pp = [], [piatto(w).strip() for w in _parole(testo)]
    for i, w in enumerate(pp):
        for q, k, deb in COPPIE:
            if [piatto(x).strip() for x in q] == pp[i:i + len(q)]: out.append((i, k, deb))
        if len(w) < 2: continue
        r = ESATTE.get(w) or next(((k, deb) for p, k, deb in RADICI if w.startswith(p) and len(w) - len(p) <= 6), None)
        if r: out.append((i, *r))
    visti = set(); return [x for x in out if not (x[1] in visti or visti.add(x[1]))]


def luogo_di(testo, altrimenti=None, preferito=None):
    t = re.findall(r"[a-z0-9]+", piatto(testo)); voti = [(sum(any(w == p.rstrip("=") if len(p) < 4 or p[-1] == "=" else w.startswith(p) for w in t) for p in ps.split()), -i, l) for i, (l, ps) in enumerate(LUOGHI)]
    if any(v and l == preferito for v, _, l in voti): return preferito
    m = max(voti)
    if preferito and preferito != "raggi" and m[2] in ("casa", "citta", "borgo", "ristorante"): return preferito          # dentro una storia non si cambia posto per una parola generica
    return m[2] if m[0] else altrimenti


def genere(k, ww, i, seme):
    """Lo stesso mestiere al maschile o al femminile, come nel testo; se non si capisce, a caso ma sempre uguale per quella notizia."""
    nudo = re.sub(r"^(man|woman|person)-", "", k); u, d = "man-" + nudo, "woman-" + nudo
    if u not in F.FIGURE or d not in F.FIGURE: return k
    prima = piatto(ww[i - 1]).strip() if i else ""; w = _parole(ww[i])[0].lower() if _parole(ww[i]) else ""
    if prima in ("la", "una", "della", "alla", "dalla", "le", "delle") or w.endswith(("trice", "essa", "trici")): return d
    if prima in ("il", "un", "del", "al", "dal", "lo", "uno", "dello") or w.endswith("tore"): return u
    return d if Random(f"{seme}{nudo}").random() < .5 else u


def monta(battute, parole, inizi, emoji=None, zona="", serio=False, riserva="sparkles", generale=None):
    """Una inquadratura per frase. parole: [(parola, secondo)] della scena; emoji: per ogni frase quelle suggerite dalla IA."""
    out, i = [], 0; tutto = generale or " ".join(battute); base = luogo_di(tutto) or Random(tutto).choice(luoghi.DI_CASA.get(zona, ["raggi"])); prima = []
    prot = next((genere(f, b.split(), i0, tutto) for b in battute for i0, f, deb in figure_di(b) if not deb and f not in ATTREZZI and f not in VIETATE), None)      # chi resta in scena per tutta la storia
    for n, b in enumerate(battute):
        ww = b.split(); tempo = lambda k: parole[min(i + k, len(parole) - 1)][1]; trovate = figure_di(b); forti = [x for x in trovate if not x[2]]; scelte = [(tempo(k), genere(f, ww, k, tutto) if not serio else f) for k, f, _ in forti]
        if len(scelte) < 2 and all(f in ATTREZZI for _, f in scelte): scelte = [(tempo(k), f) for k, f, deb in trovate if deb and f in F.GENTE][:1] + scelte       # chi lo fa conta più dell'attrezzo
        ia = [F.nome(e) for e in spezza((emoji or [])[n] if emoji and n < len(emoji) else "")]; ia = [x for x in ia if x and x not in VIETATE and x not in [f for _, f in scelte]]
        if len(scelte) < 2: scelte += [(inizi[n] + .12 + .5 * j, f) for j, f in enumerate(ia[:2 - len(scelte) if scelte else 2])]
        if not scelte: scelte = [(tempo(k), genere(f, ww, k, tutto)) for k, f, _ in trovate[:2]]
        scelte = [x for x in scelte if x[1] not in VIETATE]
        if serio: scelte = [x for x in scelte if x[1] in SOBRIE][:2]
        if any(re.fullmatch(AZIONI[4][1], w.strip(".,:;!?").lower()) for w in ww) and len(scelte) > 1: scelte = [x for x in scelte if x[1] != "magnifying-glass-tilted-left"]       # la lente arriva gia come effetto
        if prot and not serio and len(scelte) < 2 and prot not in [f for _, f in scelte] and (n or not scelte): scelte = [(inizi[n] - .3, prot)] + [(max(s, inizi[n] + .15), f) for s, f in scelte]
        eredita = not scelte
        if eredita: scelte = [(inizi[n] - .3, f) for f in (prima[-2:] or ["warning" if serio else F.nome(riserva) or riserva])] if not (serio and not prima) else [(inizi[n] - .3, "newspaper")]
        scelte = sorted(scelte)[:3]; scelte[0] = (min(scelte[0][0], inizi[n] + .1), scelte[0][1])          # mai uno sfondo vuoto
        numero = cartello = None
        for k, w in enumerate(ww):
            p = _parole(w)[0] if _parole(w) else ""
            if not numero and NUMERO.match(p):
                seg = ww[k + 1].strip(".,:;!?") if k + 1 < len(ww) else ""; seg2 = ww[k + 2].strip(".,:;!?") if k + 2 < len(ww) else ""
                extra = seg if piatto(seg).strip() in SCALA else ""; extra += " " + seg2 if extra in ("mila", "milioni", "miliardi") and piatto(seg2).strip() in SCALA | {"orbite"} else ""
                if len(re.sub(r"\D", "", p)) > 1 or extra: numero = (tempo(k), p, extra.strip())
            q = piatto(p).strip()
            if not cartello and q in PAESI and p[:1].isupper() and q != zona and q != "italia": cartello = (tempo(k), p.upper())
        azione = None
        if not serio and not eredita:
            for k, w in enumerate(ww):
                a = next((a for a, r in AZIONI if re.fullmatch(r, _parole(w)[0].lower() if _parole(w) else "")), None)
                if a: azione = (tempo(k), a); break
        prima = [f for _, f in scelte]; out.append(dict(da=inizi[n], figure=scelte, luogo=luogo_di(b, base, base), numero=numero, cartello=cartello, azione=azione)); i += len(ww)
    return out


def spezza(e):
    """Stringa di emoji in singole emoji (tiene unite quelle composte)."""
    return re.findall(r"(?:[\U0001F1E6-\U0001F1FF]{2}|[^\s\w,.\-](?:\uFE0F|[\U0001F3FB-\U0001F3FF]|\u200D[^\s])*)", e or "")


# ------------------------------------------------------------------ luoghi
def _cielo(c, a, b):
    rett(c, -400, -400, W + 800, 1300, a); rett(c, -400, 420, W + 800, 1200, b)


def _nuvole(c, t, k=BIANCO):
    for i in range(4):
        x = (i * 340 + t * 22) % 1500 - 200; y = 150 + (i % 3) * 95
        for dx, r in ((0, 44), (52, 58), (108, 40)): cerchio(c, x + dx, y, r, k, .85)


def raggi(c, t):
    rett(c, -400, -400, W + 800, 2000, SOLE); col(c, "#FFD15C")
    for i in range(12): a = i * math.pi / 6 + t * .12; col(c, "#FFD15C"); c.move_to(540, 620); c.line_to(540 + 1600 * math.cos(a), 620 + 1600 * math.sin(a)); c.line_to(540 + 1600 * math.cos(a + .26), 620 + 1600 * math.sin(a + .26)); c.close_path(); c.fill()


def spiaggia(c, t):
    _cielo(c, "#8FD0CB", "#A6DEDA"); cerchio(c, 880, 210, 100, SOLE); _nuvole(c, t); onda(c, 610, 10, t * 1.3, MARE, 900); onda(c, 690, 12, t * 1.6 + 1, "#7CC7C4", 900); rett(c, -400, 790, W + 800, 800, SABBIA)
    for x, k in ((110, CORALLO), (985, MARE)):
        rett(c, x - 7, 520, 14, 330, BIANCO); col(c, k); c.move_to(x - 150, 540); c.curve_to(x - 120, 370, x + 120, 370, x + 150, 540); c.close_path(); c.fill(); col(c, BIANCO); c.move_to(x - 50, 540); c.curve_to(x - 40, 400, x + 40, 400, x + 50, 540); c.close_path(); c.fill()


def onde(c, t):
    _cielo(c, "#A9D8F0", "#C4E6F7"); _nuvole(c, t)
    for i, k in enumerate(("#7CC7C4", "#1A93A2", MARE)): onda(c, 520 + i * 150, 46 - i * 6, t * (1.4 + .3 * i) + i * 2, k, 1600, 150 + 30 * i)


def sottomare(c, t):
    rett(c, -400, -400, W + 800, 2000, MARE); rett(c, -400, 560, W + 800, 1200, "#0F6A78")
    for i in range(14): f = (t * .2 + i / 14) % 1; cerchio(c, (i * 211) % W, 1150 - 1200 * f, 8 + i % 4 * 6, "#7CC7C4", .8)
    for x in (70, 160, 930, 1010): col(c, "#1E7A4C"); c.set_line_width(30); c.set_line_cap(1); q = 40 * math.sin(t * 1.6 + x); c.move_to(x, 1190); c.curve_to(x + q, 1020, x - q, 900, x + q, 760 + x % 90); c.stroke()
    rett(c, -400, 1060, W + 800, 400, SABBIA)


def spazio(c, t):
    rett(c, -400, -400, W + 800, 2000, "#141E45"); R = Random(4)
    for i in range(46): cerchio(c, R.randint(0, W), R.randint(0, 1100), 2 + 3 * abs(math.sin(t * 2 + i)), BIANCO)
    cerchio(c, 900, 250, 115, CORALLO); cerchio(c, 860, 220, 26, "#C93A24"); cerchio(c, 940, 290, 18, "#C93A24"); cerchio(c, 540, 1950, 1000, "#46557A"); cerchio(c, 300, 1070, 44, "#33405C"); cerchio(c, 790, 1100, 60, "#33405C")


def deserto(c, t):
    _cielo(c, "#FBBE6B", "#F9C97F"); cerchio(c, 860, 230, 105, BIANCO)
    for x, h in ((190, 420), (820, 330)):
        col(c, "#E0A458"); c.move_to(x - h * .8, 800); c.line_to(x, 800 - h); c.line_to(x + h * .8, 800); c.close_path(); c.fill(); col(c, "#C98A4B"); c.move_to(x, 800 - h); c.line_to(x + h * .8, 800); c.line_to(x + h * .22, 800); c.close_path(); c.fill()
    onda(c, 790, 26, 1, SABBIA, 1600, 260)


def neve(c, t):
    _cielo(c, "#2C5C8F", "#4F86BD"); onda(c, 700, 40, 2, "#DCEBF5", 1600, 260); onda(c, 830, 24, .4, BIANCO, 1600, 300); R = Random(8)
    for x, q in ((120, 1.1), (950, .95), (255, .65)):
        for j in range(3): col(c, "#1E7A4C"); y = 760 - j * 95 * q; c.move_to(x - (125 - j * 28) * q, y); c.line_to(x, y - 165 * q); c.line_to(x + (125 - j * 28) * q, y); c.close_path(); c.fill()
    for i in range(42): cerchio(c, (R.randint(0, W) + 24 * math.sin(t + i)) % W, (R.randint(0, 1200) + t * R.randint(70, 150)) % 1230 - 20, R.randint(4, 10), BIANCO)


def stadio(c, t):
    rett(c, -400, -400, W + 800, 2000, "#2C5C8F"); rett(c, -400, 330, W + 800, 440, "#33405C"); R = Random(2)
    for j in range(5):
        for i in range(24): cerchio(c, i * 48 + (j % 2) * 24, 380 + j * 78 - 9 * abs(math.sin(t * 5 + i * .7 + j)), 17, R.choice([CORALLO, SOLE, BIANCO, "#3FC1B0"]))
    rett(c, -400, 760, W + 800, 800, "#4FA35A")
    for i in range(0, 8, 2): rett(c, i * 160 - 60, 760, 160, 800, "#5DB568")
    rett(c, -400, 766, W + 800, 10, BIANCO)
    for x in (120, 960): rett(c, x - 8, 90, 16, 250, INK); rett(c, x - 80, 60, 160, 80, BIANCO)


def palco(c, t):
    rett(c, -400, -400, W + 800, 2000, "#2E1D63")
    for i, k in enumerate((SOLE, CORALLO, "#3FC1B0", "#FF9FB0")):
        x = 140 + i * 265; a = .35 * math.sin(t * 1.8 + i * 1.6); col(c, k, .42); c.move_to(x, -20); c.line_to(x + 1000 * math.sin(a) - 150, 960); c.line_to(x + 1000 * math.sin(a) + 150, 960); c.close_path(); c.fill()
    rett(c, -400, 950, W + 800, 600, "#7A2348"); rett(c, -400, 950, W + 800, 24, SOLE)
    for i in range(12): cerchio(c, i * 100 - 10, 1190 - 22 * abs(math.sin(t * 6 + i * .8)), 58, INK)


def sala(c, t):
    rett(c, -400, -400, W + 800, 2000, "#170F36"); rett(c, 110, 130, 860, 760, BIANCO, .95); rett(c, 140, 160, 800, 700, "#FCE8C8")
    for i in range(5): rett(c, -400, 0, 0, 0, INK); rett(c, i * 24 - 20, -20, 14, 960, "#C93A24"); rett(c, W - i * 24, -20, 14, 960, "#C93A24")
    for j in range(2):
        for i in range(9): x = i * 130 + (j % 2) * 65 - 20; rett(c, x - 48, 1030 + j * 80, 96, 200, "#7A2348"); cerchio(c, x, 1030 + j * 80, 48, "#7A2348")


def ristorante(c, t):
    rett(c, -400, -400, W + 800, 2000, "#F9C97F")
    for i in range(-1, 12, 2): rett(c, i * 96, -400, 96, 1400, "#FBD99B")
    for x in (180, 540, 900): rett(c, x - 4, -20, 8, 130, INK); col(c, CORALLO); c.move_to(x - 75, 190); c.curve_to(x - 60, 90, x + 60, 90, x + 75, 190); c.close_path(); c.fill(); cerchio(c, x, 200, 22, SOLE)
    rett(c, -400, 930, W + 800, 700, CORALLO)
    for i in range(0, 12, 2): rett(c, i * 96, 930, 96, 60, BIANCO); rett(c, i * 96 + 96, 990, 96, 60, BIANCO)


def casa(c, t):
    rett(c, -400, -400, W + 800, 2000, "#7CC7C4"); rett(c, 90, 150, 290, 330, BIANCO); rett(c, 112, 172, 246, 286, "#2C5C8F"); cerchio(c, 290, 240, 34, SOLE); rett(c, 228, 172, 14, 286, BIANCO); rett(c, 112, 306, 246, 14, BIANCO)
    rett(c, 905, 520, 16, 420, INK); col(c, SOLE); c.move_to(830, 530); c.line_to(868, 400); c.line_to(958, 400); c.line_to(996, 530); c.close_path(); c.fill(); rett(c, -400, 930, W + 800, 700, "#9A6240")
    for i in range(6): rett(c, i * 210 - 40, 930, 8, 400, "#7B4A2E")
    ovale(c, 540, 1050, 430, 66, CORALLO); ovale(c, 540, 1050, 340, 48, "#F7A08F")


def albergo(c, t):
    rett(c, -400, -400, W + 800, 2000, "#7A2348")
    for i in range(-1, 12, 2): rett(c, i * 110, -400, 110, 1400, "#8B2F57")
    for x in (130, 950): rett(c, x - 85, 430, 170, 500, "#C98A4B"); rett(c, x - 65, 455, 130, 200, "#E0A458"); rett(c, x - 65, 680, 130, 220, "#E0A458"); cerchio(c, x + 50, 690, 12, SOLE)
    rett(c, -400, 920, W + 800, 700, "#C93A24"); rett(c, -400, 920, W + 800, 18, SOLE); cerchio(c, 540, 130, 62, SOLE); cerchio(c, 540, 130, 44, BIANCO)


def schermo(c, t):
    rett(c, -400, -400, W + 800, 2000, "#5B3FA0"); R = Random(6)
    for i in range(38): rett(c, R.randint(0, 27) * 40, (R.randint(0, 1200) + t * R.randint(60, 200)) % 1260 - 40, 36, 36, R.choice(["#7355BC", "#7355BC", "#7355BC", CORALLO, "#3FC1B0"]))
    for i in range(9): rett(c, i * 122, 1050, 116, 60, "#3FC1B0"); rett(c, i * 122 + 60, 1116, 116, 90, "#2B9C8E")


def laboratorio(c, t):
    rett(c, -400, -400, W + 800, 2000, "#C4E6F7"); rett(c, 60, 270, 960, 22, "#8FA3B8")
    for i, k in enumerate((CORALLO, SOLE, "#3FC1B0", "#5B3FA0", MARE)): x = 150 + i * 195; col(c, k); c.move_to(x - 20, 130); c.line_to(x + 20, 130); c.line_to(x + 20, 175); c.line_to(x + 62, 268); c.line_to(x - 62, 268); c.line_to(x - 20, 175); c.close_path(); c.fill(); cerchio(c, x + 8 * math.sin(t * 3 + i), 105 - 26 * ((t + i * .3) % 1), 11, k, .8)
    rett(c, -400, 950, W + 800, 700, "#46557A"); rett(c, -400, 950, W + 800, 24, BIANCO)


def scuola(c, t):
    rett(c, -400, -400, W + 800, 2000, "#F9C97F"); rett(c, 90, 120, 900, 600, "#9A6240"); rett(c, 116, 146, 848, 548, "#1E5A44"); col(c, BIANCO, .8); c.set_line_width(7); c.set_line_cap(1)
    for i in range(3): c.move_to(170, 230 + i * 58); c.line_to(300 + 46 * i, 230 + i * 58); c.stroke()
    c.arc(860, 250, 48, 0, 6.3); c.stroke(); rett(c, -400, 950, W + 800, 700, "#C98A4B"); rett(c, -400, 950, W + 800, 22, "#9A6240")


def museo(c, t):
    rett(c, -400, -400, W + 800, 2000, "#D9CBF7"); R = Random(3)
    for x, y, w, h in ((60, 170, 210, 270), (820, 150, 200, 300), (440, 110, 200, 150)):
        rett(c, x - 14, y - 14, w + 28, h + 28, SOLE); rett(c, x, y, w, h, BIANCO)
        for _ in range(4): cerchio(c, x + R.randint(40, w - 40), y + R.randint(40, h - 40), R.randint(14, 34), R.choice([CORALLO, MARE, SOLE, "#5B3FA0"]))
    rett(c, -400, 930, W + 800, 700, "#8FA3B8"); rett(c, -400, 930, W + 800, 20, BIANCO)


def via(c, t):
    _cielo(c, "#8FD0CB", "#A6DEDA"); _nuvole(c, t); onda(c, 760, 40, 1, "#4FA35A", 1500, 280); rett(c, -400, 860, W + 800, 700, "#33405C")
    for i in range(-1, 7): rett(c, i * 220 - (t * 260) % 220, 1010, 120, 20, BIANCO)


def istituzioni(c, t):
    _cielo(c, "#A9D8F0", "#C4E6F7"); _nuvole(c, t * .5); rett(c, 60, 470, 960, 500, "#E8DCC4"); col(c, "#D6C6A5"); c.move_to(20, 470); c.line_to(540, 250); c.line_to(1060, 470); c.close_path(); c.fill()
    for i in range(6): rett(c, 100 + i * 168, 500, 60, 430, BIANCO)
    rett(c, -400, 930, W + 800, 700, "#8FA3B8")


def montagna(c, t):
    _cielo(c, "#A9D8F0", "#C4E6F7"); _nuvole(c, t)
    for x, h, k in ((200, 560, "#46557A"), (880, 620, "#46557A"), (560, 480, "#5E7299")):
        col(c, k); c.move_to(x - h * .75, 880); c.line_to(x, 880 - h); c.line_to(x + h * .75, 880); c.close_path(); c.fill(); col(c, BIANCO); c.move_to(x - h * .19, 880 - h * .75); c.line_to(x, 880 - h); c.line_to(x + h * .19, 880 - h * .75); c.line_to(x + h * .06, 880 - h * .8); c.line_to(x - h * .04, 880 - h * .72); c.close_path(); c.fill()
    onda(c, 850, 22, 1, "#4FA35A", 1600, 260)


def bosco(c, t):
    _cielo(c, "#8FD0CB", "#A6DEDA"); _nuvole(c, t); onda(c, 760, 30, 2, "#7FB77E", 1600, 260)
    for x, q in ((90, 1.15), (985, 1), (260, .7), (830, .62)):
        rett(c, x - 20 * q, 640, 40 * q, 230, "#7B4A2E"); s = 6 * math.sin(t * 1.4 + x)
        for dx, dy, r in ((-60, 0, 90), (60, 0, 90), (0, -75, 105)): cerchio(c, x + dx * q + s, 610 + dy * q, r * q, "#1E7A4C")
    onda(c, 860, 14, .5, "#4FA35A", 1600, 300)


def notte(c, t):
    rett(c, -400, -400, W + 800, 2000, "#14233F"); cerchio(c, 850, 220, 90, "#FFE9A8"); cerchio(c, 885, 195, 78, INK); R = Random(5)
    for i in range(30): cerchio(c, R.randint(0, W), R.randint(20, 480), 2 + 2.5 * abs(math.sin(t * 2 + i)), BIANCO)
    _case(c, t, ["#22355C", "#2C3F6B"], "#FFC02E")


def _case(c, t, colori, luce):
    R = Random(11); x = -30
    while x < W + 40:
        w, h = R.randint(120, 190), R.randint(260, 520); k = R.choice(colori); rett(c, x, 930 - h, w, h + 20, k)
        for i in range(2):
            for j in range(int(h / 95)):
                if R.random() < .75: rett(c, x + w * (.2 + .4 * i), 960 - h + j * 90, w * .2, 40, luce)
        x += w + 8
    rett(c, -400, 930, W + 800, 700, "#33405C"); rett(c, -400, 930, W + 800, 20, "#8FA3B8")


def citta(c, t):
    _cielo(c, "#A9D8F0", "#C4E6F7"); cerchio(c, 180, 190, 85, SOLE); _nuvole(c, t); _case(c, t, ["#F7935A", "#F9C97F", "#E2527F", "#7CC7C4"], BIANCO)


SFONDI = dict(raggi=raggi, spiaggia=spiaggia, onde=onde, sottomare=sottomare, spazio=spazio, deserto=deserto, neve=neve, stadio=stadio, palco=palco, cinema=sala, ristorante=ristorante, casa=casa, albergo=albergo, schermo=schermo, laboratorio=laboratorio, scuola=scuola, museo=museo, strada=via,
              palazzo=istituzioni, montagna=montagna, bosco=bosco, notte=notte, citta=citta)
SFONDI.update(luoghi.ALTRI)
FASCIA = dict(raggi="#8A3B12", spiaggia=MARE, onde="#1D3B73", sottomare="#1D3B73", spazio="#141E45", deserto="#8A3B12", neve="#1D3B73", stadio="#1E7A4C", palco="#5E1238", cinema="#170F36", ristorante="#7A2348", casa="#0F6A78", albergo="#5E1238", schermo="#2E1D63", laboratorio="#0B4A57",
              scuola="#1E5A44", museo="#2E1D63", strada="#33405C", palazzo="#33405C", montagna="#1D3B73", bosco="#1E5A44", notte=INK, citta="#0F6A78")
FASCIA.update(luoghi.FASCE)
SOSPESE = {"cielo", "piscina", "spazio", "sottomare", "onde", "raggi", "schermo"}         # qui le figure galleggiano, altrove poggiano a terra


# ------------------------------------------------------------------ figure in scena
POSTI = {1: [(540, 690, 600)], 2: [(318, 740, 440), (762, 700, 440)], 3: [(235, 790, 330), (540, 560, 400), (850, 790, 330)]}


def molla(x):
    return 0 if x <= 0 else 1 if x >= 1 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def in_scena(c, Q, t, serio=False, tipo=0):
    """Le figure entrano quando la voce le nomina; chi c'era si sposta per far posto."""
    ff = Q["figure"]; n = sum(t >= s - .06 for s, _ in ff); E = stili.oggi.get("entrata", "fontana"); luogo = Q["luogo"]; az = Q["azione"] if Q["azione"] and t >= Q["azione"][0] - .05 else None
    if not n: return
    arrivo = ff[n - 1][0] - .06; q = min(1, (t - arrivo) / .28); q = 1 - (1 - q) ** 3; prot = n - 1 if az and ff[n - 1][0] <= az[0] else 0
    for i in range(n):
        x1, y1, l1 = POSTI[n][i]; x0, y0, l0 = POSTI[n - 1][i] if i < n - 1 else (x1, y1, l1); x, y, l = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, l0 + (l1 - l0) * q; rot, sy, spec = 0, 1, bool((tipo + i) % 2) and n > 1; e = t - ff[i][0] + .06
        s = molla(e / .3)
        if serio: s = min(1, e / .3); s = 1
        else:
            if E == "pioggia": y -= 900 * (1 - min(1, e / .26)) ** 2; sy = 1 - .16 * math.exp(-max(0, e - .26) * 9) * (e > .26); s = 1
            elif E == "fontana": y += 760 * (1 - molla(e / .32)); s = 1
            elif E == "spirale": rot = 3 * (1 - min(1, e / .3)) ** 2
            u = e + i * .7; rot += .035 * math.sin(u * 3.1); y += (16 * math.sin(u * 2.3) if luogo in SOSPESE else -12 * abs(math.sin(u * 4.2)))
        if az and i == prot:
            u = t - az[0]; a = az[1]
            if a == "vola": y -= min(1, u / .9) ** 2 * 90 + 14 * math.sin(u * 7); rot -= .16 * min(1, u * 2)
            elif a == "corre": x += 70 * math.sin(u * 5); rot += .13 * math.sin(u * 14); y -= 18 * abs(math.sin(u * 14))
            elif a == "cade": p = min(1, u / .35); rot += .42 * p * p; y += 60 * p * p; sy *= 1 - .08 * math.exp(-max(0, u - .35) * 8) * (u > .35)
            elif a == "cresce": l *= 1 + .24 * molla(u / .5)
            elif a == "vince": y -= 120 * abs(math.sin(min(u, 1.2) * 7.85)) * math.exp(-u); rot += .1 * math.sin(u * 12)
            elif a == "sparisce": p = max(0, min(1, (u - .15) / .55)); x += (900 if x >= 500 else -900) * p ** 2 * (u < 1.3); s *= 1 if u < 1.3 else molla((u - 1.3) / .3)
            elif a == "balla": rot += .16 * math.sin(u * 8.5); sy *= 1 + .06 * math.sin(u * 17)
            elif a == "trema": x += 9 * math.sin(u * 60)
        if luogo not in SOSPESE and not serio: _ombra(c, x, POSTI[n][i][1] + POSTI[n][i][2] * .48, l * .33 * min(1, max(0, s)))
        F.disegna(c, ff[i][1], x, y, l * s, rot, spec, sy, tipo * 5 + i)
    if az and not serio: _effetto(c, az, t - az[0], POSTI[n][min(prot, n - 1)])


def _ombra(c, x, y, r):
    if r < 2: return
    c.save(); c.translate(x, y); c.scale(1, .16); c.new_path(); c.arc(0, 0, r, 0, 7); c.restore(); col(c, INK, .22); c.fill()


def _effetto(c, az, u, posto):
    x, y, l = posto; a = az[1]
    if a == "vince" and u < 2.2:
        R = Random(7)
        for i in range(34): v = R.random() * 6.28; d = 760 * (1 - math.exp(-u * 2.6)) * R.uniform(.4, 1); c.save(); c.translate(x + d * math.cos(v), y - 120 + d * .8 * math.sin(v) + 260 * u * u); c.rotate(u * 7 + i); rett(c, -13, -8, 26, 16, R.choice([SOLE, CORALLO, BIANCO, "#3FC1B0"])); c.restore()
    elif a == "trova" and u < 1.5:
        k = min(1, u / 1.0); F.disegna(c, "magnifying-glass-tilted-left", x - 260 + 520 * k, y - 60 + 90 * math.sin(k * 6), 300 * molla(u / .2) * (1 if u < 1.2 else max(0, 1 - (u - 1.2) / .3)))
    elif a == "corre":
        for i in range(4): rett(c, x - l * .8 - 60 * ((u * 5 + i * .3) % 1), y - 130 + i * 85, 120, 12, BIANCO, .9)
    elif a == "vola":
        for i in range(5): cerchio(c, x - 60 + i * 30, y + l * .5 + 50 * ((u * 3 + i * .21) % 1), 26 * (1 - (u * 3 + i * .21) % 1) + 6, BIANCO, .9)
    elif a == "balla":
        for i in range(3): F.disegna(c, "musical-note", 200 + i * 340, 330 - 130 * ((u * .8 + i * .33) % 1), 120, .3 * math.sin(u * 6 + i))
    elif a == "trema" and u < .8:
        for i in range(10): v = i * .628; col(c, SOLE); c.set_line_width(14); c.set_line_cap(1); c.move_to(x + l * .62 * math.cos(v), y + l * .62 * math.sin(v)); c.line_to(x + l * .8 * math.cos(v), y + l * .8 * math.sin(v)); c.stroke()


def conta(p, u):
    """Il numero sale fino al valore vero, scritto proprio come nel testo."""
    if u >= .55 or not re.fullmatch(r"\d{1,3}(\.\d{3})+|\d+", p): return p
    v = int(p.replace(".", ""))
    if 1000 <= v <= 2100 and "." not in p: return p
    x = int(v * (1 - (1 - max(0, u) / .55) ** 3)); return f"{x:,}".replace(",", ".") if "." in p else str(x)


def quadro(c, S, t):
    """Sfondo e figure della frase in corso, con un colpo di camera a ogni frase."""
    qq = S["quadri"]; k = max([i for i, q in enumerate(qq) if t >= q["da"] - .08], default=0); Q = qq[k]; serio = S.get("serio"); u = max(0, t - Q["da"] + .08); segno = 1 if (k + S.get("numero", 0)) % 2 else -1
    m = "deriva" if serio else stili.oggi.get("moto", "colpo"); z, dx, rot, td = 1.03 + .012 * u, 0, 0, t
    if m == "colpo": z += .1 * math.exp(-u * 7)
    elif m == "altalena": z += .05; rot = .022 * segno * (1 - math.exp(-u * 6)) + .01 * math.sin(t * 2.4)
    elif m == "scatto": td = int(t * 10) / 10; z += .04 * (k % 2)
    elif m == "molleggio": z += .05 * math.exp(-u * 5) * math.cos(u * 22) + .03
    elif not serio: z += .06; dx = 36 * segno * min(1, u / 2.5) - 18 * segno
    num = Q["numero"]; p = 0 if not num else min(1, max(0, (t - num[0] + .1) / .25)); q = 1 - .32 * p * (2 - p)
    c.save(); c.translate(540 + dx, 640); c.rotate(rot); c.scale(z, z); c.translate(-540, -640); SFONDI[Q["luogo"]](c, td + S.get("sfasa", 0)); c.translate(540, 1010); c.scale(q, q); c.translate(-540, -1010); in_scena(c, Q, td if m == "scatto" else t, serio, S.get("numero", 0)); c.restore()
    return Q
