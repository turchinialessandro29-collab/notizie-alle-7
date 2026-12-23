"""Monta il video verticale 1080x1920: scene, testi, voce e musica."""
import math, os, subprocess, sys, wave
from pathlib import Path
import cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
from disegni import *

TEMA = {"rimini": dict(ombrelloni=(CORALLO, MARE, SOLE), grande=(SOLE, BIANCO), passaggio=(CORALLO, BIANCO), forte=CORALLO, fine=(CORALLO, SOLE)),
        "italia": dict(ombrelloni=(TRICOLORE[0], INK, TRICOLORE[1]), grande=(TRICOLORE[0], BIANCO), passaggio=(TRICOLORE[0], TRICOLORE[1]), forte=TRICOLORE[1], fine=(TRICOLORE[0], TRICOLORE[1]))}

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


def testata(c, S, t, chiaro=BIANCO):
    n = S["quante"]
    for i in range(n):                       # barra di avanzamento a tacche
        w = (936 - 12 * (n - 1)) / n; x = 72 + i * (w + 12)
        rett(c, x, 118, w, 9, INK, .3)
        q = 1 if i < S["indice"] else min(1, t / S["durata"]) if i == S["indice"] else 0
        rett(c, x, 118, w * q, 9, chiaro)
    d = 40; w = scritta(S["canale"], "t", d, INK)[1]
    rett(c, 72, 146, w + 36, 66, SOLE); posa(c, S["canale"], "t", d, INK, 90, 148)


def scena_notizia(c, S, t):
    s = S["storia"]; bg = PANNELLO[S["disegno"]]
    (SCENE[S["disegno"]](c, t, s.triste) if S["disegno"] == "cronaca" else SCENE[S["disegno"]](c, t))
    rett(c, 0, ORIZ, W, H - ORIZ, bg)
    testata(c, S, t)
    w = scritta(s.etichetta, "b", 38, INK)[1]; e = molla((t - .1) / .4)
    c.save(); c.translate(SX, ORIZ); c.scale(max(.01, e), 1); c.translate(-SX, -ORIZ)
    rett(c, SX, ORIZ - 32, w + 44, 64, BIANCO); posa(c, s.etichetta, "b", 38, INK, SX + 22, ORIZ - 24); c.restore()
    righe, d = S["righe"]; tot = sum(map(len, righe)); y, fatti = ORIZ + 52, 0
    for r in righe:                          # il titolo compare parola per parola, a tempo con la voce
        x = SX
        for p in r.split():
            q = (t - .3 - fatti / tot * S["voce_titolo"] * .92) / .22
            if q > 0:
                posa(c, p, "t", d, SOLE if any(z.isdigit() for z in p) else BIANCO, x, y, min(1, q * 2), .7 + .3 * molla(q))
            x += font("t", d).getlength(p + " "); fatti += len(p) + 1
        y += d * 1.2
    if s.testo:
        q = (t - S["inizio_testo"]) / .35; righe, d = S["righe2"]; y += 26
        if q > 0:
            for i, r in enumerate(righe):
                posa(c, r, "m", d, BIANCO, SX, y + i * d * 1.27 + 24 * (1 - min(1, q)) ** 2, q)
    q = (t - .9) / .4
    if q > 0:                                # quante testate riportano il fatto
        y = 1492; testo = f"{s.conferme} TESTATE LO RIPORTANO" if s.conferme > 1 else "UNA SOLA TESTATA, FINORA"
        c.push_group(); w = scritta(testo, "b", 34, INK)[1]
        rett(c, SX, y, w + 36, 56, SOLE if s.conferme > 1 else SABBIA); posa(c, testo, "b", 34, INK, SX + 18, y + 6)
        posa(c, "Fonti: " + ", ".join(s.fonti), "m", 34, BIANCO, SX, y + 66)
        c.pop_group_to_source(); c.paint_with_alpha(min(1, q))


def scena_apertura(c, S, t):
    T = TEMA[S["zona"]]; mare(c, t, T["ombrelloni"]); rett(c, 0, ORIZ, W, H - ORIZ, SABBIA)
    c.save(); c.rectangle(0, ORIZ, W, H - ORIZ); c.clip()
    ombrellone(c, 930, 1660, 330 * molla(t / .5), t * .12, *T["grande"]); c.restore()
    for i, (r, d) in enumerate(S["righe"]):
        q = (t - .08 - i * .16) / .3
        posa(c, r, "t", d, INK if i else T["forte"], SX, ORIZ + 26 + i * 208, min(1, max(0, q * 2)), .6 + .4 * molla(q) if q > 0 else .6)
    q = min(1, max(0, (t - .6) / .3))
    posa(c, S["data"], "b", 52, INK, SX, ORIZ + 474, q); posa(c, S["sotto"], "m", 42, INK, SX, ORIZ + 548, q)


def scena_chiusura(c, S, t):
    T = TEMA[S["zona"]]; rett(c, 0, 0, W, H, T["fine"][0]); ombrellone(c, 540, 520, 330 * molla(t / .5), t * .2, T["fine"][1], BIANCO)
    for i, r in enumerate(("E TU,", "COSA NE PENSI?")):
        q = (t - .15 - i * .2) / .3
        posa(c, r, "t", 150, BIANCO, 540, 900 + i * 180, min(1, max(0, q * 2)), .6 + .4 * molla(q) if q > 0 else .6, True)
    q = (t - .7) / .3
    posa(c, "Scrivilo nei commenti", "b", 50, INK if S["zona"] == "rimini" else SOLE, 540, 1312, q, centro=True)
    if S["profilo"]:
        posa(c, S["profilo"], "b", 50, BIANCO, 540, 1388, q, centro=True)
    posa(c, "Fonti: " + ", ".join(S["fonti"]), "m", 32, BIANCO, 540, 1470, q, centro=True)


def prepara(S):
    if S["tipo"] == "notizia":
        s = S["storia"]
        S["righe"] = adatta(s.titolo.upper(), "t", LARG, 345 if s.testo else 540, 104, 50, 1.2)
        S["righe2"] = adatta(s.testo, "m", LARG, 175, 42, 32, 1.27) if s.testo else ([], 0)
    S["durata"] = round(S["durata"] * FPS) / FPS
    return S


DISEGNA = {"apertura": scena_apertura, "notizia": scena_notizia, "chiusura": scena_chiusura}


def fotogramma(c, S, i, n, prima, ultima):
    t = i / FPS
    c.save(); DISEGNA[S["tipo"]](c, S, t); c.restore()
    k = 0                                    # transizione: un ombrellone si apre e copre lo schermo
    if not prima and i < PASS: k = 1 - (i + 1) / PASS
    if not ultima and i >= n - PASS: k = (i - (n - PASS) + 1) / PASS
    if k > 0:
        ombrellone(c, 540, 960, 1180 * k ** .8, k * 1.3, TEMA[S["zona"]]["passaggio"][0], BIANCO, False)


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


NASCOSTO = {"creationflags": 0x08000000} if sys.platform == "win32" else {}


def leggi_audio(p):
    r = subprocess.run([ffmpeg(), "-v", "error", "-i", str(p), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, check=True, **NASCOSTO)
    a = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
    forte = np.flatnonzero(np.abs(a) > .012)
    return a[max(0, forte[0] - 1500):forte[-1] + 3000] if len(forte) else a


def musica(dur):
    """Base originale generata al volo: nessun problema di diritti."""
    n = int(dur * SR); out = np.zeros(n + SR * 3, np.float32); bt = 60 / 112; rng = np.random.default_rng(7)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def nota(m, d, v, morbida):
        x = np.arange(int(d * SR)) / SR; f = hz(m)
        o = np.sin(2 * np.pi * f * x + 1.4 * np.exp(-x * 9) * np.sin(4 * np.pi * f * x))
        return (v * o * np.exp(-x * (2.2 if morbida else 6)) * np.minimum(1, x / .004)).astype(np.float32)

    def metti(a, t):
        i = int(t * SR); a = a[:max(0, len(out) - i)]; out[i:i + len(a)] += a
    x = np.arange(int(.22 * SR)) / SR
    cassa = (.75 * np.sin(2 * np.pi * (48 * x + 7 * (1 - np.exp(-x * 32)))) * np.exp(-x * 15)).astype(np.float32)
    x = np.arange(int(.05 * SR)) / SR
    piatto = (.11 * np.diff(rng.normal(size=len(x) + 1)) * np.exp(-x * 85)).astype(np.float32)
    accordi = [(53, 57, 60, 64), (55, 59, 62, 64), (52, 55, 59, 62), (57, 60, 64, 67)]
    for b in range(int(dur / bt) + 1):
        acc = accordi[(b // 4) % 4]; t = b * bt
        metti(cassa, t); metti(piatto, t + bt / 2)
        if b % 2 == 0: metti(nota(acc[0] - 12, .5, .3, True), t)
        metti(nota(acc[0] - 12, .3, .2, False), t + bt / 2)
        for k in range(2):
            metti(nota(acc[(b * 2 + k * 3) % 4] + 12, .6, .16, False), t + k * bt / 2)
        if b % 4 in (0, 3):
            for m in acc: metti(nota(m, .8, .09, True), t + (bt / 2 if b % 4 == 3 else 0))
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
        g = np.interp(np.arange(n), np.arange(len(liv)) * passo, .5 - .33 * liv)
        coda = np.minimum(1, (n - np.arange(n)) / (SR * 1.2))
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
