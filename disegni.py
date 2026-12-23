"""Illustrazioni animate di Rimini, tutte disegnate dal programma (nessuna foto dei giornali)."""
import math
from random import Random

INK, MARE, SABBIA, CORALLO, SOLE, BIANCO = "#14233F", "#12808F", "#F4DDB0", "#F0523A", "#FFC02E", "#FFF9EC"
PANNELLO = {"mare": MARE, "eventi": "#7A2348", "cronaca": INK, "citta": "#0F6A78", "sport": "#1E7A4C", "strada": "#33405C", "meteo": "#2C5C8F",
            "calcio": "#1E7A4C", "politica": "#0F6A78", "economia": "#8A3B12", "mondo": "#1D3B73", "spettacolo": "#7A2348"}
TRICOLORE = ("#1E8A56", "#D93A2F")
W, H, ORIZ = 1080, 1920, 880


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def col(c, h, a=1):
    c.set_source_rgba(*rgb(h), a)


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
    for k, (x, maglia) in enumerate(((330, SOLE), (560, MARE), (790, BIANCO))):   # corridori
        f = t * 9 + k * 1.3; y = 620 - 14 * abs(math.sin(f)); c.set_line_cap(1); c.set_line_join(1)
        for s, tinta in ((-1, "#B86B45"), (1, "#D98A5E")):
            col(c, tinta); c.set_line_width(27); a = math.sin(f) * s
            c.move_to(x, y + 80); c.line_to(x + 48 * a + 14, y + 138); c.line_to(x + 78 * a - 24 * (a < 0), y + 196 - 34 * max(0, -a)); c.stroke()
            c.set_line_width(20); c.move_to(x + 8, y - 12); c.line_to(x - 42 * a, y + 34); c.line_to(x - 42 * a + 36, y + 20); c.stroke()
        col(c, INK); c.set_line_width(56); c.move_to(x, y + 62); c.line_to(x, y + 80); c.stroke()
        col(c, maglia); c.set_line_width(60); c.move_to(x + 8, y); c.line_to(x, y + 52); c.stroke()
        cerchio(c, x + 20, y - 72, 33, "#D98A5E"); col(c, INK); c.arc(x + 18, y - 76, 34, math.pi, 0); c.fill()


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
PANNELLO["colosseo"] = INK
