"""Monta il video verticale 1080x1920: scene, testi, voce e musica."""
import math, os, subprocess, sys, wave
from pathlib import Path
import cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
from disegni import *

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


def font(k, d):
    return _c.setdefault((k, d), ImageFont.truetype(str(QUI / "font" / FT[k]), d))


def scritta(testo, k, d, colore):
    """Testo come superficie cairo, con le sue misure (in cache)."""
    key = (testo, k, d, colore)
    if key not in _c:
        f = font(k, d); w = math.ceil(f.getlength(testo)) + 8; asc, desc = f.getmetrics(); h = asc + desc
        im = Image.new("L", (w, h)); ImageDraw.Draw(im).text((4, 0), testo, 255, font=f)
        a = np.asarray(im, np.float32)[..., None] / 255
        r, g, b = rgb(colore); px = (np.concatenate([a * b, a * g, a * r, a], 2) * 255).astype(np.uint8)
        px = np.ascontiguousarray(px)
        _c[key] = (cairo.ImageSurface.create_for_data(px, cairo.FORMAT_ARGB32, w, h, w * 4), w - 8, h, px)
    return _c[key]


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
    _, w, h, _ = scritta(testo, "t", d, inchiostro); L = w + d * .7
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
    righe, d = S["impag"][n]; e = molla((t - g[0][1] + .04) / .16); alt = d * 1.3; y0 = cy - alt * len(righe) / 2
    c.save(); c.translate(540, cy); c.scale(.8 + .2 * e, .8 + .2 * e); c.translate(-540, -cy)
    for k, (r, tot) in enumerate(righe):
        for i, x, w in r:
            X, Y = 540 - tot / 2 + x, y0 + k * alt; attiva = g[i][1] <= t + .02 and (i + 1 == len(g) or t + .02 < g[i + 1][1])
            if attiva: rett(c, X - d * .1, Y + d * .14, w + d * .2, d * 1.2, "#5FE0CE" if len(g[i]) > 2 and g[i][2] == "U" else SOLE)
            elif "ombra" in S: posa(c, testi[i], "t", d, INK, X + 6, Y + 7, .8)
            posa(c, testi[i], "t", d, INK if attiva else BIANCO, X, Y)
    c.restore()


def camera(c, S, t, disegno, base=1.33):
    """Illustrazione a tutto campo con zoom a scatto a ogni nuova frase."""
    ultimo = max([f for f in S["frasi"] if f <= t], default=0); k = sum(f <= t for f in S["frasi"])
    z = base * (1 + .012 * t) if S.get("serio") else base * (1 + .012 * t + .10 * math.exp(-(t - ultimo) * 7)) + (.09 if k % 2 == 0 else 0)
    c.save(); c.rectangle(0, 0, W, 1185); c.clip(); c.translate(540, 1180); c.scale(z, z); c.translate(-540, -ORIZ - 6); SCENE[disegno](c, t + S.get("sfasa", 0)); c.restore()
    if z * ORIZ < 1180: rett(c, 0, 0, W, 1, INK)


def scena_apertura(c, S, t):
    n = int(t / .55) % len(S["disegni"]); camera(c, dict(frasi=[int(t / .55) * .55]), t, S["disegni"][n]); rett(c, 0, 1180, W, H - 1180, PANNELLO[S["disegni"][n]])
    adesivo(c, S["canale"], 540, 1180, 92, SOLE, INK, -.035, molla((t + .12) / .3), True); karaoke(c, S, t, 1430, 130)


def scena_storia(c, S, t):
    camera(c, S, t, S["disegno"]); rett(c, 0, 1180, W, H - 1180, PANNELLO[S["disegno"]])
    if S["emoji"]:
        R = Random(S["numero"])
        for i in range(9):                    # pioggia di emoji all'inizio
            f = (t - .06 * i) / 1.25
            if 0 < f < 1: posa_emoji(c, S["emoji"], R.randint(80, 1000), 1180 - 1250 * f + 420 * f * f, 130, (R.random() - .5) * 2 + t, 1 - f ** 4)
        q = molla((t - 1.0) / .35)
        posa_emoji(c, S["emoji"], 880, 1120 + 10 * math.sin(t * 5), 250 * q, .14 * math.sin(t * 3))
    adesivo(c, S["tag"], 60, 1180, 66, BIANCO, INK, -.03, molla((t - .05) / .3)); adesivo(c, S["canale"], 60, 190, 40, SOLE, INK, 0)
    q = molla((t - .1) / .35); c.save(); c.translate(968, 206); c.scale(max(.01, q), max(.01, q)); cerchio(c, 6, 7, 62, INK, .35); cerchio(c, 0, 0, 62, CORALLO)
    posa(c, str(S["numero"]), "t", 82, BIANCO, 0, -62, centro=True); c.restore()
    karaoke(c, S, t, 1418)


def scena_chiusura(c, S, t):
    T = TEMA[S["zona"]]; rett(c, 0, 0, W, H, T["fine"][0]); ombrellone(c, 540, 520, (290 + 16 * math.exp(-(t % .5) * 8)) * molla(t / .4), t * .5, T["fine"][1], BIANCO)
    for i, e in enumerate(S["emojis"]): posa_emoji(c, e, 540 + 385 * math.cos(t * .9 + i * 2.1), 520 + 360 * math.sin(t * .9 + i * 2.1), 190 * molla((t - .2 - i * .12) / .35), .2 * math.sin(t * 4 + i))
    karaoke(c, S, t, 1200, 132); q = molla((t - 1) / .3); adesivo(c, S["profilo"] or "SCRIVILO NEI COMMENTI", 540, 1455, 62, BIANCO, INK, .03 * math.sin(t * 6), q, True)


def persona(c, x, y, bocca, parla, t):
    """L'intervistatore: giacca corallo, cartoncino e microfono."""
    c.set_line_cap(1); c.set_line_join(1); b = 7 * abs(math.sin(t * 9)) if parla else 2 * math.sin(t * 2); y -= b
    col(c, CORALLO); c.move_to(x - 175, 1190); c.curve_to(x - 170, y + 175, x - 90, y + 160, x, y + 155); c.curve_to(x + 90, y + 160, x + 170, y + 175, x + 175, 1190); c.close_path(); c.fill()
    col(c, BIANCO); c.move_to(x - 48, y + 158); c.line_to(x + 48, y + 158); c.line_to(x, y + 290); c.close_path(); c.fill()
    col(c, INK); c.move_to(x - 13, y + 172); c.line_to(x + 13, y + 172); c.line_to(x + 20, y + 270); c.line_to(x, y + 292); c.line_to(x - 20, y + 270); c.close_path(); c.fill()
    rett(c, x - 36, y + 90, 72, 80, "#C97F55"); c.save(); c.translate(x, y); c.scale(1, 1.12); cerchio(c, 0, 0, 118, "#DE9A6C"); c.restore()
    for s in (-1, 1): cerchio(c, x + s * 116, y + 10, 24, "#DE9A6C")
    col(c, "#4A2F24"); c.move_to(x - 122, y - 10); c.curve_to(x - 150, y - 170, x + 20, y - 200, x + 80, y - 140); c.curve_to(x + 150, y - 130, x + 130, y - 40, x + 121, y - 8); c.curve_to(x + 90, y - 70, x + 20, y - 60, x - 30, y - 82); c.curve_to(x - 70, y - 90, x - 110, y - 60, x - 122, y - 10); c.fill()
    ch = .1 if t % 3.1 < .13 else 1
    for s in (-1, 1):
        c.save(); c.translate(x + s * 44 + 8, y - 2); c.scale(1, ch); cerchio(c, 0, 0, 24, BIANCO); cerchio(c, 7, 0, 13, INK); c.restore()
        col(c, "#4A2F24"); c.set_line_width(10); r = -10 if parla else 0; c.move_to(x + s * 44 - 20, y - 42 + r); c.line_to(x + s * 44 + 28, y - 46 + r + s * 5); c.stroke()
    col(c, "#C97F55"); c.set_line_width(9); c.move_to(x + 10, y + 10); c.line_to(x + 22, y + 34); c.line_to(x + 6, y + 36); c.stroke()
    col(c, "#7A2B22"); c.save(); c.translate(x + 6, y + 68); c.scale(1, .16 + .8 * bocca); cerchio(c, 0, 0, 34, "#7A2B22"); c.restore()


def robottino(c, x, y, bocca, parla, ride, t):
    """Ugo: un computer di fascia media con molta autostima."""
    c.set_line_cap(1); c.set_line_join(1); y -= 12 * abs(math.sin(t * 9)) if parla else 4 * math.sin(t * 2.3); r = .05 * math.sin(t * 8) if ride else .02 * math.sin(t * 2)
    col(c, "#3FC1B0"); c.move_to(x - 150, 1190); c.line_to(x - 130, y + 190); c.line_to(x + 130, y + 190); c.line_to(x + 150, 1190); c.close_path(); c.fill()
    rett(c, x - 78, y + 235, 156, 96, "#2B9C8E")
    for i in range(3): cerchio(c, x - 46 + i * 46, y + 283, 15, [CORALLO, SOLE, BIANCO][i] if int(t * 4) % 3 == i or parla else "#1F7A6F")
    rett(c, x - 30, y + 140, 60, 60, "#8FA3B8"); c.save(); c.translate(x, y); c.rotate(r)
    col(c, "#8FA3B8"); c.set_line_width(12); c.move_to(0, -140); c.curve_to(6, -170, -8, -190, 14 * math.sin(t * 5), -215); c.stroke(); cerchio(c, 14 * math.sin(t * 5), -222, 22, CORALLO if parla or ride else SOLE)
    for s in (-1, 1): rett(c, s * 172 - 20, -40, 40, 90, "#8FA3B8")
    rett(c, -165, -145, 330, 292, "#C9D6E2"); rett(c, -165, 122, 330, 25, "#A9BACA"); rett(c, -138, -118, 276, 222, INK)
    k = "#5FE0CE"; ch = .1 if t % 2.7 < .13 else 1; col(c, k); c.set_line_width(15)
    for s in (-1, 1):
        if ride: c.move_to(s * 62 - 30, -26); c.line_to(s * 62, -60); c.line_to(s * 62 + 30, -26); c.stroke()
        else: c.save(); c.translate(s * 62, -42); c.scale(1, ch); rett(c, -21, -32, 42, 64, k); c.restore()
    if ride and not parla: col(c, k); c.set_line_width(13); c.arc(0, 22, 46, .25, math.pi - .25); c.stroke()
    else:
        for i in range(-4, 5): h = 7 + 62 * bocca * abs(math.cos(i * 1.3 + t * 21)); rett(c, i * 20 - 7, 48 - h / 2, 14, h, k)
    c.restore()


def studio(c, S, t):
    chi = next((q for a, b, q in S["turni"] if a <= t < b), None); ultimo = next((q for a, b, q in reversed(S["turni"]) if a <= t), None)
    ride = any(s - .05 <= t < s + .8 for s in S["stacchi"]); f = S.get("bocca"); bocca = float(f[min(len(f) - 1, int(t * FPS))]) if f is not None and len(f) else (.25 + .45 * abs(math.sin(t * 17)) if chi else 0)
    inizio = max([a for a, b, q in S["turni"] if a <= t], default=0); q = molla(min(1, (t - inizio) / .28)); z = 1 + (.10 * q if ultimo else 0); fx = 300 if ultimo == "I" else 790 if ultimo == "U" else 540
    if ride: z += .05 * abs(math.sin(t * 14))
    c.save(); c.rectangle(0, 0, W, 1185); c.clip(); c.translate(fx, 760); c.scale(z, z); c.translate(-fx, -760)
    rett(c, -100, -100, W + 200, 1400, "#4A2C82")
    for i in range(-1, 13): rett(c, i * 96, -100, 48, 1400, "#54359A")
    cerchio(c, 540, 560, 330, "#6A48B4"); cerchio(c, 540, 560, 300, "#7355BC")
    for i in range(16):
        a = i * math.pi / 8; cerchio(c, 540 + 315 * math.cos(a), 560 + 315 * math.sin(a), 13, SOLE if (int(t * (9 if ride else 3)) + i) % 2 else BIANCO)
    persona(c, 262, 700, bocca if chi == "I" else 0, chi == "I", t); robottino(c, 806, 690, bocca if chi == "U" else 0, chi == "U", ride, t)
    rett(c, -100, 1045, W + 200, 200, "#7B4A2E"); rett(c, -100, 1045, W + 200, 22, "#9A6240")
    for x, s in ((452, -1), (628, 1)): col(c, INK); c.set_line_width(12); c.move_to(x, 1050); c.line_to(x + s * 24, 930); c.stroke(); cerchio(c, x + s * 28, 905, 34, INK); cerchio(c, x + s * 28, 905, 24, "#46557A")
    c.restore(); rett(c, 0, 1180, W, H - 1180, "#2A1650" if ultimo != "U" else "#0B4A57")
    return ultimo, ride


def scena_intervista(c, S, t):
    ultimo, ride = studio(c, S, t); adesivo(c, S["canale"], 60, 190, 44, SOLE, INK, 0)
    if ultimo: adesivo(c, "UGO, IA" if ultimo == "U" else "INTERVISTATORE", 540, 1180, 54, "#5FE0CE" if ultimo == "U" else BIANCO, INK, -.02, 1, True)
    if ride:
        s = max(x for x in S["stacchi"] if x - .05 <= t)
        for i, (x, y) in enumerate(((150, 470), (930, 400), (540, 330))): posa_emoji(c, "😂", x, y - 60 * (t - s), 170 * molla((t - s - i * .07) / .2), .2 * math.sin(t * 9 + i))
    karaoke(c, S, t, 1410, 124)


def scena_titolo(c, S, t):
    studio(c, S, t); adesivo(c, "INTERVISTA A UN'IA", 540, 1180, 96, SOLE, INK, -.03, molla((t + .15) / .3), True); karaoke(c, S, t, 1420, 130)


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
    if k > 0: ombrellone(c, 540, 960, 1180 * k ** .8, k * 1.6, TEMA[S["zona"]]["passaggio"][0], BIANCO, False)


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
    n = int(dur * SR); out = np.zeros(n + SR * 3, np.float32); bt = .5; rng = np.random.default_rng(7); hz = lambda m: 440 * 2 ** ((m - 69) / 12)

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
    for b in range(int(dur / bt) + 1):
        acc = accordi[(b // 4) % 4]; t = b * bt; metti(cassa, t, .85); metti(hat, t + bt / 2)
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
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", str(parz)], stdin=subprocess.PIPE, **NASCOSTO)
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sup); tot = sum(round(S["durata"] * FPS) for S in scene); fatti = 0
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
    prepara(S); sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sup)
    DISEGNA[S["tipo"]](c, S, t); sup.write_to_png(str(percorso))
