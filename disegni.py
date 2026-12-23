"""Illustrazioni animate di Rimini, tutte disegnate dal programma (nessuna foto dei giornali)."""
import math
import stili
from random import Random

INK, MARE, SABBIA, CORALLO, SOLE, BIANCO = "#14233F", "#12808F", "#F4DDB0", "#F0523A", "#FFC02E", "#FFF9EC"
PANNELLO = {"mare": MARE, "eventi": "#7A2348", "cronaca": INK, "citta": "#0F6A78", "sport": "#1E7A4C", "strada": "#33405C", "meteo": "#2C5C8F",
            "calcio": "#1E7A4C", "politica": "#0F6A78", "economia": "#8A3B12", "mondo": "#1D3B73", "spettacolo": "#7A2348"}
TRICOLORE = ("#1E8A56", "#D93A2F")
W, H, ORIZ = 1080, 1920, 880


def rgb(h):
    return stili.tinta(h)


def col(c, h, a=1):
    c.colore(*rgb(h), a) if hasattr(c, "colore") else c.set_source_rgba(*rgb(h), a)


def rett(c, x, y, w, h, colore, a=1):
    col(c, colore, a); c.rectangle(x, y, w, h); c.fill()


def cerchio(c, x, y, r, colore, a=1):
    col(c, colore, a); c.arc(x, y, max(0, r), 0, 7); c.fill()


def ombrellone(c, x, y, r, rot, c1=CORALLO, c2=BIANCO, ombra=True):
    if r <= 0:
        return
    if ombra:
        cerchio(c, x + r * .16, y + r * .2, r * .97, INK, .18)
    n = 12
    for i in range(n):
        a, b = rot + i * 2 * math.pi / n, rot + (i + 1) * 2 * math.pi / n
        col(c, c1 if i % 2 else c2)
        c.move_to(x, y); c.line_to(x + r * math.cos(a), y + r * math.sin(a))
        m = (a + b) / 2
        c.curve_to(x + r * .97 * math.cos(m - .08), y + r * .97 * math.sin(m - .08), x + r * .97 * math.cos(m + .08),
                   y + r * .97 * math.sin(m + .08), x + r * math.cos(b), y + r * math.sin(b))
        c.close_path(); c.fill()
    cerchio(c, x, y, r * .09, INK)


def onda(c, y, amp, fase, colore, fino, passo=150, a=1):
    col(c, colore, a); c.move_to(-10, fino)
    for x in range(-10, W + 21, 15):
        c.line_to(x, y + amp * math.sin(x / passo * 2 + fase) + amp * .4 * math.sin(x / passo * 3.7 - fase))
    c.line_to(W + 20, fino); c.close_path(); c.fill()


def mare(c, t, colori=(CORALLO, MARE, SOLE)):
    rett(c, 0, 0, W, ORIZ + 40, SABBIA)
    rett(c, 0, 0, W, 330, MARE)
    onda2 = 330 + 14 * math.sin(t * 1.1)
    c.save(); c.scale(1, -1); c.translate(0, -2 * onda2)
    onda(c, onda2 - 26, 13, t * 1.4, "#7CC7C4", 2 * onda2 + 20); onda(c, onda2 + 4, 13, t * 1.4 + .5, BIANCO, 2 * onda2 + 20)
    onda(c, onda2 + 24, 13, t * 1.4 + .9, MARE, 2 * onda2 + 20); c.restore()
    for r in range(3):
        for k in range(-1, 6):
            x = k * 240 + (r % 2) * 120 + 60 - (t * 16) % 240 + (0 if r % 2 else 0)
            y = 470 + r * 185
            rett(c, x + 66, y + 38, 34, 92, BIANCO); rett(c, x - 104, y + 38, 34, 92, BIANCO)
            ombrellone(c, x, y, 84, .12 * math.sin(t * 1.5 + r + k), colori[r])


def eventi(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#F26B4E"); rett(c, 0, 330, W, 600, "#F7935A"); rett(c, 0, 600, W, 330, "#FBBE6B")
    R = Random(3)
    for i in range(5):
        f = (t * .55 + i * .37) % 1
        x, y = R.choice([110, 230, 880, 990]) + R.randint(-40, 40), R.randint(270, 470)
        for k in range(12):
            a = k * math.pi / 6; d = 105 * (1 - (1 - f) ** 3)
            cerchio(c, x + d * math.cos(a), y + d * math.sin(a) + 40 * f * f, 8 * (1 - f), [BIANCO, SOLE][i % 2])
    onda(c, 800, 8, t * 1.3, "#7A2348", ORIZ + 60)
    cx, cy, r, rot = 540, 545, 275, t * .35
    col(c, INK); c.set_line_width(20)
    for s in (-1, 1):
        c.move_to(cx, cy); c.line_to(cx + s * 165, 860); c.stroke()
    c.set_line_width(7)
    for i in range(12):
        a = rot + i * math.pi / 6
        c.move_to(cx, cy); c.line_to(cx + r * math.cos(a), cy + r * math.sin(a)); c.stroke()
    c.set_line_width(14); c.arc(cx, cy, r, 0, 7); c.stroke(); c.set_line_width(5); c.arc(cx, cy, r * .8, 0, 7); c.stroke()
    for i in range(12):
        a = rot + i * math.pi / 6; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        col(c, [CORALLO, SOLE, BIANCO][i % 3]); c.arc(x, y + 14, 31, 0, math.pi); c.close_path(); c.fill()
        c.rectangle(x - 31, y - 22, 62, 10); c.fill()
        col(c, INK); c.set_line_width(5); c.move_to(x - 26, y - 14); c.line_to(x - 26, y + 14); c.move_to(x + 26, y - 14); c.line_to(x + 26, y + 14); c.stroke()
    cerchio(c, cx, cy, 34, SOLE)


def arco(c, t, triste=False):
    rett(c, 0, 0, W, ORIZ + 40, "#24406E"); rett(c, 0, 520, W, 400, "#35598F")
    R = Random(8)
    for i in range(26):
        cerchio(c, R.randint(0, W), R.randint(150, 520), 2 + 2.5 * abs(math.sin(t * .8 + i)), BIANCO, .8)
    cerchio(c, 985, 290, 58, SOLE); cerchio(c, 960, 276, 53, "#24406E")
    L, D, P = "#F0DFC0", "#CDB48A", "#A98D62"
    x0, x1 = 190, 890
    for i in range(9):
        rett(c, x0 + i * 81, 300, 50, 44, D)
    rett(c, x0, 340, x1 - x0, 560, L)
    rett(c, x0 - 16, 470, x1 - x0 + 32, 20, D)
    col(c, D); c.move_to(330, 470); c.line_to(540, 372); c.line_to(750, 470); c.close_path(); c.fill()
    col(c, L); c.move_to(385, 458); c.line_to(540, 388); c.line_to(695, 458); c.close_path(); c.fill()
    for x in (310, 720):
        rett(c, x, 510, 50, 390, D); rett(c, x + 8, 510, 10, 390, P, .5); rett(c, x + 28, 510, 10, 390, P, .5)
        rett(c, x - 12, 492, 74, 26, P)
    for x in (420, 660):
        cerchio(c, x, 535, 30, D); cerchio(c, x, 535, 19, P)
    col(c, P); c.arc(540, 690, 152, math.pi, 0); c.rectangle(388, 690, 304, 220); c.fill()
    col(c, "#24406E"); c.arc(540, 690, 130, math.pi, 0); c.rectangle(410, 690, 260, 220); c.fill()
    if not triste:                      # lampeggiante
        a = max(0, math.sin(t * 6)); cerchio(c, 540, 850, 190, "#4DA3FF", .28 * a); cerchio(c, 540, 850, 60, "#9CCBFF", .5 * a)
    rett(c, 0, 876, W, 60, INK)


def ponte(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#8FD0CB"); cerchio(c, 815, 330, 105, SOLE)
    for i, (x, y) in enumerate(((100, 270), (620, 220), (1010, 440))):
        X = (x + t * 14) % 1400 - 160
        for dx, r in ((0, 40), (50, 56), (108, 38)):
            cerchio(c, X + dx, y, r, BIANCO)
        rett(c, X, y, 108, 40, BIANCO)
    case = [(0, 150, "#E8744F"), (140, 210, "#F6B65A"), (270, 170, "#FFF1D0"), (400, 230, "#D9584B"), (520, 180, "#F2A08A"), (650, 240, "#F6B65A"), (790, 170, "#E8744F"), (920, 220, "#FFF1D0")]
    for x, h, k in case:
        rett(c, x, 610 - h, 160, h + 40, k)
        for wy in range(int(610 - h + 30), 540, 60):
            rett(c, x + 28, wy, 26, 34, INK, .75); rett(c, x + 88, wy, 26, 34, INK, .75)
    onda(c, 762, 6, t * 1.5, MARE, ORIZ + 60)
    for i in range(12):
        x = (i * 97 + t * 25) % 1200 - 60
        rett(c, x, 800 + (i % 4) * 22, 80, 6, "#7CC7C4", .8)
    L, D = "#FFF5DF", "#DCC79D"
    c.push_group()
    col(c, L); c.move_to(-10, 640); c.curve_to(300, 560, 780, 560, 1090, 640); c.line_to(1090, 770); c.line_to(-10, 770); c.fill()
    c.set_operator(__import__("cairo").OPERATOR_CLEAR)
    for x, r in ((110, 78), (320, 86), (540, 92), (760, 86), (970, 78)):
        c.arc(x, 772, r, math.pi, 0); c.fill()
    c.set_operator(__import__("cairo").OPERATOR_OVER); c.pop_group_to_source(); c.paint()
    col(c, D); c.set_line_width(12)
    for x, r in ((110, 78), (320, 86), (540, 92), (760, 86), (970, 78)):
        c.arc(x, 772, r + 5, math.pi, 0); c.stroke()
    for x in (215, 430, 650, 865):
        rett(c, x - 17, 650, 34, 54, D); col(c, D); c.move_to(x - 26, 650); c.line_to(x, 630); c.line_to(x + 26, 650); c.fill()
    c.set_line_width(14); c.move_to(-10, 640); c.curve_to(300, 560, 780, 560, 1090, 640); c.stroke()


def sport(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#8FD0CB"); cerchio(c, 230, 350, 95, SOLE)
    onda(c, 610, 6, t, MARE, 760); rett(c, 0, 680, W, 260, SABBIA)
    for i in range(6):                       # palme del lungomare che scorrono
        x = (i * 230 - t * 170) % 1380 - 150; col(c, "#7B5436"); c.set_line_width(20)
        c.move_to(x, 760); c.curve_to(x + 10, 660, x + 4, 560, x + 26, 470); c.stroke()
        col(c, "#1E7A4C"); c.set_line_width(20); c.set_line_cap(1)
        for a in (-2.9, -2.3, -1.6, -.9, -.25):
            c.move_to(x + 26, 470); c.curve_to(x + 26 + 55 * math.cos(a), 470 + 60 * math.sin(a) - 15, x + 26 + 95 * math.cos(a), 470 + 60 * math.sin(a), x + 26 + 108 * math.cos(a), 505 + 45 * math.sin(a)); c.stroke()
    rett(c, 0, 760, W, 180, CORALLO)
    for i in range(8):
        rett(c, (i * 190 - t * 420) % 1520 - 200, 806, 100, 10, BIANCO)
    R = Random(stili.oggi.get("seme", 1)); quanti = R.choice([2, 3, 3, 4]); maglie = R.sample([SOLE, MARE, BIANCO, "#5B3FA0", "#3FC1B0", "#E2527F"], quanti)
    for k, maglia in enumerate(maglie):   # corridori, ogni giorno diversi
        x = 540 + (k - (quanti - 1) / 2) * (230 if quanti < 4 else 185); pelle, ombra = R.choice(stili.PELLI); pelo = R.choice(stili.CAPELLI); testa = R.choice(["corti", "coda", "fascia", "cappello", "ricci"])
        f = t * 9 + k * 1.3; y = 620 - 14 * abs(math.sin(f)); c.set_line_cap(1); c.set_line_join(1)
        for s, tinta in ((-1, ombra), (1, pelle)):
            col(c, tinta); c.set_line_width(27); a = math.sin(f) * s
            c.move_to(x, y + 80); c.line_to(x + 48 * a + 14, y + 138); c.line_to(x + 78 * a - 24 * (a < 0), y + 196 - 34 * max(0, -a)); c.stroke()
            c.set_line_width(20); c.move_to(x + 8, y - 12); c.line_to(x - 42 * a, y + 34); c.line_to(x - 42 * a + 36, y + 20); c.stroke()
        col(c, INK); c.set_line_width(56); c.move_to(x, y + 62); c.line_to(x, y + 80); c.stroke(); col(c, maglia); c.set_line_width(60); c.move_to(x + 8, y); c.line_to(x, y + 52); c.stroke()
        if testa == "coda": col(c, pelo); c.set_line_width(20); c.move_to(x - 8, y - 84); c.curve_to(x - 50, y - 90, x - 62, y - 60, x - 70 - 8 * math.sin(f), y - 40); c.stroke()
        cerchio(c, x + 20, y - 72, 33, pelle)
        if testa == "ricci":
            for j in range(7): cerchio(c, x + 18 + 34 * math.cos(math.pi + j * .5), y - 80 + 32 * math.sin(math.pi + j * .5), 15, pelo)
        else: col(c, pelo); c.arc(x + 18, y - 76, 34, math.pi, 0); c.fill()
        if testa == "fascia": rett(c, x - 15, y - 88, 67, 12, CORALLO)
        if testa == "cappello": col(c, maglia); c.arc(x + 18, y - 82, 35, math.pi, 0); c.fill(); rett(c, x + 40, y - 90, 38, 10, maglia)


def strada(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#F9C98B"); cerchio(c, 270, 380, 105, CORALLO)
    R = Random(5)
    for i in range(9):
        x = (i * 180 - t * 50) % 1620 - 200; h = 150 + R.randint(0, 200)
        rett(c, x, 720 - h, 150, h, "#D98B6A")
        for wy in range(720 - h + 26, 680, 56):
            for wx in (24, 64, 104):
                rett(c, x + wx, wy, 24, 30, "#FFE3A8")
    rett(c, 0, 700, W, 240, "#33405C"); rett(c, 0, 700, W, 14, BIANCO)
    for i in range(7):
        rett(c, (i * 220 - t * 430) % 1540 - 200, 842, 120, 12, SOLE)
    y = 3 * math.sin(t * 13); x = 270
    col(c, CORALLO); c.move_to(x, 760 + y); c.curve_to(x, 690 + y, x + 60, 680 + y, x + 110, 676 + y)
    c.curve_to(x + 150, 585 + y, x + 200, 575 + y, x + 280, 575 + y); c.curve_to(x + 370, 575 + y, x + 395, 620 + y, x + 425, 676 + y)
    c.curve_to(x + 520, 684 + y, x + 545, 700 + y, x + 545, 780 + y); c.line_to(x + 540, 806 + y); c.line_to(x + 5, 806 + y); c.close_path(); c.fill()
    col(c, "#CDEBEA"); c.move_to(x + 140, 676 + y); c.curve_to(x + 165, 612 + y, x + 200, 604 + y, x + 255, 604 + y); c.line_to(x + 255, 676 + y); c.fill()
    c.move_to(x + 280, 604 + y); c.curve_to(x + 345, 604 + y, x + 365, 625 + y, x + 390, 676 + y); c.line_to(x + 280, 676 + y); c.fill()
    cerchio(c, x + 520, 722 + y, 19, SOLE); rett(c, x - 6, 772 + y, 558, 16, BIANCO)
    for wx in (115, 430):
        cerchio(c, x + wx, 806, 56, INK); cerchio(c, x + wx, 806, 28, BIANCO)
        for k in range(4):
            a = t * 9 + k * math.pi / 2; cerchio(c, x + wx + 15 * math.cos(a), 806 + 15 * math.sin(a), 5, INK)


def meteo(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#6E9CC4"); cerchio(c, 760, 330, 110 + 5 * math.sin(t * 2), SOLE)
    R = Random(2); c.set_line_cap(1); c.set_line_width(9); col(c, BIANCO, .75)
    for i in range(46):
        x, y = R.randint(-60, W), (R.randint(0, 600) + t * 900) % 600 + 300
        c.move_to(x, y); c.line_to(x - 14, y + 46); c.stroke()
    for x, y, s, k in ((330 + 14 * math.sin(t), 350, 1.25, BIANCO), (760 - 14 * math.sin(t), 430, 1, "#DCE8F2")):
        for dx, dy, r in ((-110, 0, 62), (-30, -46, 86), (72, -20, 74), (130, 8, 52)):
            cerchio(c, x + dx * s, y + dy * s, r * s, k)
        rett(c, x - 110 * s, y, 240 * s, 60 * s, k)
    onda(c, 790, 14, t * 2, MARE, ORIZ + 60, 130)
    a = .07 * math.sin(t * 2.3); c.save(); c.translate(540, 830); c.rotate(a)
    rett(c, -8, -250, 16, 260, INK)
    for i in range(6):
        col(c, CORALLO if i % 2 else BIANCO); b = 210
        c.move_to(0, -300 - 60); c.curve_to(-b + i * 70, -340, -b + i * 70, -260, -b + i * 70, -200); c.line_to(-b + (i + 1) * 70, -200)
        c.curve_to(-b + (i + 1) * 70, -260, -b + (i + 1) * 70, -340, 0, -360); c.fill()
    c.restore()


def bandiera(c, x, y, w, h, t):
    for i, k in enumerate((TRICOLORE[0], BIANCO, TRICOLORE[1])):
        col(c, k); x0 = x + i * w / 3; f = lambda u: 9 * math.sin(t * 4 - (u - x) / 34) * min(1, (u - x) / 40)
        c.move_to(x0, y + f(x0))
        for s in range(1, 9): u = x0 + (w / 3 + 1) * s / 8; c.line_to(u, y + f(u))
        for s in range(8, -1, -1): u = x0 + (w / 3 + 1) * s / 8; c.line_to(u, y + h + f(u))
        c.close_path(); c.fill()


def palazzo(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#8FD0CB"); cerchio(c, 850, 340, 95, SOLE)
    for i, (x, y) in enumerate(((200, 330), (900, 470))):
        X = (x + t * 14) % 1400 - 160
        for dx, r in ((0, 40), (50, 56), (108, 38)): cerchio(c, X + dx, y, r, BIANCO)
        rett(c, X, y, 108, 40, BIANCO)
    L, D, P = "#FFF1D0", "#E2C48E", "#B58A4C"
    rett(c, 110, 470, 860, 410, "#E8935F"); rett(c, 90, 452, 900, 26, L); rett(c, 90, 668, 900, 14, L)
    for x in list(range(165, 400, 92)) + list(range(700, 940, 92)):
        for y in (520, 716):
            rett(c, x - 6, y - 8, 62, 104, L); rett(c, x, y, 50, 92, INK, .8); rett(c, x - 12, y - 20, 74, 12, D)
    rett(c, 415, 400, 250, 480, L); col(c, D); c.move_to(395, 402); c.line_to(540, 330); c.line_to(685, 402); c.close_path(); c.fill()
    cerchio(c, 540, 470, 40, D); cerchio(c, 540, 470, 32, BIANCO); col(c, INK); c.set_line_width(5)
    for a, l in ((t * .5, 24), (t * .06 + 4, 16)):
        c.move_to(540, 470); c.line_to(540 + l * math.cos(a), 470 + l * math.sin(a)); c.stroke()
    col(c, P); c.arc(540, 750, 66, math.pi, 0); c.rectangle(474, 750, 132, 130); c.fill()
    col(c, INK); c.arc(540, 750, 50, math.pi, 0); c.rectangle(490, 750, 100, 130); c.fill()
    rett(c, 440, 606, 200, 14, P)
    for x in range(446, 636, 24): rett(c, x, 562, 6, 48, P)
    rett(c, 535, 190, 10, 150, INK); bandiera(c, 545, 196, 168, 100, t)


def colosseo(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#24406E"); rett(c, 0, 520, W, 400, "#35598F"); R = Random(8)
    for i in range(26): cerchio(c, R.randint(0, W), R.randint(230, 480), 2 + 2.5 * abs(math.sin(t * .8 + i)), BIANCO, .8)
    cerchio(c, 905, 300, 58, SOLE); cerchio(c, 880, 286, 53, "#24406E")
    L, D = "#F0DFC0", "#CDB48A"
    col(c, L); c.move_to(110, 880); c.line_to(110, 420); c.line_to(560, 420)
    for x, y in ((600, 470), (650, 480), (690, 548), (770, 560), (800, 640), (970, 650)): c.line_to(x, y)
    c.line_to(970, 880); c.close_path(); c.fill()
    for r, y in enumerate((455, 585, 715)):
        rett(c, 100, y + 112, 880 if r == 2 else 880 if r == 1 and False else 700 if r == 1 else 465, 14, D)
        for i in range(9):
            x = 140 + i * 93
            if (r == 0 and x > 500) or (r == 1 and x > 690): continue
            luce = SOLE if math.sin(t * .7 + i * 2.1 + r) > -.2 else "#E0913A"
            col(c, D); c.arc(x + 28, y + 40, 36, math.pi, 0); c.rectangle(x - 8, y + 40, 72, 72); c.fill()
            col(c, luce); c.arc(x + 28, y + 42, 27, math.pi, 0); c.rectangle(x + 1, y + 42, 54, 70); c.fill()
    rett(c, 0, 866, W, 60, INK)


def mondo(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#F7935A"); rett(c, 0, 560, W, 400, "#F26B4E"); cx, cy, r = 540, 560, 275
    cerchio(c, cx, cy, r + 34, BIANCO, .25); cerchio(c, cx, cy, r, MARE); c.save(); c.arc(cx, cy, r, 0, 7); c.clip()
    for lon, lat, dim in ((0, .5, 95), (.5, .62, 80), (.35, .1, 100), (.7, -.35, 70), (1.5, .45, 120), (2.1, .25, 85), (2.7, -.45, 75), (3.7, .5, 105), (4.1, .1, 60), (4.5, -.4, 95), (5.3, -.1, 60)):
        a = (lon + t * .45) % (2 * math.pi); z = math.cos(a)
        if z > -.1:
            x = cx + r * math.sin(a) * math.cos(lat); y = cy - r * math.sin(lat)
            for dx, dy, q in ((0, 0, 1), (.55, .35, .7), (-.5, .4, .62), (.1, .8, .55)):
                c.save(); c.translate(x + dx * dim * max(.1, z), y + dy * dim); c.scale(max(.06, z), 1); cerchio(c, 0, 0, dim * .62 * q, "#F4DDB0"); c.restore()
    cerchio(c, cx - 75, cy - 75, r * .95, BIANCO, .07); c.restore()
    a = t * .8 - 1; x, y = cx + 372 * math.cos(a), cy + 250 * math.sin(a)     # aereo
    for k in range(1, 9):
        b = a - k * .075; cerchio(c, cx + 372 * math.cos(b), cy + 250 * math.sin(b), 5, BIANCO, 1 - k / 9)
    c.save(); c.translate(x, y); c.rotate(math.atan2(250 * math.cos(a), -372 * math.sin(a))); col(c, INK)
    for p in (((52, 0), (30, -10), (-40, -8), (-40, 8), (30, 10)), ((14, 0), (-16, -56), (-30, -56), (-12, 0), (-30, 56), (-16, 56)), ((-30, 0), (-46, -24), (-54, -24), (-44, 0), (-54, 24), (-46, 24))):
        c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()
    c.restore()


def economia(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#FBBE6B"); cerchio(c, 540, 600, 390, "#F9CF8E")
    for k, (x, n) in enumerate(((230, 5), (435, 8), (645, 6), (850, 9))):
        for i in range(n):
            y = 850 - i * 42; cade = max(0, 1 - (t * 1.6 - k * .25 - i * .12) / .5)
            if cade >= 1: continue
            y -= 500 * cade ** 2
            for dy, k1 in ((14, "#B8741A"), (0, SOLE)):
                c.save(); c.translate(x, y + dy); c.scale(1, .3); cerchio(c, 0, 0, 88, k1); c.restore()
            c.save(); c.translate(x, y); c.scale(1, .3); col(c, "#B8741A"); c.set_line_width(7); c.arc(0, 0, 62, 0, 7); c.stroke(); c.restore()
    c.save(); c.translate(540, 370 + 10 * math.sin(t * 2)); s = math.cos(t * 1.6); c.scale(s if abs(s) > .08 else .08, 1)
    cerchio(c, 0, 0, 108, "#B8741A"); cerchio(c, 0, 0, 96, SOLE); col(c, INK); c.set_line_width(17); c.arc(10, 0, 46, .85, 5.43); c.stroke()
    rett(c, -58, -20, 78, 12, INK); rett(c, -58, 8, 78, 12, INK); c.restore()


def calcio(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#24406E")
    R = Random(4); toni = [CORALLO, SOLE, BIANCO, "#7CC7C4", "#35598F", "#35598F"]
    for r in range(9):
        for i in range(24):
            cerchio(c, i * 48 + (r % 2) * 24 - 10, 330 + r * 38 - 9 * abs(math.sin(t * 5 + R.random() * 6)), 15, R.choice(toni))
    for x in (150, 930):
        rett(c, x - 7, 180, 14, 150, INK)
        for i in range(6): cerchio(c, x - 38 + (i % 3) * 38, 246 + (i // 3) * 34, 14, BIANCO)
    rett(c, 0, 660, W, 260, "#2E9A62")
    for i in range(0, 6, 2): rett(c, i * 180, 660, 180, 260, "#28895A")
    rett(c, 0, 656, W, 10, BIANCO); col(c, BIANCO); c.set_line_width(12)
    c.move_to(260, 700); c.line_to(260, 470); c.line_to(820, 470); c.line_to(820, 700); c.stroke(); c.set_line_width(2)
    for i in range(1, 19): c.move_to(260 + i * 29.5, 470); c.line_to(260 + i * 29.5, 690)
    for i in range(1, 8): c.move_to(260, 470 + i * 29); c.line_to(820, 470 + i * 29)
    c.stroke()
    f = (t * .9) % 1; x, y = 540 + 170 * math.sin(t * .9), 800 - 230 * 4 * f * (1 - f); q = 1 - .5 * 4 * f * (1 - f)
    c.save(); c.translate(x, 858); c.scale(1, .22); cerchio(c, 0, 0, 74 * q, INK, .3); c.restore()
    cerchio(c, x, y, 62, BIANCO); c.save(); c.arc(x, y, 62, 0, 7); c.clip(); c.translate(x, y); c.rotate(t * 3); col(c, INK)
    for cx, cy, r in [(0, 0, 21)] + [(56 * math.cos(k * 1.2566 - 1.57), 56 * math.sin(k * 1.2566 - 1.57), 20) for k in range(5)]:
        for k in range(5): (c.move_to if k == 0 else c.line_to)(cx + r * math.cos(k * 1.2566 - 1.57), cy + r * math.sin(k * 1.2566 - 1.57))
        c.close_path(); c.fill()
    c.restore()


SCENE = {"mare": mare, "eventi": eventi, "cronaca": arco, "citta": ponte, "sport": sport, "strada": strada, "meteo": meteo, "calcio": calcio,
         "politica": palazzo, "colosseo": colosseo, "mondo": mondo, "economia": economia, "spettacolo": eventi}


def gioco(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#5B3FA0"); R = Random(6)
    for i in range(34):
        x = R.randint(0, 27) * 40; y = (R.randint(0, 900) + t * R.randint(60, 200)) % 960 - 40
        rett(c, x, y, 36, 36, R.choice(["#7355BC", "#7355BC", CORALLO, SOLE, "#3FC1B0"]))
    c.save(); c.translate(540, 540 + 14 * math.sin(t * 3)); c.rotate(.07 * math.sin(t * 2.2)); col(c, BIANCO)
    c.move_to(-190, -130); c.curve_to(-350, -140, -400, 220, -310, 235); c.curve_to(-230, 245, -200, 110, -130, 105); c.line_to(130, 105)
    c.curve_to(200, 110, 230, 245, 310, 235); c.curve_to(400, 220, 350, -140, 190, -130); c.close_path(); c.fill()
    rett(c, -248, -64, 44, 124, INK); rett(c, -288, -24, 124, 44, INK)
    for k, (x, y, q) in enumerate(((226, -62, CORALLO), (286, -4, SOLE), (226, 54, "#3FC1B0"), (166, -4, "#5B3FA0"))):
        cerchio(c, x, y, 30 * (1.25 if int(t * 5) % 4 == k else 1), q)
    for x in (-86, 86): cerchio(c, x, 62, 46, INK); cerchio(c, x + 11 * math.sin(t * 5 + x), 62 + 9 * math.cos(t * 4), 31, "#46557A")
    rett(c, -34, -70, 68, 20, INK); c.restore()


def tech(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#12808F"); cerchio(c, 540, 520, 400, "#1A93A2"); cerchio(c, 540, 520, 290, "#25A7B3")
    c.save(); c.translate(540, 530); c.rotate(.06 * math.sin(t * 2)); rett(c, -165, -310, 330, 620, INK); rett(c, -145, -270, 290, 530, BIANCO); cerchio(c, 0, 285, 14, BIANCO)
    for i in range(5):
        y = 300 - ((t * 130 + i * 150) % 750); c.save(); c.rectangle(-145, -270, 290, 530); c.clip()
        sx = i % 2; rett(c, -125 + sx * 90, y, 160, 74, [CORALLO, "#CFE9E6"][sx]); rett(c, -105 + sx * 90, y + 22, 110, 9, INK, .6); rett(c, -105 + sx * 90, y + 42, 70, 9, INK, .6); c.restore()
    c.restore()
    for i in range(7):
        f = (t * .4 + i / 7) % 1; x = [190, 880, 260, 820, 140, 930, 350][i]; y = 820 - 640 * f; q = 24 * math.sin(math.pi * f) + 4
        col(c, CORALLO if i % 2 else SOLE); c.arc(x - q * .5, y, q * .56, math.pi * .85, 0); c.arc(x + q * .5, y, q * .56, math.pi, math.pi * 2.15); c.line_to(x, y + q * 1.2); c.close_path(); c.fill()


def scienza(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#1D2B5C"); R = Random(12)
    for i in range(60):
        cerchio(c, R.randint(0, W), (R.randint(0, 900) + t * 55) % 920, 2 + 3 * abs(math.sin(t * 2 + i)), BIANCO, .85)
    cerchio(c, 880, 330, 120, CORALLO); cerchio(c, 850, 300, 30, "#D43F2A"); cerchio(c, 920, 370, 20, "#D43F2A"); col(c, SOLE); c.set_line_width(16)
    c.save(); c.translate(880, 330); c.rotate(-.35); c.scale(1, .26); c.arc(0, 0, 190, -.15, math.pi + .15); c.stroke(); c.restore()
    c.save(); c.translate(470 + 26 * math.sin(t * 1.4), 520 + 18 * math.cos(t * 2)); c.rotate(.22 + .05 * math.sin(t * 2))
    f = 130 + 45 * math.sin(t * 28)
    for k, q in ((1, CORALLO), (.6, SOLE)): col(c, q); c.move_to(-52 * k, 190); c.curve_to(-60 * k, 250, -20 * k, 260, 0, 190 + f * k + 40); c.curve_to(20 * k, 260, 60 * k, 250, 52 * k, 190); c.fill()
    col(c, CORALLO); c.move_to(-80, 60); c.line_to(-165, 200); c.line_to(-75, 170); c.close_path(); c.fill(); c.move_to(80, 60); c.line_to(165, 200); c.line_to(75, 170); c.close_path(); c.fill()
    col(c, BIANCO); c.move_to(-70, 195); c.curve_to(-120, 20, -80, -170, 0, -270); c.curve_to(80, -170, 120, 20, 70, 195); c.close_path(); c.fill()
    col(c, CORALLO); c.move_to(-54, -170); c.curve_to(-35, -215, -20, -245, 0, -270); c.curve_to(20, -245, 35, -215, 54, -170); c.close_path(); c.fill()
    cerchio(c, 0, -60, 52, INK); cerchio(c, 0, -60, 38, "#7CC7C4"); cerchio(c, -12, -73, 11, BIANCO); c.restore()


def gatto(c, t):
    rett(c, 0, 0, W, ORIZ + 40, SOLE); cerchio(c, 540, 600, 430, "#FFD061"); y = 6 * math.sin(t * 3); k = "#E8743B"
    c.set_line_cap(1); col(c, k); c.set_line_width(62); c.move_to(760, 860); c.curve_to(960, 840, 940, 640, 860 + 40 * math.sin(t * 3), 560); c.stroke()
    c.save(); c.translate(540, 960); c.scale(1, 1.1); cerchio(c, 0, 0, 265, k); c.restore()
    for s in (-1, 1):
        for q, z in ((k, 1), ("#F7B49A", .58)):
            col(c, q); c.move_to(540 + s * 225, 520 + y); c.line_to(540 + s * (205 + 20 * z), 520 + y - 235 * z); c.line_to(540 + s * (205 - 150 * z), 520 + y - 100 * z); c.close_path(); c.fill()
    c.save(); c.translate(540, 560 + y); c.scale(1.12, .92); cerchio(c, 0, 0, 225, k); c.restore()
    for x in (480, 540, 600): rett(c, x - 9, 360 + y, 18, 72, "#B9501F")
    chiude = .08 if (t % 2.6) < .14 else 1; sg = 13 * math.sin(t * 1.3)
    for s in (-1, 1):
        c.save(); c.translate(540 + s * 100, 545 + y); c.scale(1, chiude); cerchio(c, 0, 0, 56, BIANCO); cerchio(c, sg, 0, 34, INK); cerchio(c, sg + 11, -12, 11, BIANCO); c.restore()
        col(c, INK); c.set_line_width(7)
        for d1 in (-16, 12, 40): c.move_to(540 + s * 135, 640 + y + d1 * .4); c.line_to(540 + s * 290, 625 + y + d1 * 1.2); c.stroke()
        c.set_line_width(10); c.arc(540 + s * 29, 650 + y, 29, 0, math.pi); c.stroke()
    col(c, "#C4364A"); c.move_to(512, 618 + y); c.line_to(568, 618 + y); c.line_to(540, 650 + y); c.close_path(); c.fill()


def occhi(c, x, y, dist, r, t, iride=INK):
    ch = .08 if (t % 2.6) < .14 else 1; sg = r * .24 * math.sin(t * 1.3)
    for s in (-1, 1): c.save(); c.translate(x + s * dist, y); c.scale(1, ch); cerchio(c, 0, 0, r, BIANCO); cerchio(c, sg, 0, r * .6, iride); cerchio(c, sg + r * .2, -r * .22, r * .2, BIANCO); c.restore()


def ovale(c, x, y, rx, ry, k, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, 7); c.restore(); col(c, k); c.fill()


def fondo_animale(c, sfondo, alone):
    rett(c, 0, 0, W, ORIZ + 40, sfondo); cerchio(c, 540, 600, 430, alone)


def cane(c, t):
    fondo_animale(c, "#8FD0CB", "#A6DEDA"); y = 7 * math.sin(t * 3); k, m = "#C98A4B", "#8A5226"
    ovale(c, 540, 960, 250, 280, k); ovale(c, 540, 1000, 130, 200, BIANCO); ovale(c, 540, 560 + y, 215, 225, k)
    for s in (-1, 1): ovale(c, 540 + s * 235, 560 + y, 72, 175, m, s * (-.28 + .1 * math.sin(t * 5)))
    ovale(c, 540, 650 + y, 128, 105, BIANCO); ovale(c, 440, 520 + y, 78, 88, m); occhi(c, 540, 520 + y, 92, 46, t); ovale(c, 540, 602 + y, 44, 32, INK)
    l = 62 + 16 * math.sin(t * 9); ovale(c, 540, 700 + y + l * .5, 36, l, "#F0523A"); col(c, INK); c.set_line_width(10); c.set_line_cap(1); c.arc(540 - 34, 665 + y, 34, 0, math.pi); c.stroke(); c.arc(540 + 34, 665 + y, 34, 0, math.pi); c.stroke()


def pinguino(c, t):
    fondo_animale(c, "#A9D8F0", "#C4E6F7"); rett(c, 0, 800, W, 160, BIANCO); r = .06 * math.sin(t * 4); c.save(); c.translate(540, 880); c.rotate(r); c.translate(-540, -880)
    for s in (-1, 1): ovale(c, 540 + s * 262, 640, 48, 165, "#22355C", s * (-.35 - .25 * math.sin(t * 8))); ovale(c, 540 + s * 85, 880, 82, 32, "#F59E2E")
    ovale(c, 540, 580, 245, 330, "#22355C"); ovale(c, 540, 670, 178, 235, BIANCO)
    for s in (-1, 1): ovale(c, 540 + s * 78, 450, 92, 98, BIANCO); ovale(c, 540 + s * 150, 540, 34, 22, "#FF9FB0")
    occhi(c, 540, 440, 78, 42, t); col(c, "#F59E2E"); c.move_to(478, 500); c.line_to(602, 500); c.line_to(540, 575 + 8 * math.sin(t * 7)); c.close_path(); c.fill(); c.restore()


def gufo(c, t):
    fondo_animale(c, "#2B2F66", "#3A3F80")
    for i in range(20): cerchio(c, (i * 173) % W, 120 + (i * 97) % 420, 3 + 2 * math.sin(t * 2 + i), BIANCO)
    cerchio(c, 880, 260, 80, SOLE); y = 5 * math.sin(t * 2.4); rett(c, 0, 850, W, 34, "#7B4A2E")
    for s in (-1, 1):
        col(c, "#8A5A34"); c.move_to(540 + s * 215, 480 + y); c.line_to(540 + s * 215, 285 + y); c.line_to(540 + s * 70, 390 + y); c.close_path(); c.fill()
    ovale(c, 540, 610 + y, 250, 270, "#A87043"); ovale(c, 540, 700 + y, 160, 165, "#E8C79A")
    for j in range(3):
        for i in range(-2 + j % 2, 3): ovale(c, 540 + i * 56 - (j % 2) * 28, 660 + j * 46 + y, 17, 13, "#A87043")
    for s in (-1, 1): ovale(c, 540 + s * 238, 650 + y, 60, 170, "#8A5A34", s * (-.12 - .12 * abs(math.sin(t * 3)))); cerchio(c, 540 + s * 100, 480 + y, 108, "#E8C79A")
    occhi(c, 540, 480 + y, 100, 78, t); col(c, "#F59E2E"); c.move_to(505, 540 + y); c.line_to(575, 540 + y); c.line_to(540, 612 + y); c.close_path(); c.fill()


def polpo(c, t):
    fondo_animale(c, "#12808F", "#1A93A2"); k = "#E2527F"
    for i in range(12): f = (t * .25 + i / 12) % 1; cerchio(c, (i * 211) % W + 14 * math.sin(t * 3 + i), 900 - 850 * f, 8 + i % 4 * 5, "#7CC7C4", .8)
    c.set_line_cap(1)
    for i in range(8):
        s = i - 3.5; col(c, k); c.set_line_width(66); X = 540 + s * 60; q = 42 * math.sin(t * 3 + i); c.move_to(X, 640); c.curve_to(X + s * 34, 760, X + s * 60 + q, 800, X + s * 74 + q, 930); c.stroke()
        for j in range(3): cerchio(c, X + s * (28 + 17 * j) + q * j / 3, 730 + j * 58, 12, "#F7A9C2")
    ovale(c, 540, 480 + 8 * math.sin(t * 2), 245, 265, k); ovale(c, 450, 350, 50, 34, "#F28FA6", -.6); occhi(c, 540, 510, 92, 62, t); col(c, INK); c.set_line_width(12); c.arc(540, 595, 46, .3, math.pi - .3); c.stroke()
    for s in (-1, 1): ovale(c, 540 + s * 165, 595, 34, 20, "#F0523A")


def orso(c, t):
    fondo_animale(c, "#7FB77E", "#98C897"); y = 6 * math.sin(t * 2.6); k = "#7B4A2E"
    for s in (-1, 1): cerchio(c, 540 + s * 180, 385 + y, 84, k); cerchio(c, 540 + s * 180, 385 + y, 46, "#C98A5B")
    ovale(c, 540, 980, 300, 300, k); ovale(c, 540, 1000, 180, 200, "#C98A5B"); ovale(c, 540, 560 + y, 245, 225, k); ovale(c, 540, 650 + y, 118, 92, "#E8C79A"); ovale(c, 540, 608 + y, 46, 32, INK); occhi(c, 540, 510 + y, 95, 40, t)
    col(c, INK); c.set_line_width(10); c.set_line_cap(1); c.move_to(540, 640 + y); c.line_to(540, 672 + y); c.stroke(); c.arc(540, 660 + y, 38, .3, math.pi - .3); c.stroke(); z = 30 * math.sin(t * 6); ovale(c, 810, 700 + z, 66, 100, k, -.5)


def rana(c, t):
    fondo_animale(c, "#F6B65A", "#F9C97F"); k = "#4FA35A"; q = abs(math.sin(t * 2.5)); y = -34 * q; ovale(c, 540, 905, 420, 56, "#2F7D4F")
    for s in (-1, 1): ovale(c, 540 + s * 235, 800 + y, 120, 78, k, s * .5); ovale(c, 540 + s * 190, 890, 95, 28, k); cerchio(c, 540 + s * 130, 430 + y, 96, k)
    ovale(c, 540, 650 + y, 290, 235, k); ovale(c, 540, 760 + y, 185, 125, "#CDE8A8"); occhi(c, 540, 425 + y, 130, 66, t); col(c, INK); c.set_line_width(14); c.set_line_cap(1); c.arc(540, 560 + y, 150, .35, math.pi - .35); c.stroke()
    for s in (-1, 1): ovale(c, 540 + s * 215, 640 + y, 36, 22, "#F28FA6"); cerchio(c, 540 + s * 24, 560 + y, 8, INK)


def coniglio(c, t):
    fondo_animale(c, "#C9B6F2", "#D9CBF7"); y = 6 * math.sin(t * 3); k = "#FFF3E4"
    for s in (-1, 1): r = s * (.14 + .07 * math.sin(t * 3.4)); ovale(c, 540 + s * 98, 270 + y, 60, 195, k, r); ovale(c, 540 + s * 98, 280 + y, 31, 150, "#F7A9C2", r)
    ovale(c, 540, 980, 250, 280, k); ovale(c, 540, 600 + y, 215, 200, k); occhi(c, 540, 565 + y, 88, 44, t); ovale(c, 540, 640 + y, 30, 21, "#E2527F")
    for s in (-1, 1): ovale(c, 540 + s * 42, 685 + y, 54, 40, "#FFFFFF"); ovale(c, 540 + s * 150, 660 + y, 34, 20, "#F7A9C2")
    rett(c, 512, 712 + y, 26, 48, BIANCO); rett(c, 542, 712 + y, 26, 48, BIANCO); col(c, INK); c.set_line_width(6)
    for s in (-1, 1):
        for j in (-12, 14): c.move_to(540 + s * 95, 688 + y + j * .4); c.line_to(540 + s * 250, 676 + y + j * 1.8); c.stroke()


BESTIE = dict(gatto=gatto, cane=cane, pinguino=pinguino, gufo=gufo, polpo=polpo, orso=orso, rana=rana, coniglio=coniglio)


def animali(c, t):
    BESTIE[stili.oggi.get("animale", "gatto")](c, t)


def musica_(c, t):
    b = abs(math.sin(t * 2 * math.pi)) ** 6; rett(c, 0, 0, W, ORIZ + 40, "#D6336C")
    for i in range(12):
        a = i * math.pi / 6 + t * .25; col(c, "#E2527F"); c.move_to(540, 560); c.line_to(540 + 1200 * math.cos(a), 560 + 1200 * math.sin(a)); c.line_to(540 + 1200 * math.cos(a + .26), 560 + 1200 * math.sin(a + .26)); c.fill()
    for i in range(18):
        h = 70 + 190 * abs(math.sin(t * 5 + i * 1.7)); rett(c, 18 + i * 59, 890 - h, 42, h, SOLE)
    r = 270 + 12 * b; cerchio(c, 540, 520, r, INK)
    for q in (.86, .74, .62, .5): col(c, "#34456B"); c.set_line_width(5); c.arc(540, 520, r * q, 0, 7); c.stroke()
    col(c, BIANCO, .16)
    for a in (t * 3, t * 3 + math.pi): c.move_to(540, 520); c.arc(540, 520, r * .95, a, a + .4); c.close_path(); c.fill()
    cerchio(c, 540, 520, 100, "#3FC1B0"); c.save(); c.translate(540, 520); c.rotate(t * 3); rett(c, -62, -9, 40, 18, BIANCO); rett(c, 22, -9, 40, 18, BIANCO); c.restore(); cerchio(c, 540, 520, 15, INK)
    for i, x in enumerate((130, 940, 220, 870)):
        f = (t * .5 + i * .25) % 1; y = 720 - 520 * f; X = x + 25 * math.sin(t * 3 + i); a = min(1, 4 * (1 - f)); cerchio(c, X, y, 28, BIANCO, a); rett(c, X + 18, y - 96, 11, 98, BIANCO, a); rett(c, X + 18, y - 96, 48, 24, BIANCO, a)


def cinema(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#241B4B")
    for x, a in ((180, .35 + .12 * math.sin(t)), (900, 2.79 + .12 * math.sin(t * 1.2))):
        col(c, "#FFE9A8", .22); c.move_to(x, 150); c.line_to(x + 1400 * math.cos(a), 150 + 1400 * math.sin(a)); c.line_to(x + 1400 * math.cos(a + .35 * (1 if x < 500 else 1)), 150 + 1400 * math.sin(a + .35)); c.fill()
    R = Random(9)
    for i in range(13):
        f = (t * .55 + R.random()) % 1; x = 540 + (R.random() - .5) * 760 * f; y = 520 - 1500 * f * (1 - f) + 250 * f * f
        for dx, dy, r in ((-17, 0, 25), (17, -4, 26), (0, 17, 24), (0, -19, 22)): cerchio(c, x + dx, y + dy, r, "#FFF3CF")
        cerchio(c, x, y, 12, SOLE)
    for i in range(16):
        x = 330 + (i % 8) * 60; y = 505 - 34 * (i // 8) - 12 * math.sin(i * 2.4)
        for dx, dy, r in ((-18, 0, 30), (18, -5, 31), (0, 17, 28), (0, -20, 26)): cerchio(c, x + dx, y + dy, r, "#FFF3CF")
        cerchio(c, x, y, 13, SOLE)
    for i in range(8):
        col(c, CORALLO if i % 2 == 0 else BIANCO); a, b = i / 8, (i + 1) / 8
        c.move_to(290 + 500 * a, 530); c.line_to(290 + 500 * b, 530); c.line_to(350 + 380 * b, 900); c.line_to(350 + 380 * a, 900); c.close_path(); c.fill()
    rett(c, 276, 512, 528, 32, "#C93A24")


def cibo(c, t):
    rett(c, 0, 0, W, ORIZ + 40, "#3FC1B0")
    for i in range(-2, 13): 
        if i % 2: rett(c, i * 100, 0, 100, ORIZ + 40, "#4ECDBC")
    c.save(); c.translate(540, 860); c.rotate(.06 * math.sin(t * 2.5)); c.translate(0, -860 + 6 * math.sin(t * 5))
    col(c, "#E2A458"); c.move_to(-135, 590); c.line_to(135, 590); c.line_to(0, 910); c.close_path(); c.fill(); col(c, "#B97B34"); c.set_line_width(8)
    c.save(); c.move_to(-135, 590); c.line_to(135, 590); c.line_to(0, 910); c.close_path(); c.clip()
    for i in range(-6, 9): c.move_to(i * 48 - 160, 570); c.line_to(i * 48 + 60, 920); c.move_to(i * 48 + 160, 570); c.line_to(i * 48 - 60, 920)
    c.stroke(); c.restore()
    for x, y, r, k in ((-80, 520, 112, "#F28FA6"), (84, 520, 112, "#FFF3CF"), (0, 385, 118, "#7B4A2E")):
        cerchio(c, x, y, r, k); cerchio(c, x - r * .35, y - r * .38, r * .17, BIANCO, .55)
    for i, x in enumerate((-150, -60, 40, 140)): 
        g = 28 + 14 * math.sin(t * 1.5 + i); k = "#F28FA6" if x < 0 else "#FFF3CF"; rett(c, x - 17, 585, 34, g, k); cerchio(c, x, 585 + g, 17, k)
    cerchio(c, 12, 262, 40, CORALLO); cerchio(c, 0, 250, 9, BIANCO); col(c, INK); c.set_line_width(7); c.move_to(14, 226); c.curve_to(20, 190, 40, 170, 62, 166); c.stroke()
    R = Random(3)
    for i in range(22): 
        a = R.random() * 6.3; q = R.random() * 95; c.save(); c.translate(q * math.cos(a), 370 + q * math.sin(a) * .9); c.rotate(R.random() * 3); rett(c, -13, -4, 26, 8, R.choice([CORALLO, SOLE, "#3FC1B0", BIANCO])); c.restore()
    c.restore()


SCENE.update(gioco=gioco, tech=tech, scienza=scienza, animali=animali, musica=musica_, cinema=cinema, cibo=cibo)
PANNELLO.update(colosseo=INK, gioco="#2E1D63", tech="#0B4A57", scienza="#141E45", animali="#8A3B12", musica="#5E1238", cinema="#170F36", cibo="#11574F")

SCENE["arco_calmo"] = lambda c, t: arco(c, t, True)
PANNELLO["arco_calmo"] = INK
