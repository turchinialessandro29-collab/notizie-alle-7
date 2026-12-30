"""Monta il video verticale 1080x1920: scene, testi, voce e musica."""
import math, os, subprocess, sys, wave
from pathlib import Path
import cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
from disegni import *
import figure as F, regia, stili

TEMA = {"rimini": dict(ombrelloni=(CORALLO, MARE, SOLE), grande=(SOLE, BIANCO), passaggio=(CORALLO, BIANCO), forte=CORALLO, fine=(CORALLO, SOLE)),
        "italia": dict(ombrelloni=(TRICOLORE[0], INK, TRICOLORE[1]), grande=(TRICOLORE[0], BIANCO), passaggio=(TRICOLORE[0], TRICOLORE[1]), forte=TRICOLORE[1], fine=(TRICOLORE[0], TRICOLORE[1])),
        "mondo": dict(ombrelloni=(SOLE, INK, MARE), grande=(SOLE, BIANCO), passaggio=("#2F5BD0", BIANCO), forte="#2F5BD0", fine=("#2F5BD0", SOLE)),
        "curiosita": dict(ombrelloni=(CORALLO, INK, SOLE), grande=(CORALLO, BIANCO), passaggio=(SOLE, BIANCO), forte=CORALLO, fine=("#5B3FA0", SOLE)),
        "intervista": dict(ombrelloni=(CORALLO, INK, SOLE), grande=(SOLE, BIANCO), passaggio=("#3FC1B0", BIANCO), forte=CORALLO, fine=("#12808F", CORALLO))}

QUI = Path(__file__).resolve().parent
FPS, SR, PASS = 30, 44100, 9      # PASS = fotogrammi per aprire/chiudere l'ombrellone
SX, LARG = 72, 880                # testo lontano dai pulsanti di TikTok/Reels a destra e in basso
FT = {"t": "Anton-Regular.ttf", "b": "FiraSans-Bold.ttf", "m": "FiraSans-Medium.ttf"}
_c = {}


CAP = .86                               # altezza delle maiuscole di Anton: gli altri caratteri si adeguano


def _carattere():
    return stili.oggi.get("carattere", ("Anton-Regular.ttf", 1))


def font(k, d):
    if k != "t": return _c.setdefault((k, d), ImageFont.truetype(str(QUI / "font" / FT[k]), d))
    nome, q = _carattere(); key = ("t", d, nome)
    if key not in _c:
        p = str(QUI / "font" / nome); alto = _c.setdefault(("cap", nome), -ImageFont.truetype(p, 400).getbbox("H", anchor="ls")[1] / 400)
        _c[key] = ImageFont.truetype(p, max(8, round(d * CAP * q / alto)))
    return _c[key]


def scritta(testo, k, d, colore, bordo=0):
    """Testo come superficie cairo, con le sue misure (in cache)."""
    rgbv = rgb(colore); key = (testo, k, d, rgbv, bordo, _carattere()[0] if k == "t" else 0)
    if key not in _c:
        f = font(k, d); w = math.ceil(f.getlength(testo)) + 8
        if k == "t": h = round(d * 1.505); base = round(d * (1.176 - CAP / 2) - f.getbbox("H", anchor="ls")[1] / 2)     # maiuscole sempre centrate allo stesso posto
        else: asc, desc = f.getmetrics(); h = asc + desc; base = asc
        im = Image.new("L", (w + 2 * bordo, h + 2 * bordo)); ImageDraw.Draw(im).text((4 + bordo, base + bordo), testo, 255, font=f, anchor="ls", stroke_width=bordo)
        a = np.asarray(im, np.float32)[..., None] / 255; r, g, b = rgbv
        px = np.ascontiguousarray((np.concatenate([a * b, a * g, a * r, a], 2) * 255).astype(np.uint8))
        _c[key] = (cairo.ImageSurface.create_for_data(px, cairo.FORMAT_ARGB32, w + 2 * bordo, h + 2 * bordo, (w + 2 * bordo) * 4), w - 8, h, px)
    return _c[key]


def posa_bordo(c, testo, d, colore, largo, x, y):
    sup = scritta(testo, "t", d, colore, largo)[0]; c.set_source_surface(sup, x - 4 - largo, y - largo); c.paint()


def posa(c, testo, k, d, colore, x, y, a=1.0, s=1.0, centro=False):
    sup, w, h, _ = scritta(testo, k, d, colore)
    if centro:
        x -= w / 2
    c.save()
    if s != 1:
        c.translate(x + w / 2, y + h / 2); c.scale(s, s); c.translate(-x - w / 2, -y - h / 2)
    c.set_source_surface(sup, x - 4, y); c.paint_with_alpha(max(0, min(1, a))); c.restore()
    return w


def a_capo(testo, k, d, larg):
    f, righe, r = font(k, d), [], ""
    for p in testo.split():
        if r and f.getlength(r + " " + p) > larg:
            righe.append(r); r = p
        else:
            r = f"{r} {p}".strip()
    return righe + [r]


def adatta(testo, k, larg, alt, massimo, minimo, inter):
    for d in range(massimo, minimo - 1, -2):
        righe = a_capo(testo, k, d, larg)
        if len(righe) * d * inter <= alt and max(font(k, d).getlength(r) for r in righe) <= larg:
            break
    return righe, d


def molla(x):
    return 0 if x <= 0 else 1 if x >= 1 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def emoji(e, d=109):
    """Emoji a colori (carattere Noto), o niente se non disponibile."""
    if ("emoji", e) not in _c:
        r = None
        try:
            f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
            im = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); ImageDraw.Draw(im).text((75, 75), e, font=f, embedded_color=True, anchor="mm")
            q = im.getbbox()
            if q and q[2] - q[0] > 40:
                a = np.asarray(im.resize((300, 300), Image.LANCZOS), np.float32); al = a[..., 3:] / 255
                px = np.ascontiguousarray(np.concatenate([a[..., 2:3] * al, a[..., 1:2] * al, a[..., :1] * al, a[..., 3:]], 2).astype(np.uint8))
                r = (cairo.ImageSurface.create_for_data(px, cairo.FORMAT_ARGB32, 300, 300, 1200), px)
        except Exception:
            pass
        _c[("emoji", e)] = r
    return _c[("emoji", e)]


def posa_emoji(c, e, x, y, lato, rot=0, a=1):
    r = emoji(e)
    if r and lato > 1:
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(lato / 300, lato / 300); c.set_source_surface(r[0], -150, -150); c.paint_with_alpha(max(0, min(1, a))); c.restore()


def adesivo(c, testo, x, y, d, sfondo, inchiostro, rot=0, s=1, centro=False):
    if s <= 0: return
    _, w, h, _ = scritta(testo, "t", d, inchiostro)
    if w > 880 - d * .7: d = int(d * (880 - d * .7) / w); _, w, h, _ = scritta(testo, "t", d, inchiostro)
    L = w + d * .7
    c.save(); c.translate(x + (0 if centro else L / 2), y); c.rotate(rot); c.scale(s, s)
    rett(c, -L / 2 + 9, -d * .72 + 10, L, d * 1.44, INK, .35); rett(c, -L / 2, -d * .72, L, d * 1.44, sfondo)
    posa(c, testo, "t", d, inchiostro, 0, -h / 2 - d * .02, centro=True); c.restore()


def gruppi(parole):
    """Spezza il parlato in didascalie da 1-4 parole."""
    out, g = [], []
    for p in parole:
        if g and (len(g) >= 4 or len(" ".join(x[0] for x in g)) + len(p[0]) > 19 or g[-1][0][-1] in ".!?:,"):
            out.append(g); g = []
        g.append(p)
    return out + ([g] if g else [])


def karaoke(c, S, t, cy, massimo=136, larg=920):
    gg = S["gruppi"]; n = next((i for i in range(len(gg) - 1, -1, -1) if t >= gg[i][0][1] - .04), None)
    if n is None: return
    g = gg[n]; testi = [p[0].upper().strip(",.:;") if p[0][-1] in ",.:;" else p[0].upper() for p in g]
    if n not in S["impag"]:
        for d in range(massimo, 59, -4):
            righe, r, x = [], [], 0; f = font("t", d); sp = d * .24
            for i, p in enumerate(testi):
                w = f.getlength(p)
                if r and x + sp + w > larg: righe.append((r, x)); r, x = [], 0
                r.append((i, x + (sp if r else 0), w)); x += (sp if len(r) > 1 else 0) + w
            righe.append((r, x))
            if len(righe) <= 2 and max(q for _, q in righe) <= larg: break
        S["impag"][n] = (righe, d)
    righe, d = S["impag"][n]; modo = "riquadro" if S.get("serio") else stili.oggi.get("scritte", "riquadro"); alt = d * 1.3; y0 = cy - alt * len(righe) / 2; dt = t - g[0][1] + .04; e = molla(dt / .16)
    c.save(); c.translate(540, cy)
    if modo == "timbro": q = 1 + .9 * max(0, 1 - dt / .1); c.rotate(-.035 if n % 2 else .03); c.scale(q, q)
    elif modo == "sottolinea": c.translate(0, 70 * (1 - min(1, dt / .14)) ** 2)
    elif modo != "onda": c.scale(.8 + .2 * e, .8 + .2 * e)
    c.translate(-540, -cy)
    for k, (r, tot) in enumerate(righe):
        for i, x, w in r:
            X, Y = 540 - tot / 2 + x, y0 + k * alt; attiva = g[i][1] <= t + .02 and (i + 1 == len(g) or t + .02 < g[i + 1][1]); luce = "#5FE0CE" if len(g[i]) > 2 and g[i][2] == "U" else SOLE; detta = g[i][1] <= t + .02
            if modo == "riquadro":
                if attiva: rett(c, X - d * .1, Y + d * .14, w + d * .2, d * 1.2, luce)
                posa(c, testi[i], "t", d, INK if attiva else BIANCO, X, Y)
            elif modo == "contorno":
                s = 1.1 if attiva else 1; c.save(); c.translate(X + w / 2, Y + d * .75); c.scale(s, s); c.translate(-X - w / 2, -Y - d * .75); posa_bordo(c, testi[i], d, INK, max(6, d // 9), X, Y); posa(c, testi[i], "t", d, luce if attiva else BIANCO, X, Y); c.restore()
            elif modo == "sottolinea":
                if detta:
                    q = min(1, (t + .02 - g[i][1]) / .12); rett(c, X - 4, Y + d * 1.24, (w + 8) * q, d * .13, luce if attiva else CORALLO)
                posa(c, testi[i], "t", d, luce if attiva else BIANCO, X, Y)
            elif modo == "onda":
                q = molla((t + .04 - g[i][1]) / .16); posa(c, testi[i], "t", d, INK, X + 7, Y + 8 - 12 * math.sin(t * 6 + i * 1.1), .6 if detta else 0); posa(c, testi[i], "t", d, luce if attiva else BIANCO, X, Y - 12 * math.sin(t * 6 + i * 1.1), 1 if detta else .28, .85 + .15 * q)
            else:
                rett(c, X - d * .13, Y + d * .14, w + d * .26, d * 1.2, luce if attiva else BIANCO); posa(c, testi[i], "t", d, INK, X, Y)
    c.restore()


def bordo_su(c, x):
    """Profilo del pannello delle scritte, in pixel verso l'alto."""
    b = stili.oggi.get("bordo", "dritto")
    return {"dritto": 0, "onde": 20 + 20 * math.sin(x / 74), "zigzag": 44 * abs((x / 90) % 2 - 1), "diagonale": 62 * x / W, "tendone": 0, "gradini": 24 * (int(x / 135) % 3)}[b]


def pannello(c, colore):
    b = stili.oggi.get("bordo", "dritto"); y = 1180
    if stili.oggi and stili.oggi["tavolozza"][0] != "riviera":          # fondo profondo, preso dai colori del giorno
        q = {"#2A1650": .08, "#0B4A57": .5}.get(colore, (.1, .32, .52)[int(colore[1:], 16) % 3]); a, m = rgb(INK), rgb(MARE); c.set_source_rgba(*[x * (1 - q) + z * q for x, z in zip(a, m)], 1)
    else: col(c, colore)
    c.move_to(0, H); passo = 1 if b == "gradini" else 10
    for x in range(0, W + 1, passo): c.line_to(x, y - bordo_su(c, x))
    c.line_to(W, H); c.close_path(); c.fill()
    if b == "tendone":
        for i in range(9):
            col(c, CORALLO if i % 2 else BIANCO); X = i * 120; c.move_to(X, y - 36); c.line_to(X + 120, y - 36); c.line_to(X + 120, y + 8); c.arc(X + 60, y + 8, 60, 0, math.pi); c.close_path(); c.fill()


def con_stile(c, t, disegna, calmo=False):
    """Disegna l'illustrazione (dentro 1080x1185) con la tecnica del giorno."""
    k = "piatto" if calmo else stili.oggi.get("tecnica", "piatto")
    if k == "pixel":
        q = 9; s = _c.setdefault("pixel", cairo.ImageSurface(cairo.FORMAT_RGB24, W // q, 1188 // q)); p = stili.Penna(s); p.set_antialias(cairo.ANTIALIAS_NONE); p.scale(1 / q, 1 / q); disegna(p); s.flush()
        c.save(); c.rectangle(0, 0, W, 1185); c.clip(); c.scale(q, q); c.set_source_surface(s, 0, 0); c.get_source().set_filter(cairo.FILTER_NEAREST); c.paint(); c.restore(); return
    c.save(); c.rectangle(0, 0, W, 1185); c.clip()
    if hasattr(c, "colore"): c.tecnica, c.tempo = k, t
    disegna(c)
    if hasattr(c, "colore"): c.tecnica = None
    if k in ("fumetto", "inchiostro", "carta", "vetrata"):
        if ("trama", k) not in _c:                           # retino, grana della carta o luce del vetro
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 1185); p = cairo.Context(s); R = Random(1)
            if k in ("fumetto", "inchiostro"):
                for j in range(75):
                    for i in range(70): p.arc(i * 16 + (j % 2) * 8, j * 16, 1.2 + 3.6 * max(0, (j - 25) / 50), 0, 7); p.close_path(); p.new_sub_path()
                p.set_source_rgba(0, 0, 0, .13); p.fill()
            elif k == "carta":
                for _ in range(2600): p.rectangle(R.randint(0, W), R.randint(0, 1185), R.randint(2, 26), 1.5); p.set_source_rgba(*([1] * 3 if R.random() < .5 else [0] * 3), .07); p.fill()
            else:
                for i in range(5): x = i * 300 - 200; p.move_to(x, 0); p.line_to(x + 90, 0); p.line_to(x + 500, 1185); p.line_to(x + 360, 1185); p.close_path(); p.set_source_rgba(1, 1, 1, .1); p.fill()
            _c[("trama", k)] = s
        c.set_source_surface(_c[("trama", k)], 0, 0); c.paint()
    c.restore()


def camera(c, S, t, disegno, base=1.33):
    """Illustrazione a tutto campo, mossa nel modo del giorno a ogni nuova frase."""
    serio = S.get("serio"); ultimo = max([f for f in S["frasi"] if f <= t], default=0); k = sum(f <= t for f in S["frasi"]); u = t - ultimo; m = "deriva" if serio else stili.oggi.get("moto", "colpo"); segno = 1 if k % 2 else -1
    z, dx, dy, r, sy, td = base * (1 + .012 * t), 0, 0, 0, 1, t
    if m == "colpo": z += base * .10 * math.exp(-u * 7) + (.09 if k % 2 == 0 else 0)
    elif m == "altalena": z *= 1.12; r = .045 * segno * (1 - math.exp(-u * 6)) + .02 * math.sin(t * 2.4)
    elif m == "scatto": z *= 1.05 + (.16 if k % 2 == 0 else 0); td = int(t * 8) / 8; dx = 7 * math.sin(int(t * 8) * 2.1); dy = -5 * abs(math.cos(int(t * 8) * 1.7))       # passo uno, come l'animazione a scatti
    elif m == "molleggio": q = math.exp(-u * 5) * math.cos(u * 22); sy = 1 + .11 * q; z *= 1.09 - .05 * q
    elif not serio: z *= 1.14; dx = 78 * segno * min(1, u / 2.5) - 39 * segno
    if disegno == "animali": stili.oggi["animale"] = S.get("animale") or stili.oggi.get("animale", "gatto")
    mirror = -1 if stili.oggi.get("specchio") and disegno != "economia" else 1

    def disegna(p):
        p.translate(540 + dx, 1188 + dy); p.rotate(r); p.scale(z * mirror, z * sy); p.translate(-540, -ORIZ - 6)
        if r: rett(p, -400, -300, W + 800, 330, "#8FD0CB")
        SCENE[disegno](p, td + S.get("sfasa", 0))
    con_stile(c, td, disegna, serio)


def sopra(c, S, Q, t):
    """Numero grande e cartello del posto, nel momento in cui la voce li dice."""
    if Q["cartello"] and t >= Q["cartello"][0] - .05:
        u = t - Q["cartello"][0] + .05; _, w, _, _ = scritta(Q["cartello"][1], "t", 58, INK); adesivo(c, Q["cartello"][1], 60, 300, 58, CORALLO, BIANCO, -.02, molla(u / .28)); F.disegna(c, "round-pushpin", 60 + w + 95, 290 - 60 * math.exp(-u * 8), 110 * molla(u / .3), .1 * math.sin(t * 4))
    if Q["numero"] and t >= Q["numero"][0] - .05:
        s, p, extra = Q["numero"]; u = t - s + .05; y = 395; d = 200 if len(p) < 7 else 150; q = molla(u / .25) * (1 + .03 * math.sin(t * 6)); x = regia.conta(p, u)
        adesivo(c, x, 540, y, d, SOLE, INK, -.03, q, True)
        if extra: adesivo(c, extra.upper(), 540, y + d * .74 + 36, 66, INK, BIANCO, .02, molla((u - .1) / .25), True)


def avanzamento(c, S, t):
    if not S.get("tot"): return
    n, k = S["tot"], S["passo"]; L = (960 - 10 * (n - 1)) / n
    for i in range(n): x = 60 + i * (L + 10); rett(c, x, 118, L, 12, INK, .35); q = 1 if i < k else t / S["durata"] if i == k else 0; rett(c, x, 118, max(0, L * q), 12, BIANCO)


def con_quadro(c, S, t):
    tieni = []; con_stile(c, t, lambda p: tieni.append(regia.quadro(p, S, t))); return tieni[0]


def scena_apertura(c, S, t):
    Q = con_quadro(c, S, t); pannello(c, regia.FASCIA[Q["luogo"]]); sopra(c, S, Q, t)
    adesivo(c, S["canale"], 540, 1180, 84, SOLE, INK, -.035, molla((t + .2) / .3), True); karaoke(c, S, t, 1430, 130)


def scena_storia(c, S, t):
    Q = con_quadro(c, S, t); pannello(c, INK if S.get("serio") else regia.FASCIA[Q["luogo"]]); avanzamento(c, S, t); sopra(c, S, Q, t)
    adesivo(c, S["tag"], 60, 1180, 66, BIANCO, INK, -.03, molla((t - .05) / .3)); adesivo(c, S["canale"], 60, 190, 40, SOLE, INK, 0)
    q = molla((t - .1) / .35); c.save(); c.translate(968, 206); c.scale(max(.01, q), max(.01, q)); cerchio(c, 6, 7, 62, INK, .35); cerchio(c, 0, 0, 62, CORALLO)
    posa(c, str(S["numero"]), "t", 82, BIANCO, 0, -62, centro=True); c.restore()
    karaoke(c, S, t, 1418)


def scena_chiusura(c, S, t):
    T = TEMA[S["zona"]]; rett(c, 0, 0, W, H, T["fine"][0]); ombrellone(c, 540, 520, (290 + 16 * math.exp(-(t % .5) * 8)) * molla(t / .4), t * .5, T["fine"][1], BIANCO); ff = S["emojis"]; n = max(1, len(ff))
    for i, e in enumerate(ff):                       # tornano i protagonisti di tutte le storie
        x, y, l = 540 + 350 * math.cos(t * .7 + i * 6.283 / n), 540 + 330 * math.sin(t * .7 + i * 6.283 / n), 250 * molla((t - .15 - i * .1) / .35)
        F.disegna(c, e, x, y, l, .12 * math.sin(t * 4 + i), tipo=i) if F.esiste(e) else posa_emoji(c, e, x, y, l * .76, .2 * math.sin(t * 4 + i))
    karaoke(c, S, t, 1200, 132); q = molla((t - 1) / .3); adesivo(c, S["profilo"] or "SCRIVILO NEI COMMENTI", 540, 1455, 62, BIANCO, INK, .03 * math.sin(t * 6), q, True)


def persona(c, x, y, bocca, parla, t):
    """Chi intervista: ogni giorno una persona diversa."""
    A = stili.oggi.get("persona") or dict(donna=False, pelle=stili.PELLI[0], capelli=stili.CAPELLI[0], taglio=0, giacca=CORALLO, collo="cravatta", occhiali="", extra=""); pelle, ombra = A["pelle"]; pelo, tg, dn = A["capelli"], A["taglio"], A["donna"]
    c.set_line_cap(1); c.set_line_join(1); y -= 7 * abs(math.sin(t * 9)) if parla else 2 * math.sin(t * 2)
    if dn and tg in (0, 1):                                  # capelli lunghi dietro
        col(c, pelo); L = 250 if tg == 0 else 120; c.move_to(x - 128, y - 30); c.curve_to(x - 180, y + L * .5, x - 150, y + L, x - 95, y + L); c.line_to(x + 95, y + L); c.curve_to(x + 150, y + L, x + 180, y + L * .5, x + 128, y - 30); c.close_path(); c.fill()
    if dn and tg == 2: cerchio(c, x, y - 178, 62, pelo)
    col(c, A["giacca"]); c.move_to(x - 175, 1190); c.curve_to(x - 170, y + 175, x - 90, y + 160, x, y + 155); c.curve_to(x + 90, y + 160, x + 170, y + 175, x + 175, 1190); c.close_path(); c.fill()
    if A["collo"] in ("cravatta", "papillon"):
        col(c, BIANCO); c.move_to(x - 48, y + 158); c.line_to(x + 48, y + 158); c.line_to(x, y + 290); c.close_path(); c.fill(); col(c, INK)
        if A["collo"] == "cravatta": c.move_to(x - 13, y + 172); c.line_to(x + 13, y + 172); c.line_to(x + 20, y + 270); c.line_to(x, y + 292); c.line_to(x - 20, y + 270); c.close_path(); c.fill()
    elif A["collo"] == "bretelle":
        for s in (-1, 1): rett(c, x + s * 78 - 11, y + 172, 22, 400, INK)
    elif A["collo"] == "sciarpa": pass
    elif A["collo"] == "maglia":
        for i in range(4): rett(c, x - 150, y + 235 + i * 62, 300, 22, BIANCO)
    rett(c, x - 36, y + 90, 72, 80, ombra)
    if A["collo"] == "papillon":
        for s in (-1, 1): col(c, SOLE); c.move_to(x, y + 178); c.line_to(x + s * 58, y + 148); c.line_to(x + s * 58, y + 210); c.close_path(); c.fill()
        cerchio(c, x, y + 179, 13, INK)
    if A["collo"] == "sciarpa": ovale(c, x, y + 160, 96, 40, SOLE); rett(c, x + 26, y + 170, 50, 150, SOLE); rett(c, x + 26, y + 270, 50, 16, CORALLO)
    if A["collo"] == "collana":
        for i in range(-4, 5): cerchio(c, x + i * 15, y + 196 - abs(i) * abs(i) * 2.2, 10, BIANCO)
    c.save(); c.translate(x, y); c.scale(1, 1.12); cerchio(c, 0, 0, 118, pelle); c.restore()
    for s in (-1, 1): cerchio(c, x + s * 116, y + 10, 24, pelle)
    if A["extra"] == "orecchini":
        for s in (-1, 1): cerchio(c, x + s * 120, y + 52 + 4 * math.sin(t * 6), 15, SOLE)
    if A["extra"] == "barba": col(c, pelo); c.move_to(x - 116, y + 20); c.curve_to(x - 110, y + 175, x + 110, y + 175, x + 116, y + 20); c.curve_to(x + 80, y + 45, x + 60, y + 36, x + 6, y + 40); c.curve_to(x - 60, y + 36, x - 80, y + 45, x - 116, y + 20); c.fill()
    # frangia o taglio
    if tg == 0: col(c, pelo); c.move_to(x - 122, y - 10); c.curve_to(x - 150, y - 170, x + 20, y - 200, x + 80, y - 140); c.curve_to(x + 150, y - 130, x + 130, y - 40, x + 121, y - 8); c.curve_to(x + 90, y - 70, x + 20, y - 60, x - 30, y - 82); c.curve_to(x - 70, y - 90, x - 110, y - 60, x - 122, y - 10); c.fill()
    elif tg == 1 or tg == 2: col(c, pelo); c.move_to(x - 124, y); c.curve_to(x - 150, y - 190, x + 150, y - 190, x + 124, y); c.curve_to(x + 112, y - 62, x + 60, y - 74, x, y - 74); c.curve_to(x - 60, y - 74, x - 112, y - 62, x - 124, y); c.fill()
    elif tg == 4:                                            # cresta
        for i in range(7): col(c, pelo); X = x - 62 + i * 20; h = 70 + 46 * math.sin(math.pi * i / 6); c.move_to(X - 20, y - 108); c.line_to(X - 6, y - 112 - h); c.line_to(X + 22, y - 108); c.close_path(); c.fill()
        ovale(c, x, y - 112, 76, 22, pelo)
    elif tg == 3:
        for i in range(11): a = math.pi * (1 + i / 10); cerchio(c, x + 112 * math.cos(a), y - 34 + 100 * math.sin(a), 42, pelo)
    if A["extra"] == "cappello": col(c, A["giacca"]); c.arc(x, y - 76, 118, math.pi, 0); c.close_path(); c.fill(); rett(c, x - 20, y - 92, 190, 24, INK); cerchio(c, x, y - 192, 16, SOLE)
    if A["extra"] == "cuffie":
        col(c, INK); c.set_line_width(20); c.new_path(); c.arc(x, y - 14, 136, math.pi * 1.02, math.pi * 1.98); c.stroke()
        for s in (-1, 1): rett(c, x + s * 128 - 24, y - 34, 48, 92, SOLE)
    if A["extra"] == "fiore":
        for i in range(6): cerchio(c, x + 92 + 24 * math.cos(i * 1.047), y - 104 + 24 * math.sin(i * 1.047), 18, CORALLO)
        cerchio(c, x + 92, y - 104, 15, SOLE)
    ch = .1 if t % 3.1 < .13 else 1
    for s in (-1, 1):
        if A["occhiali"] != "sole": c.save(); c.translate(x + s * 44 + 8, y - 2); c.scale(1, ch); cerchio(c, 0, 0, 24, BIANCO); cerchio(c, 7, 0, 13, INK); c.restore()
        if dn and A["occhiali"] != "sole": col(c, INK); c.set_line_width(6); c.move_to(x + 8 + s * 62, y - 16); c.line_to(x + 8 + s * 78, y - 27); c.stroke()
        col(c, pelo if pelo != "#D9D4CC" else "#8F8A83"); c.set_line_width(10); r = -10 if parla else 0; c.move_to(x + s * 44 - 20, y - 42 + r); c.line_to(x + s * 44 + 28, y - 46 + r + s * 5); c.stroke()
    if A["occhiali"]:
        for s in (-1, 1):
            X, Y = x + s * 47 + 8, y - 2; col(c, INK); c.set_line_width(8)
            if A["occhiali"] == "tondi": c.new_path(); c.arc(X, Y, 37, 0, 7); c.stroke()
            elif A["occhiali"] == "quadri": c.rectangle(X - 37, Y - 28, 74, 56); c.stroke()
            else: rett(c, X - 42, Y - 24, 84, 48, INK); rett(c, X - 30, Y - 16, 22, 8, BIANCO)
        col(c, INK); c.move_to(x - 2, y - 6); c.line_to(x + 18, y - 6); c.stroke()
    col(c, ombra); c.set_line_width(9); c.move_to(x + 10, y + 12); c.line_to(x + 22, y + 34); c.line_to(x + 6, y + 36); c.stroke()
    if A["extra"] == "baffi":
        for s in (-1, 1): col(c, pelo); c.move_to(x + 6, y + 44); c.curve_to(x + 6 + s * 30, y + 34, x + 6 + s * 62, y + 44, x + 6 + s * 74, y + 28); c.curve_to(x + 6 + s * 66, y + 72, x + 6 + s * 20, y + 66, x + 6, y + 54); c.close_path(); c.fill()
    c.save(); c.translate(x + 6, y + 74); c.scale(1, .16 + .75 * bocca); cerchio(c, 0, 0, 33, "#C4364A" if dn else "#7A2B22"); c.restore()


def gente(c, chi, x, y, lato, rot, specchio, sy, tipo):
    """Persone inventate, sempre diverse: da sole o in gruppo."""
    base = stili.oggi.get("seme", 1) * 31 + tipo * 7; t = getattr(c, "tempo", 0) or 0; prima = stili.oggi.get("persona")
    posti = [(-330, -50, .8), (330, -50, .8), (0, 0, 1)] if chi == "gente-gruppo" else [(0, 0, 1)]; q = lato / (780 if chi == "gente-gruppo" else 640)
    try:
        for i, (dx, dy, k) in enumerate(posti):
            stili.oggi["persona"] = stili.umano(base + i, None if chi in ("gente", "gente-gruppo") else chi == "gente-lei")
            c.save(); c.translate(x, y); c.rotate(rot); c.scale((-q if specchio else q) * k, q * sy * k); c.translate(dx / k, (dy + (374 if chi == "gente-gruppo" else 307)) / k - 230); c.rectangle(-230, -420, 460, 650); c.clip(); c.new_path(); c.translate(0, -120); persona(c, 0, 0, 0, False, t + i); c.restore()
    finally:
        if prima is None: stili.oggi.pop("persona", None)
        else: stili.oggi["persona"] = prima


F.disegna_gente = gente


def muso(c, w, bocca, parla, ride, t, k="#5FE0CE"):
    """Faccia luminosa su schermo largo w, centrata in 0,0."""
    q = w / 276; ch = .1 if t % 2.7 < .13 else 1; col(c, k); c.set_line_cap(1); c.set_line_width(15 * q)
    for s in (-1, 1):
        if ride: c.move_to((s * 62 - 30) * q, -26 * q); c.line_to(s * 62 * q, -60 * q); c.line_to((s * 62 + 30) * q, -26 * q); c.stroke()
        else: c.save(); c.translate(s * 62 * q, -42 * q); c.scale(1, ch); rett(c, -21 * q, -32 * q, 42 * q, 64 * q, k); c.restore()
    if ride and not parla: col(c, k); c.set_line_width(13 * q); c.arc(0, 22 * q, 46 * q, .25, math.pi - .25); c.stroke()
    else:
        for i in range(-4, 5): h = (7 + 62 * bocca * abs(math.cos(i * 1.3 + t * 21))) * q; rett(c, (i * 20 - 7) * q, 48 * q - h / 2, 14 * q, h, k)


def robottino(c, x, y, bocca, parla, ride, t):
    """L'IA intervistata: ogni giorno un elettrodomestico diverso con molta autostima."""
    forma = stili.oggi.get("ia", stili.CAST[0])[2]; c.set_line_cap(1); c.set_line_join(1); y -= 12 * abs(math.sin(t * 9)) if parla else 4 * math.sin(t * 2.3); r = .05 * math.sin(t * 8) if ride else .02 * math.sin(t * 2)
    spia = CORALLO if parla or ride else SOLE; G, S1 = "#C9D6E2", "#8FA3B8"
    if forma in ("monitor", "latta", "sfera"):
        col(c, "#3FC1B0"); c.move_to(x - 150, 1190); c.line_to(x - 130, y + 190); c.line_to(x + 130, y + 190); c.line_to(x + 150, 1190); c.close_path(); c.fill(); rett(c, x - 78, y + 235, 156, 96, "#2B9C8E")
        for i in range(3): cerchio(c, x - 46 + i * 46, y + 283, 15, [CORALLO, SOLE, BIANCO][i] if int(t * 4) % 3 == i or parla else "#1F7A6F")
        rett(c, x - 30, y + 130, 60, 70, S1)
    c.save(); c.translate(x, y); c.rotate(r)
    if forma == "monitor":
        col(c, S1); c.set_line_width(12); c.move_to(0, -140); c.curve_to(6, -170, -8, -190, 14 * math.sin(t * 5), -215); c.stroke(); cerchio(c, 14 * math.sin(t * 5), -222, 22, spia)
        for s in (-1, 1): rett(c, s * 172 - 20, -40, 40, 90, S1)
        rett(c, -165, -145, 330, 292, G); rett(c, -165, 122, 330, 25, "#A9BACA"); rett(c, -138, -118, 276, 222, INK); muso(c, 276, bocca, parla, ride, t)
    elif forma == "lavatrice":
        rett(c, -178, -190, 356, 700, BIANCO); rett(c, -178, -190, 356, 84, G)
        for i in range(3): cerchio(c, 60 + i * 42, -148, 14, [CORALLO, SOLE, "#3FC1B0"][i] if int(t * 5) % 3 == i or parla else S1)
        rett(c, -150, -168, 130, 40, S1); cerchio(c, 0, 50, 158, S1); cerchio(c, 0, 50, 134, INK); c.save(); c.translate(0, 50); c.arc(0, 0, 130, 0, 7); c.clip(); c.new_path(); onda(c, 78, 10, t * 5, "#1A93A2", 200, 60); c.restore()
        for i in range(5): cerchio(c, 96 * math.cos(t * 2 + i * 1.3), 60 + 96 * math.sin(t * 2 + i * 1.3), 9 + i * 2, "#7CC7C4", .8)
        c.save(); c.translate(0, 42); muso(c, 208, bocca, parla, ride, t, BIANCO); c.restore()
    elif forma == "tostapane":
        q = 60 * abs(math.sin(t * 6)) if ride else 14 * bocca
        for s in (-1, 1): X = s * 72; col(c, "#C98A4B"); c.arc(X - 28, -170 - q, 34, math.pi, 0); c.arc(X + 28, -170 - q, 34, math.pi, 0); c.line_to(X + 62, 0); c.line_to(X - 62, 0); c.close_path(); c.fill(); rett(c, X - 42, -160 - q, 84, 90, "#F0C98A")
        col(c, CORALLO); c.move_to(-190, 190); c.line_to(-180, -70); c.curve_to(-175, -130, 175, -130, 180, -70); c.line_to(190, 190); c.close_path(); c.fill(); rett(c, -205, 186, 410, 400, "#C93A24"); rett(c, 188, -20 + 50 * bocca, 44, 26, INK); rett(c, -140, -78, 280, 220, INK); c.save(); c.translate(0, 30); muso(c, 262, bocca, parla, ride, t, SOLE); c.restore()
    elif forma == "telefono":
        rett(c, -132, -235, 264, 760, INK); rett(c, -114, -205, 228, 740, "#5B3FA0"); rett(c, -40, -228, 80, 14, S1); rett(c, 72, -194, 34, 16, "#5FE0CE")
        for i in range(8): cerchio(c, -78 + (i % 4) * 52, 175 + (i // 4) * 58, 19, [CORALLO, SOLE, "#3FC1B0", BIANCO][i % 4])
        c.save(); c.translate(0, -30); muso(c, 220, bocca, parla, ride, t, BIANCO); c.restore()
        if ride or parla: q = molla(min(1, (t * 2) % 3)); cerchio(c, 128, -215, 34 * q, CORALLO)
    elif forma == "latta":
        rett(c, -14, -250, 28, 60, S1); cerchio(c, 0, -255, 24, spia); col(c, S1); c.move_to(-120, -140); c.line_to(0, -215); c.line_to(120, -140); c.close_path(); c.fill(); rett(c, -150, -145, 300, 292, "#A9BACA")
        for s in (-1, 1):
            cerchio(c, s * 172, 0, 34, SOLE); cerchio(c, s * 66, -50, 52, BIANCO); cerchio(c, s * 66 + 12 * math.sin(t * 3), -50 + (14 if ride else 0), 24, INK)
            if ride: rett(c, s * 66 - 54, -104, 108, 46, "#A9BACA")
        rett(c, -92, 40, 184, 70, INK)
        for i in range(6): h = 10 + 50 * bocca * abs(math.sin(i * 1.7 + t * 20)); rett(c, -80 + i * 28, 75 - h / 2, 18, h, CORALLO)
    elif forma == "sfera":
        cerchio(c, 0, 0, 172, G); cerchio(c, -60, -70, 40, BIANCO, .7); c.save(); c.scale(1, .82); cerchio(c, 0, 0, 132, INK); c.restore(); q = 1 if not ride else .5; c.save(); c.translate(24 * math.sin(t * 1.7), 0); c.scale(1, q if t % 2.9 > .13 else .08); cerchio(c, 0, 0, 74 + 26 * bocca, CORALLO); cerchio(c, 0, 0, 44, SOLE); cerchio(c, 0, 0, 18, INK); c.restore()
        col(c, SOLE); c.set_line_width(16); c.save(); c.rotate(.25 + .1 * math.sin(t * 2)); c.scale(1, .28); c.new_path(); c.arc(0, 0, 232, .25, math.pi - .25); c.restore(); c.stroke()
    elif forma == "aspirapolvere":
        col(c, "#5B3FA0"); c.set_line_width(44); c.move_to(120, 170); c.curve_to(250, 60, 210, -190, 40 + 20 * math.sin(t * 4), -230); c.stroke(); rett(c, -60 + 20 * math.sin(t * 4), -262, 130, 52, INK)
        ovale(c, 0, 330, 215, 200, "#5B3FA0"); ovale(c, 0, 40, 190, 165, "#7355BC"); rett(c, -190, 190, 380, 26, SOLE); ovale(c, 0, 40, 142, 118, INK); c.save(); c.translate(0, 44); muso(c, 220, bocca, parla, ride, t); c.restore()
    elif forma == "moka":
        col(c, G); c.move_to(-120, 150); c.line_to(-165, -170); c.line_to(165, -170); c.line_to(120, 150); c.close_path(); c.fill(); col(c, S1); c.move_to(-165, -170); c.line_to(-235, -120); c.line_to(-152, -90); c.close_path(); c.fill(); rett(c, -135, 150, 270, 34, INK); col(c, G); c.move_to(-120, 184); c.line_to(120, 184); c.line_to(170, 560); c.line_to(-170, 560); c.close_path(); c.fill()
        c.save(); c.translate(0, -170 - (26 * abs(math.sin(t * 9)) if ride else 12 * bocca)); col(c, S1); c.move_to(-165, 0); c.line_to(0, -58); c.line_to(165, 0); c.close_path(); c.fill(); cerchio(c, 0, -70, 24, CORALLO); c.restore()
        col(c, INK); c.set_line_width(34); c.move_to(150, -110); c.curve_to(275, -120, 270, 60, 205, 90); c.stroke(); rett(c, -112, -118, 224, 200, INK); c.save(); c.translate(0, -16); muso(c, 220, bocca, parla, ride, t, SOLE); c.restore()
        for i in range(3): f = (t * .7 + i / 3) % 1; cerchio(c, -200 + 20 * math.sin(t * 3 + i * 2), -150 - 120 * f, 14 + 16 * f, BIANCO, .8 * (1 - f))
    elif forma == "semaforo":
        rett(c, -26, 190, 52, 400, S1); rett(c, -120, -250, 240, 470, "#46557A"); acceso = 0 if ride else 1 if parla else 2
        for i, (k, spento) in enumerate(((CORALLO, "#5A2A28"), (SOLE, "#5C4A22"), ("#3FC1B0", "#1F4A48"))): col(c, S1); rett(c, -140, -205 + i * 150, 280, 14, S1); cerchio(c, 0, -165 + i * 150, 62, k if i == acceso else spento)
        c.save(); c.translate(0, -165 + acceso * 150); muso(c, 105, bocca, parla, ride, t, INK); c.restore()
    elif forma == "radio":
        col(c, S1); c.set_line_width(12); c.move_to(120, -120); c.line_to(200 + 12 * math.sin(t * 7), -270); c.stroke(); cerchio(c, 200 + 12 * math.sin(t * 7), -275, 18, spia); rett(c, -195, -130, 390, 300, "#C98A4B"); rett(c, -195, -130, 390, 22, "#9A6240"); rett(c, -170, -90, 220, 170, INK); c.save(); c.translate(-60, -2); muso(c, 205, bocca, parla, ride, t, "#5FE0CE"); c.restore()
        q = 1 + .12 * bocca; cerchio(c, 122, -10, 62 * q, INK); cerchio(c, 122, -10, 44 * q, S1); cerchio(c, 122, -10, 18, INK)
        for i in range(4): cerchio(c, -130 + i * 62, 126, 18, [CORALLO, SOLE, BIANCO, "#3FC1B0"][i])
        rett(c, -230, 170, 460, 420, "#7B4A2E")
    elif forma == "microonde":
        rett(c, -215, -150, 430, 330, BIANCO); rett(c, -190, -122, 290, 274, INK); c.save(); c.translate(-45, 12); muso(c, 250, bocca, parla, ride, t, SOLE if not ride else CORALLO); c.restore(); rett(c, 118, -122, 78, 50, "#0D3B2E"); cerchio(c, 138 + int(t * 3) % 3 * 19, -97, 7, "#5FE0CE")
        for i in range(6): cerchio(c, 138 + (i % 2) * 38, -40 + (i // 2) * 46, 14, G)
        rett(c, 120, 112, 74, 34, CORALLO); rett(c, -215, 180, 430, 20, S1); rett(c, -240, 200, 480, 400, "#7CC7C4")
    elif forma == "sveglia":
        z = 14 * math.sin(t * 40) if ride else 0
        for s in (-1, 1): c.save(); c.translate(s * 110 + z, -165); c.rotate(s * .5); col(c, SOLE); c.arc(0, 0, 66, math.pi, 0); c.close_path(); c.fill(); c.restore(); col(c, INK); c.set_line_width(26); c.move_to(s * 95, 140); c.line_to(s * 145, 215); c.stroke()
        rett(c, -10 + z, -225, 20, 50, INK); cerchio(c, z, 0, 180, CORALLO); cerchio(c, z, 0, 148, BIANCO)
        for i in range(12): a = i * math.pi / 6; cerchio(c, z + 126 * math.cos(a), 126 * math.sin(a), 7, INK)
        c.save(); c.translate(z, 8); muso(c, 205, bocca, parla, ride, t, INK); c.restore(); rett(c, -190, 212, 380, 380, "#5B3FA0")
    elif forma == "ventilatore":
        rett(c, -18, 150, 36, 300, S1); cerchio(c, 0, 0, 195, S1); cerchio(c, 0, 0, 178, "#DCEBF5"); v = t * (22 if parla or ride else 7)
        for i in range(4): c.save(); c.rotate(v + i * math.pi / 2); ovale(c, 92, 0, 84, 40, MARE); c.restore()
        cerchio(c, 0, 0, 100, INK); c.save(); c.translate(0, 6); muso(c, 150, bocca, parla, ride, t); c.restore(); ovale(c, 0, 440, 170, 60, S1)
    elif forma == "stampante":
        e = 90 * (.5 + .5 * math.sin(t * 2)) if parla or ride else 30; rett(c, -105, -235, 210, 130, BIANCO); rett(c, -195, -130, 390, 270, G); rett(c, -195, -130, 390, 30, S1); rett(c, -160, -80, 320, 160, INK); c.save(); c.translate(0, 4); muso(c, 230, bocca, parla, ride, t); c.restore(); rett(c, -130, 128, 260, 16, INK); rett(c, -110, 140, 220, 40 + e, BIANCO)
        for i in range(3): rett(c, -85, 152 + i * 24, 130 + 20 * (i % 2), 8, CORALLO if i == 0 else S1) if 40 + e > 30 + i * 24 else None
        rett(c, -240, 230, 480, 380, "#C98A4B")
    elif forma == "lampada":
        luce = parla or ride; col(c, SOLE, .3 if luce else .1); c.move_to(-120, 30); c.line_to(120, 30); c.line_to(260, 480); c.line_to(-260, 480); c.close_path(); c.fill(); rett(c, -14, 30, 28, 330, S1); ovale(c, 0, 380, 130, 44, CORALLO)
        col(c, SOLE if luce else "#E0A458"); c.move_to(-110, -230); c.line_to(110, -230); c.line_to(205, 60); c.line_to(-205, 60); c.close_path(); c.fill(); c.save(); c.translate(0, -60); muso(c, 215, bocca, parla, ride, t, INK); c.restore(); rett(c, -205, 48, 410, 22, CORALLO)
    else:                                                    # frigo
        rett(c, -168, -245, 336, 800, "#7CC7C4"); rett(c, -168, 165, 336, 12, INK); rett(c, 122, -40, 20, 130, BIANCO); rett(c, 122, 200, 20, 120, BIANCO)
        for X, Y, k in ((-110, 225, CORALLO), (-40, 250, SOLE), (20, 215, BIANCO)): c.save(); c.translate(X, Y); c.rotate(.2 * math.sin(X)); rett(c, -24, -24, 48, 48, k); c.restore()
        rett(c, -140, -205, 236, 200, INK); c.save(); c.translate(-22, -106); muso(c, 220, bocca, parla, ride, t, SOLE); c.restore()
        if ride:
            for i in range(4): cerchio(c, -90 + i * 60, -270 - 40 * ((t * 2 + i * .3) % 1), 20, BIANCO, .7)
    c.restore()


def studio(c, S, t):
    chi = next((q for a, b, q in S["turni"] if a <= t < b), None); ultimo = next((q for a, b, q in reversed(S["turni"]) if a <= t), None)
    ride = any(s - .05 <= t < s + .8 for s in S["stacchi"]); f = S.get("bocca"); bocca = float(f[min(len(f) - 1, int(t * FPS))]) if f is not None and len(f) else (.25 + .45 * abs(math.sin(t * 17)) if chi else 0)
    inizio = max([a for a, b, q in S["turni"] if a <= t], default=0); q = molla(min(1, (t - inizio) / .28)); z = 1 + (.10 * q if ultimo else 0); fx = 300 if ultimo == "I" else 790 if ultimo == "U" else 540
    if ride: z += .05 * abs(math.sin(t * 14))
    con_stile(c, t, lambda p: _studio(p, S, t, chi, bocca, ride, z, fx)); pannello(c, "#2A1650" if ultimo != "U" else "#0B4A57")
    return ultimo, ride


def _studio(c, S, t, chi, bocca, ride, z, fx):
    c.translate(fx, 760); c.scale(z, z); c.translate(-fx, -760)
    rett(c, -100, -100, W + 200, 1400, "#4A2C82")
    for i in range(-1, 13): rett(c, i * 96, -100, 48, 1400, "#54359A")
    cerchio(c, 540, 560, 330, "#6A48B4"); cerchio(c, 540, 560, 300, "#7355BC")
    for i in range(16):
        a = i * math.pi / 8; cerchio(c, 540 + 315 * math.cos(a), 560 + 315 * math.sin(a), 13, SOLE if (int(t * (9 if ride else 3)) + i) % 2 else BIANCO)
    qq = S.get("quadri") or []; k = max([i for i, q in enumerate(qq) if t >= q["da"] - .08], default=-1)
    if k >= 0:                                               # lo schermo dello studio mostra quello di cui parlano
        c.save(); c.new_path(); c.arc(540, 560, 296, 0, 7); c.clip(); c.new_path(); c.translate(540, 575); c.scale(.5, .5); c.translate(-540, -690); regia.SFONDI[qq[k]["luogo"]](c, t); c.restore(); nuove = [(s, f) for s, f in qq[k]["figure"] if t >= s - .06]
        if nuove: s, f = nuove[-1]; F.disegna(c, f, 540, 440 + 9 * math.sin(t * 3), 270 * molla((t - s + .06) / .3), .06 * math.sin(t * 2.6), tipo=k)
    risata = .35 + .5 * abs(math.sin(t * 15)); lui = stili.oggi["persona"]                       # alla fine ridono tutti e due
    persona(c, 262, 700, risata if ride else bocca if chi == "I" else 0, ride or chi == "I", t)
    try: stili.oggi["persona"] = S["spalla"]; persona(c, 812, 700, risata if ride else bocca if chi == "U" else 0, ride or chi == "U", t + 1.3)
    finally: stili.oggi["persona"] = lui
    rett(c, -100, 1045, W + 200, 200, "#7B4A2E"); rett(c, -100, 1045, W + 200, 22, "#9A6240")
    for x, s in ((452, -1), (628, 1)): col(c, INK); c.set_line_width(12); c.move_to(x, 1050); c.line_to(x + s * 24, 930); c.stroke(); cerchio(c, x + s * 28, 905, 34, INK); cerchio(c, x + s * 28, 905, 24, "#46557A")


def scena_intervista(c, S, t):
    ultimo, ride = studio(c, S, t); avanzamento(c, S, t); adesivo(c, S["canale"], 60, 190, 44, SOLE, INK, 0)
    q = molla((t - .1) / .35); c.save(); c.translate(968, 206); c.scale(max(.01, q), max(.01, q)); cerchio(c, 6, 7, 62, INK, .35); cerchio(c, 0, 0, 62, CORALLO); posa(c, str(S["numero"]), "t", 82, BIANCO, 0, -62, centro=True); c.restore()
    if ride:
        s = max(x for x in S["stacchi"] if x - .05 <= t)
        for i, (x, y) in enumerate(((150, 470), (930, 400), (540, 330))): posa_emoji(c, "😂", x, y - 60 * (t - s), 170 * molla((t - s - i * .07) / .2), .2 * math.sin(t * 9 + i))
        adesivo(c, S["risata"], 540, 1180, 92, SOLE, INK, .03 * math.sin(t * 12), molla((t - s) / .2), True)
    karaoke(c, S, t, 1410, 124)


def scena_titolo(c, S, t):
    studio(c, S, t); adesivo(c, "PROVA A NON RIDERE", 540, 1180, 96, SOLE, INK, -.03, molla((t + .15) / .3), True); karaoke(c, S, t, 1420, 130)


def robot(a):
    """Un pizzico di effetto robot, senza perdere chiarezza."""
    d = int(.011 * SR); b = a.copy(); b[d:] += .42 * a[:-d]; b[2 * d:] += .2 * a[:-2 * d]
    return (b * (.86 + .14 * np.sign(np.sin(2 * np.pi * 52 * np.arange(len(b)) / SR)))).astype(np.float32) * .8


def stacco():
    """Ba-dum-tss."""
    r = np.random.default_rng(3); n = int(1.1 * SR); out = np.zeros(n, np.float32); x = np.arange(n) / SR
    for t, f, v in ((0, 190, .5), (.13, 140, .6)):
        i = int(t * SR); y = x[:n - i]; out[i:] += (v * (np.sin(2 * np.pi * f * y) * np.exp(-y * 20) + .5 * r.normal(size=len(y)) * np.exp(-y * 38))).astype(np.float32)
    i = int(.3 * SR); y = x[:n - i]; out[i:] += (.3 * np.diff(r.normal(size=len(y) + 1)) * np.exp(-y * 5.5)).astype(np.float32)
    return out


def prepara(S):
    S["gruppi"] = gruppi(S["parole"]); S["impag"] = {}
    S["durata"] = round(S["durata"] * FPS) / FPS
    if S["tipo"] == "intervista" and S["audio"]:          # la bocca segue il volume vero della voce
        n = int(S["durata"] * FPS) + 2; b = np.zeros(n)
        for a, t in S["audio"]:
            for k in range(int(len(a) / SR * FPS)):
                i = int(t * FPS) + k
                if i < n: b[i] = min(1, float(np.sqrt(np.mean(a[int(k * SR / FPS):int((k + 1) * SR / FPS)] ** 2))) * 5.5)
        S["bocca"] = b
    return S


DISEGNA = {"apertura": scena_apertura, "storia": scena_storia, "chiusura": scena_chiusura, "titolo": scena_titolo, "intervista": scena_intervista}
PASS = 6


def fotogramma(c, S, i, n, prima, ultima):
    c.save(); DISEGNA[S["tipo"]](c, S, i / FPS); c.restore(); k = 0
    if not prima and i < PASS: k = 1 - (i + 1) / PASS
    if not ultima and i >= n - PASS: k = (i - (n - PASS) + 1) / PASS
    if k > 0: transizione(c, k, TEMA[S["zona"]]["passaggio"][0])


def transizione(c, k, colore):
    m = stili.oggi.get("transizione", "ombrellone"); q = k ** .8
    if m == "ombrellone": ombrellone(c, 540, 960, 1180 * q, k * 1.6, colore, BIANCO, False)
    elif m == "cerchio":
        for r, x in ((1180, colore), (930, BIANCO), (680, colore)): cerchio(c, 540, 960, min(r, 1180 * q) if r < 1180 else 1180 * q, x)
        if k >= 1: cerchio(c, 540, 960, 420, BIANCO)
    elif m == "strisce":
        for i in range(8): h = 240 * min(1, q * 1.3); rett(c, 0, i * 240 + 120 - h / 2, W, h + 1, colore if i % 2 else SOLE)
    elif m == "mattoncini":
        for i in range(6):
            for j in range(11):
                if ((i * 7 + j * 13) % 17) / 17 < k * 1.05: rett(c, i * 180, j * 180, 181, 181, [colore, SOLE, BIANCO][(i + j) % 3])
    elif m == "sipario":
        for i in range(6): w = 90 * q; rett(c, i * w, 0, w + 1, H, colore if i % 2 else INK); rett(c, W - (i + 1) * w, 0, w + 1, H, colore if i % 2 else INK)
    elif m == "diagonale":
        for x, z in ((SOLE, 0), (colore, .12)):
            p = max(0, q * 1.12 - z) * (W + 900); col(c, x); c.move_to(-900, H); c.line_to(-900 + p, H); c.line_to(p, 0); c.line_to(-900, 0); c.close_path(); c.fill()
    else:
        for r, x in ((3000 * q, colore), (2000 * q, SOLE)):
            col(c, x); c.new_path()
            for i in range(10): a = i * math.pi / 5 + k; s = r if i % 2 == 0 else r * .5; c.line_to(540 + s * math.cos(a), 960 + s * math.sin(a))
            c.close_path(); c.fill()


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


NASCOSTO = {"creationflags": 0x08000000} if sys.platform == "win32" else {}


def leggi_audio(p):
    """Audio della voce senza silenzi ai bordi, e secondi tolti all'inizio."""
    r = subprocess.run([ffmpeg(), "-v", "error", "-i", str(p), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, check=True, **NASCOSTO)
    a = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768; forte = np.flatnonzero(np.abs(a) > .012)
    if not len(forte): raise RuntimeError("audio vuoto")
    i = max(0, forte[0] - 1000)
    return a[i:forte[-1] + 2500], i / SR


def musica(dur):
    """Base dance originale generata al volo: nessun problema di diritti."""
    n = int(dur * SR); out = np.zeros(n + SR * 3, np.float32); stile = stili.oggi.get("ritmo", "dance"); bt = {"dance": .5, "funk": .56, "lofi": .68, "ska": .42}[stile]; rng = np.random.default_rng(7); hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def metti(a, t, v=1):
        i = int(t * SR); a = a[:max(0, len(out) - i)]; out[i:i + len(a)] += v * a

    def nota(m, d, dec, armoniche):
        x = np.arange(int(d * SR)) / SR; f = hz(m)
        o = sum(np.sin(2 * np.pi * f * h * x) / h ** 1.15 for h in range(1, armoniche + 1))
        return (o * np.exp(-x * dec) * np.minimum(1, x / .005)).astype(np.float32)
    x = np.arange(int(.25 * SR)) / SR; cassa = (np.sin(2 * np.pi * (47 * x + 9 * (1 - np.exp(-x * 34)))) * np.exp(-x * 13)).astype(np.float32)
    x = np.arange(int(.16 * SR)) / SR; r = np.diff(rng.normal(size=len(x) + 1)); clap = (.3 * r * (np.exp(-x * 30) + .6 * np.exp(-np.abs(x - .018) * 160))).astype(np.float32)
    x = np.arange(int(.06 * SR)) / SR; hat = (.12 * np.diff(rng.normal(size=len(x) + 1)) * np.exp(-x * 70)).astype(np.float32)
    accordi = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 52, 55, 59), (55, 59, 62, 64)]; riff = (3, 2, 1, 2, 3, 1, 2, 0)
    accordi = {"dance": accordi, "funk": [(50, 53, 57, 60), (55, 59, 62, 65), (50, 53, 57, 60), (57, 61, 64, 67)], "lofi": [(53, 57, 60, 64), (52, 55, 59, 62), (50, 53, 57, 60), (48, 52, 55, 59)], "ska": [(48, 52, 55, 60), (53, 57, 60, 65), (55, 59, 62, 67), (48, 52, 55, 60)]}[stile]
    for b in range(int(dur / bt) + 1):
        acc = accordi[(b // 4) % 4]; t = b * bt; metti(hat, t + bt * (.62 if stile == "lofi" else .5))
        if stile in ("dance", "ska") or b % 4 in (0, 2): metti(cassa, t, .85)
        if stile == "funk" and b % 4 == 2: metti(cassa, t + bt * .75, .6)
        if stile == "ska":
            for m in acc: metti(nota(m + 12, .12, 16, 5), t + bt / 2, .12)
        if b % 2: metti(clap, t)
        for k, v in ((.25, .22), (.5, .3), (.75, .24)): metti(nota(acc[0] - 24, .2, 7, 4), t + k * bt, v)
        for k in range(2): metti(nota(acc[riff[(b * 2 + k) % 8]] + 12, .4, 8, 5), t + k * bt / 2 + (.03 if k else 0), .11)
        if b % 4 == 0 or b % 4 == 2:
            for m in acc: metti(nota(m, .5, 6, 3), t + bt / 2, .06)
    return out[:n]


def fruscio():
    n = int(.6 * SR); x = np.linspace(0, 1, n); r = np.random.default_rng(1).normal(size=n)
    r = np.convolve(r, np.ones(9) / 9, "same")
    return (.35 * r * np.sin(np.pi * x) ** 3).astype(np.float32)


def mixa(scene, con_musica, percorso):
    tot = sum(S["durata"] for S in scene); n = int(tot * SR)
    voce, eff, t = np.zeros(n + SR * 2, np.float32), np.zeros(n + SR * 2, np.float32), 0
    for k, S in enumerate(scene):
        for a, quando in S["audio"]:
            i = int((t + quando) * SR); a = a[:len(voce) - i]; voce[i:i + len(a)] += a
        for quando in S.get("stacchi", []):
            i = int((t + quando) * SR); f = stacco()[:len(eff) - i]; eff[i:i + len(f)] += 1.1 * f
        if k:
            i = int((t - .3) * SR); f = fruscio(); eff[i:i + len(f)] += f
        t += S["durata"]
    voce, eff = voce[:n], eff[:n]
    if np.abs(voce).max() > 0: voce *= .85 / np.abs(voce).max()
    mix = voce + eff * .5
    if con_musica:
        m = musica(tot); passo = SR // 20
        liv = np.array([np.abs(voce[i:i + passo]).max() for i in range(0, n, passo)])
        liv = np.convolve(liv > .03, np.ones(9) / 9, "same")            # la musica si abbassa sotto la voce
        g = np.interp(np.arange(n), np.arange(len(liv)) * passo, .5 - .3 * liv)
        coda = np.minimum(1, (n - np.arange(n)) / (SR * 1.2))
        q = 0
        for S in scene:                          # nella parte seria la musica resta appena in sottofondo
            i, q = int(q * SR), q + S["durata"]
            if S.get("serio"): g[i:int(q * SR)] *= .3
            if S["tipo"] == "intervista": g[i:int(q * SR)] *= .4
        mix = mix + m * g * coda * .55
    rms = float(np.sqrt(np.mean(mix ** 2))) or 1
    mix = .93 * np.tanh(mix * min(4, .15 / max(rms, 1e-4)))   # volume simile agli altri video social
    with wave.open(str(percorso), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype("<i2").tobytes())


def crea(scene, uscita, tmp, con_musica=True, avanza=lambda q: None):
    scene = [prepara(S) for S in scene]
    wav, parz = Path(tmp) / "audio.wav", Path(tmp) / "video.mp4"
    mixa(scene, con_musica, wav)
    p = subprocess.Popen([ffmpeg(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "3500k", "-bufsize", "7000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", str(parz)], stdin=subprocess.PIPE, **NASCOSTO)
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = stili.Penna(sup); tot = sum(round(S["durata"] * FPS) for S in scene); fatti = 0
    for k, S in enumerate(scene):
        n = round(S["durata"] * FPS)
        for i in range(n):
            fotogramma(c, S, i, n, k == 0, k == len(scene) - 1); sup.flush(); p.stdin.write(sup.get_data()); fatti += 1
            if fatti % 90 == 0: avanza(fatti / tot)
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg non ha completato il video")
    os.replace(parz, uscita)


def anteprima(S, t, percorso):
    prepara(S); sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = stili.Penna(sup)
    DISEGNA[S["tipo"]](c, S, t); sup.write_to_png(str(percorso))
