"""Altri ambienti, tutti disegnati dal programma con i colori del giorno."""
import math
from random import Random
from disegni import *

VERDE, PRATO, GRIGIO, FERRO, LEGNO = "#1E7A4C", "#4FA35A", "#8FA3B8", "#46557A", "#9A6240"


def muro(c, k, terra, y=930, filo=BIANCO):
    rett(c, -400, -400, W + 800, 2000, k); rett(c, -400, y, W + 800, 900, terra); rett(c, -400, y, W + 800, 18, filo)


def cielo_(c, a="#8FD0CB", b="#A6DEDA"):
    rett(c, -400, -400, W + 800, 2000, a); rett(c, -400, 420, W + 800, 1300, b)


def nuvole_(c, t, k=BIANCO, v=22):
    for i in range(4):
        x = (i * 340 + t * v) % 1500 - 200; y = 150 + (i % 3) * 95
        for dx, r in ((0, 44), (52, 58), (108, 40)): cerchio(c, x + dx, y, r, k, .92)


def tri(c, k, *p):
    col(c, k); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()


def aeroporto(c, t):
    muro(c, "#C4E6F7", GRIGIO); rett(c, 60, 130, 960, 560, "#8FD0CB"); nuvole_(c, t); x = (t * 130) % 1500 - 200; y = 470 - x * .2
    ovale(c, x, y, 130, 30, BIANCO, -.2); tri(c, CORALLO, (x - 120, y + 10), (x - 165, y - 55), (x - 80, y)); tri(c, FERRO, (x - 10, y), (x - 70, y + 70), (x + 40, y - 5))
    rett(c, -400, 690, W + 800, 300, "#DCEBF5"); rett(c, -400, 930, W + 800, 18, BIANCO)
    for i in range(4): rett(c, 50 + i * 320, 130, 16, 560, BIANCO)
    rett(c, 330, 30, 420, 78, INK); [rett(c, 356 + i * 62, 52, 44, 34, SOLE if (i + int(t * 2)) % 6 else BIANCO) for i in range(6)]


def stazione(c, t):
    cielo_(c); rett(c, -400, 60, W + 800, 90, FERRO)
    for x in (120, 540, 960): rett(c, x - 14, 60, 28, 880, FERRO)
    x = -1500 + (t * 330) % 3200
    for i in range(3): rett(c, x + i * 420, 420, 400, 400, CORALLO); rett(c, x + i * 420, 600, 400, 40, BIANCO); [rett(c, x + i * 420 + 30 + j * 92, 470, 66, 100, "#C4E6F7") for j in range(4)]
    rett(c, -400, 820, W + 800, 40, INK); rett(c, -400, 900, W + 800, 800, GRIGIO); rett(c, -400, 900, W + 800, 26, SOLE); cerchio(c, 330, 250, 74, INK); cerchio(c, 330, 250, 60, BIANCO); col(c, INK); c.set_line_width(9)
    for a, r in ((t * .8, 46), (t * .1, 32)): c.move_to(330, 250); c.line_to(330 + r * math.sin(a), 250 - r * math.cos(a)); c.stroke()


def ospedale(c, t):
    muro(c, "#DCEBF5", "#7CC7C4"); rett(c, 90, 150, 300, 330, "#8FD0CB"); rett(c, 232, 150, 16, 330, BIANCO); cerchio(c, 830, 270, 120, BIANCO); rett(c, 800, 190, 60, 160, CORALLO); rett(c, 750, 240, 160, 60, CORALLO)
    col(c, "#3FC1B0"); c.set_line_width(12); c.set_line_join(1); c.move_to(-20, 640)
    for i in range(24): x = i * 48; k = (i + int(t * 6)) % 8; c.line_to(x, 640 + {2: -90, 3: 70, 4: -30}.get(k, 0))
    c.stroke()


def supermercato(c, t):
    muro(c, "#F9C97F", BIANCO, filo=CORALLO); R = Random(9)
    for j in range(3):
        y = 260 + j * 190; rett(c, 30, y, 1020, 20, LEGNO); x = 50
        while x < 1000: w = R.randint(44, 74); h = R.randint(70, 140); rett(c, x, y - h, w, h, R.choice([CORALLO, MARE, SOLE, "#5B3FA0", PRATO, "#E2527F"])); rett(c, x + 8, y - h * .6, w - 16, 18, BIANCO); x += w + 12
    for i in range(0, 12, 2): rett(c, i * 96 - 20, -20, 96, 84, CORALLO); rett(c, i * 96 + 76, -20, 96, 84, BIANCO)


def ufficio(c, t):
    muro(c, "#A6DEDA", FERRO); rett(c, 60, 120, 430, 330, INK)
    for i in range(5): h = 60 + 46 * i + 14 * math.sin(t * 2 + i); rett(c, 95 + i * 78, 420 - h, 50, h, [CORALLO, SOLE, "#3FC1B0"][i % 3])
    for i in range(3):
        for j in range(3): rett(c, 640 + i * 130, 130 + j * 120, 100, 92, [SOLE, "#FF9FB0", BIANCO, "#7CC7C4"][(i * 2 + j) % 4])


def biblioteca(c, t):
    muro(c, "#7B4A2E", "#7A2348", filo=SOLE); R = Random(12)
    for j in range(5):
        y = 210 + j * 172; x = 10
        while x < 1060: w = R.randint(24, 52); h = R.randint(96, 146); rett(c, x, y - h, w, h, R.choice([CORALLO, MARE, SOLE, "#5B3FA0", VERDE, "#E8C79A", "#E2527F"])); x += w + 4
        rett(c, -400, y, W + 800, 18, LEGNO)


def palestra(c, t):
    muro(c, "#33405C", INK, filo=SOLE)
    for x in (60, 390, 720): rett(c, x, 130, 300, 480, "#46557A"); tri(c, "#5E7299", (x + 60, 130), (x + 150, 130), (x + 60, 610), (x - 0, 610))
    rett(c, 60, 730, 960, 16, GRIGIO)
    for i in range(6): x = 130 + i * 164; rett(c, x - 46, 696, 92, 20, GRIGIO); [cerchio(c, x + s * 46, 706, 40, [CORALLO, SOLE, "#3FC1B0"][i % 3]) for s in (-1, 1)]


def piscina(c, t):
    cielo_(c); cerchio(c, 880, 190, 88, SOLE); nuvole_(c, t); rett(c, -400, 640, W + 800, 90, BIANCO); rett(c, -400, 720, W + 800, 1200, "#1A93A2")
    for j in range(3): onda(c, 800 + j * 130, 10, t * 1.8 + j, ["#7CC7C4", "#1A93A2", "#7CC7C4"][j], 860 + j * 130, 90)
    for i in range(20): cerchio(c, (i * 62 + t * 20) % 1240 - 60, 960, 17, CORALLO if i % 2 else BIANCO)


def lunapark(c, t):
    rett(c, -400, -400, W + 800, 2000, "#2E1D63"); x0, y0, r = 540, 470, 350; col(c, "#7CC7C4"); c.set_line_width(12); c.new_path(); c.arc(x0, y0, r, 0, 7); c.stroke()
    for i in range(12):
        a = i * math.pi / 6 + t * .25; X, Y = x0 + r * math.cos(a), y0 + r * math.sin(a); col(c, "#7CC7C4"); c.set_line_width(6); c.move_to(x0, y0); c.line_to(X, Y); c.stroke(); rett(c, X - 30, Y, 60, 52, [CORALLO, SOLE, "#FF9FB0", BIANCO][i % 4])
    tri(c, FERRO, (x0, y0), (x0 - 190, 960), (x0 - 140, 960)); tri(c, FERRO, (x0, y0), (x0 + 190, 960), (x0 + 140, 960)); rett(c, -400, 940, W + 800, 900, "#7A2348")
    for i in range(18): cerchio(c, i * 64, 940, 13, SOLE if (i + int(t * 4)) % 2 else BIANCO)


def campagna(c, t):
    cielo_(c); cerchio(c, 200, 190, 90, SOLE); nuvole_(c, t); onda(c, 620, 40, 2, "#7FB77E", 1600, 260); onda(c, 760, 30, .5, PRATO, 1600, 280); rett(c, 720, 420, 270, 330, CORALLO); tri(c, "#7B4A2E", (690, 430), (855, 290), (1020, 430)); rett(c, 800, 560, 110, 190, BIANCO)
    for i in range(9): x = i * 135 + 20; rett(c, x, 800, 22, 130, BIANCO)
    rett(c, -400, 830, W + 800, 18, BIANCO); rett(c, -400, 880, W + 800, 18, BIANCO)


def cantiere(c, t):
    cielo_(c, "#F9C97F", "#FBD99B"); rett(c, 120, 380, 420, 560, FERRO)
    for j in range(4): [rett(c, 150 + i * 130, 410 + j * 130, 96, 92, "#FBD99B") for i in range(3)]
    rett(c, 800, 130, 30, 820, SOLE); rett(c, 420, 130, 580, 28, SOLE); x = 560 + 90 * math.sin(t * .8); col(c, INK); c.set_line_width(6); c.move_to(x, 150); c.line_to(x, 300); c.stroke(); rett(c, x - 65, 300, 130, 40, CORALLO); rett(c, -400, 930, W + 800, 900, "#C98A4B")
    for i in range(12): rett(c, i * 100, 930, 50, 34, INK); rett(c, i * 100 + 50, 930, 50, 34, SOLE)


def vulcano(c, t):
    rett(c, -400, -400, W + 800, 2000, "#2B1036" if False else "#33203F"); tri(c, "#5A3A45", (60, 940), (420, 380), (660, 380), (1020, 940)); tri(c, CORALLO, (420, 380), (660, 380), (610, 520), (560, 440), (520, 640), (480, 450))
    R = Random(3)
    for i in range(20): f = (t * .5 + i / 20) % 1; a = R.uniform(-1, 1); cerchio(c, 540 + a * 480 * f, 370 - 420 * math.sin(f * 3.14) * R.uniform(.5, 1), 15 * (1 - f) + 6, SOLE if i % 2 else CORALLO)
    for i in range(5): f = (t * .12 + i / 5) % 1; cerchio(c, 540 + 160 * f * math.sin(i), 340 - 380 * f, 50 + 80 * f, "#6B5A73", .6 * (1 - f))
    rett(c, -400, 930, W + 800, 900, "#46303A")


def giungla(c, t):
    rett(c, -400, -400, W + 800, 2000, "#1E5A44"); rett(c, -400, 300, W + 800, 1300, "#1E7A4C"); R = Random(5)
    for i in range(16): x = R.choice([R.randint(-20, 240), R.randint(840, 1100)]); y = R.randint(60, 900); ovale(c, x, y, 150, 40, R.choice([PRATO, "#7FB77E", "#2F7D4F"]), R.uniform(-1, 1) + .06 * math.sin(t * 1.5 + i))
    for x in (90, 360, 760, 990): col(c, "#2F7D4F"); c.set_line_width(14); c.move_to(x, -20); c.curve_to(x + 30, 160, x - 30, 260, x + 14 * math.sin(t + x), 400 + x % 90); c.stroke()
    rett(c, -400, 930, W + 800, 900, "#7B4A2E")


def savana(c, t):
    cielo_(c, "#F7935A", "#FBBE6B"); cerchio(c, 540, 600, 190, SOLE); onda(c, 780, 18, 1, "#C98A4B", 1700, 280)
    for x, q in ((170, 1), (930, .8)): rett(c, x - 14 * q, 560, 28 * q, 260, "#7B4A2E"); ovale(c, x, 540, 210 * q, 52 * q, VERDE); ovale(c, x + 40 * q, 490, 140 * q, 40 * q, VERDE)
    for i in range(26): x = i * 44; col(c, "#E0A458"); c.set_line_width(8); c.move_to(x, 960); c.line_to(x + 10 * math.sin(t * 2 + i), 900); c.stroke()


def lago(c, t):
    cielo_(c, "#A9D8F0", "#C4E6F7"); nuvole_(c, t); tri(c, "#5E7299", (-100, 640), (220, 250), (520, 640)); tri(c, FERRO, (420, 640), (800, 200), (1200, 640)); tri(c, BIANCO, (735, 275), (800, 200), (862, 270), (800, 300)); onda(c, 640, 6, t, "#1A93A2", 1700)
    for i in range(12): rett(c, (i * 103 + t * 20) % 1200 - 60, 700 + (i % 5) * 46, 90, 8, "#7CC7C4")
    rett(c, 380, 900, 320, 400, LEGNO); [rett(c, 380, 930 + j * 50, 320, 8, "#7B4A2E") for j in range(6)]


def porto(c, t):
    cielo_(c); cerchio(c, 880, 180, 80, SOLE); nuvole_(c, t); rett(c, 80, 330, 90, 400, BIANCO); [rett(c, 80, 380 + j * 130, 90, 60, CORALLO) for j in range(3)]; rett(c, 66, 290, 118, 44, INK); cerchio(c, 125, 270, 30, SOLE); onda(c, 700, 10, t * 1.4, MARE, 1700)
    for x, q in ((470, 1), (850, .8)):
        y = 700 + 8 * math.sin(t * 1.6 + x); tri(c, BIANCO, (x, y - 300 * q), (x + 130 * q, y - 40), (x, y - 40)); tri(c, CORALLO, (x - 12, y - 250 * q), (x - 100 * q, y - 40), (x - 12, y - 40)); tri(c, "#7B4A2E", (x - 140 * q, y - 20), (x + 150 * q, y - 20), (x + 100 * q, y + 50), (x - 90 * q, y + 50))
    rett(c, -400, 930, W + 800, 900, LEGNO); [rett(c, i * 120, 930, 8, 400, "#7B4A2E") for i in range(10)]


def parigi(c, t):
    cielo_(c, "#F7A9C2", "#FBD0D8"); nuvole_(c, t); k = FERRO; tri(c, k, (540, 90), (575, 420), (505, 420)); tri(c, k, (500, 420), (580, 420), (640, 660), (440, 660)); rett(c, 480, 410, 120, 26, INK); rett(c, 420, 650, 240, 30, INK); col(c, k); c.move_to(425, 680); c.line_to(655, 680); c.line_to(760, 940); c.line_to(650, 940); c.curve_to(620, 790, 460, 790, 430, 940); c.line_to(320, 940); c.close_path(); c.fill()
    for x, w, h in ((-30, 210, 300), (180, 150, 240), (780, 160, 250), (930, 200, 320)): rett(c, x, 940 - h, w, h, "#FFF1D0"); rett(c, x, 940 - h - 44, w, 46, FERRO); [rett(c, x + 24 + i * 62, 940 - h + 40 + j * 90, 34, 56, "#8FD0CB") for i in range(int(w / 70)) for j in range(int(h / 110))]
    rett(c, -400, 930, W + 800, 900, GRIGIO)


def londra(c, t):
    cielo_(c, "#A3B4C6", "#C9D6E2"); nuvole_(c, t); rett(c, 150, 270, 130, 670, "#C98A4B"); tri(c, FERRO, (135, 270), (215, 110), (295, 270)); cerchio(c, 215, 350, 54, BIANCO); col(c, INK); c.set_line_width(8); c.move_to(215, 350); c.line_to(215 + 34 * math.sin(t * .5), 350 - 34 * math.cos(t * .5)); c.stroke(); rett(c, 280, 620, 420, 320, "#C98A4B"); [rett(c, 306 + i * 66, 660, 34, 110, "#FBD99B") for i in range(6)]
    rett(c, -400, 930, W + 800, 900, "#33405C"); x = (t * 120) % 1700 - 400; rett(c, x, 700, 330, 220, "#D93A2F"); [rett(c, x + 20 + i * 62, 722 + j * 88, 46, 54, BIANCO) for i in range(5) for j in range(2)]; [cerchio(c, x + q, 920, 32, INK) for q in (70, 260)]


def newyork(c, t):
    cielo_(c, "#F7935A", "#FBBE6B"); cerchio(c, 540, 420, 130, SOLE)
    for x, w, h, k in ((-20, 130, 520, "#33405C"), (100, 110, 700, FERRO), (220, 130, 440, "#33405C"), (360, 100, 780, "#33405C"), (640, 130, 620, FERRO), (780, 110, 480, "#33405C"), (900, 90, 740, "#33405C"), (1000, 130, 560, FERRO)):
        rett(c, x, 940 - h, w, h, k); [rett(c, x + 16 + i * 34, 970 - h + j * 52, 18, 28, SOLE) for i in range(int(w / 36)) for j in range(int(h / 56)) if (i * 7 + j * 5 + int(x)) % 3]
    tri(c, "#33405C", (380, 160), (410, 60), (440, 160)); rett(c, -400, 930, W + 800, 900, INK); [rett(c, i * 200 - (t * 200) % 200, 1020, 110, 16, SOLE) for i in range(8)]


def giappone(c, t):
    cielo_(c, "#FFD6DF", "#FFE9EE"); cerchio(c, 820, 230, 110, "#D93A2F"); tri(c, "#5E7299", (40, 780), (430, 330), (560, 330), (960, 780)); tri(c, BIANCO, (430, 330), (560, 330), (665, 450), (580, 430), (500, 480), (420, 430), (325, 450)); onda(c, 770, 14, 1, PRATO, 1700, 280)
    for x in (170, 910): rett(c, x - 20, 520, 40, 420, "#D93A2F")
    rett(c, 60, 470, 960, 46, "#D93A2F"); rett(c, 20, 420, 1040, 42, INK); rett(c, 130, 570, 820, 30, "#D93A2F"); R = Random(6)
    for i in range(26): ovale(c, (R.randint(0, W) + 40 * math.sin(t + i)) % W, (R.randint(0, 1100) + t * R.randint(50, 90)) % 1150, 12, 7, "#FF9FB0", t + i)


def venezia(c, t):
    cielo_(c); nuvole_(c, t)
    for i, k in enumerate(("#E8744F", "#F6B65A", "#E2527F", "#FFF1D0", "#D9584B")): x = i * 220 - 20; h = 430 + (i * 71) % 130; rett(c, x, 780 - h, 214, h, k); [(rett(c, x + 34 + a * 90, 840 - h + b * 150, 50, 70, INK), cerchio(c, x + 59 + a * 90, 840 - h + b * 150, 25, INK)) for a in range(2) for b in range(2)]
    onda(c, 780, 8, t * 1.4, "#1A93A2", 1700); x = 540 + 130 * math.sin(t * .4); col(c, INK); c.move_to(x - 260, 830); c.curve_to(x - 200, 940, x + 200, 940, x + 270, 800); c.line_to(x + 230, 880); c.curve_to(x + 150, 980, x - 150, 980, x - 260, 830); c.fill()
    for i in range(5): rett(c, 60 + i * 240, 700, 22, 300, CORALLO if i % 2 else BIANCO)


def castello(c, t):
    cielo_(c, "#A9D8F0", "#C4E6F7"); nuvole_(c, t); k, o = "#C9BBA5", "#A89880"; rett(c, 220, 470, 640, 480, k)
    for x, y in ((130, 330), (770, 330), (440, 230)):
        rett(c, x, y, 190, 620, k if x != 440 else "#D8CBB6"); [rett(c, x - 14 + i * 58, y - 40, 40, 44, k) for i in range(4)]; rett(c, x + 76, y + 80, 38, 90, INK); rett(c, x + 88, y - 190, 10, 150, INK); q = 12 * math.sin(t * 5 + x); tri(c, CORALLO, (x + 98, y - 190), (x + 190, y - 160 + q), (x + 98, y - 126))
    col(c, "#7B4A2E"); c.arc(535, 800, 78, math.pi, 0); c.rectangle(457, 800, 156, 150); c.fill(); onda(c, 930, 8, 1, PRATO, 1700, 280)


def cucina(c, t):
    muro(c, "#A6DEDA", LEGNO); [rett(c, i * 108 - 40, 420 + j * 100, 100, 92, BIANCO if (i + j) % 2 else "#DCEBF5") for i in range(12) for j in range(4)]; rett(c, 40, 90, 330, 250, CORALLO); rett(c, 710, 90, 330, 250, CORALLO); [rett(c, x, 200, 14, 60, SOLE) for x in (190, 206, 860, 876)]; rett(c, 420, 90, 240, 60, GRIGIO); tri(c, GRIGIO, (380, 280), (430, 150), (650, 150), (700, 280)); rett(c, -400, 800, W + 800, 40, INK)
    for i in range(3): f = (t * .5 + i / 3) % 1; cerchio(c, 540 + 26 * math.sin(t * 2 + i * 2), 760 - 330 * f, 22 + 24 * f, BIANCO, .7 * (1 - f))


def cielo(c, t):
    cielo_(c, "#5FB3E6", "#8FD0F0"); cerchio(c, 860, 190, 100, SOLE); nuvole_(c, t, v=130)
    for i in range(6): x = (i * 260 - t * 220) % 1560 - 240; y = 860 + (i % 2) * 110; [cerchio(c, x + dx, y, r, BIANCO) for dx, r in ((0, 90), (110, 120), (230, 84))]


def discoteca(c, t):
    rett(c, -400, -400, W + 800, 2000, "#170F36"); K = [CORALLO, SOLE, "#3FC1B0", "#E2527F", "#5B3FA0"]
    for i in range(10): a = i * .628 + t * .5; tri(c, K[i % 5], (540, 190), (540 + 1500 * math.cos(a), 190 + 1500 * math.sin(a)), (540 + 1500 * math.cos(a + .16), 190 + 1500 * math.sin(a + .16)))
    rett(c, 536, -20, 8, 110, GRIGIO); cerchio(c, 540, 190, 104, GRIGIO); [rett(c, 460 + i * 34, 112 + j * 34, 26, 26, BIANCO if (i + j + int(t * 6)) % 3 == 0 else "#C9D6E2") for i in range(5) for j in range(5)]
    for j in range(3): [rett(c, i * 180, 930 + j * 90, 174, 84, K[(i + j + int(t * 3)) % 5]) for i in range(6)]


def chiesa(c, t):
    muro(c, "#D9CBB5", "#7A2348", filo=SOLE)
    for x in (190, 540, 890): k = "#5B3FA0"; cerchio(c, x, 250, 104, k); rett(c, x - 104, 250, 208, 390, k); [cerchio(c, x + dx, 250 + dy, 34, q) for dx, dy, q in ((0, -30, SOLE), (-50, 60, CORALLO), (50, 60, "#3FC1B0"), (0, 150, BIANCO), (-50, 250, "#3FC1B0"), (50, 250, SOLE))]
    for x in (18, 365, 715, 1062): rett(c, x - 26, 60, 52, 880, BIANCO)


def borgo(c, t):
    cielo_(c); cerchio(c, 860, 200, 88, SOLE); nuvole_(c, t); R = Random(21); x = -40
    while x < 1080:
        w, h = R.randint(170, 220), R.randint(300, 460); k = R.choice(["#F6B65A", "#E8744F", "#FFF1D0", "#F2A08A", "#E8C79A"]); rett(c, x, 940 - h, w, h, k); tri(c, "#A8452B", (x - 16, 942 - h), (x + w / 2, 840 - h), (x + w + 16, 942 - h)); [(rett(c, x + 30 + a * 82, 990 - h + b * 130, 46, 70, INK), rett(c, x + 22 + a * 82, 1060 - h + b * 130, 62, 16, PRATO)) for a in range(2) for b in range(2)]; x += w + 6
    rett(c, -400, 930, W + 800, 900, "#C9BBA5"); [ovale(c, i * 90 + (j % 2) * 45, 970 + j * 46, 36, 14, "#A89880") for i in range(13) for j in range(4)]


def temporale(c, t):
    rett(c, -400, -400, W + 800, 2000, "#33405C"); lampo = (t % 2.3) < .12
    if lampo: rett(c, -400, -400, W + 800, 2000, "#A3B4C6")
    nuvole_(c, t, "#5E7299", 30); nuvole_(c, t + 9, FERRO, 18)
    if (t % 2.3) < .35: tri(c, SOLE, (720, 260), (640, 480), (710, 480), (650, 700), (810, 420), (735, 420), (790, 260))
    col(c, "#8FD0F0"); c.set_line_width(6); R = Random(2)
    for i in range(46): x = R.randint(-60, W); y = (R.randint(0, 1100) + t * 900) % 1150; c.move_to(x, y); c.line_to(x - 14, y + 56); c.stroke()
    rett(c, -400, 940, W + 800, 900, "#22355C")


def monumento(nome):
    def f(c, t): rett(c, -400, -400, W + 800, 2000, INK if nome != "citta" else "#8FD0CB"); c.save(); c.translate(540, 1075); c.scale(1.12, 1.12); c.translate(-540, -886); SCENE[nome](c, t); c.restore(); rett(c, -400, 1060, W + 800, 900, INK if nome != "citta" else MARE)
    return f


ALTRI = dict(aeroporto=aeroporto, stazione=stazione, ospedale=ospedale, supermercato=supermercato, ufficio=ufficio, biblioteca=biblioteca, palestra=palestra, piscina=piscina, lunapark=lunapark, campagna=campagna, cantiere=cantiere, vulcano=vulcano, giungla=giungla, savana=savana, lago=lago, porto=porto,
             parigi=parigi, londra=londra, newyork=newyork, giappone=giappone, venezia=venezia, castello=castello, cucina=cucina, cielo=cielo, discoteca=discoteca, chiesa=chiesa, borgo=borgo, temporale=temporale, ponte=monumento("citta"), arco=monumento("arco_calmo"), roma=monumento("colosseo"))
FASCE = dict(aeroporto="#1D3B73", stazione="#33405C", ospedale="#0B4A57", supermercato="#8A3B12", ufficio="#0B4A57", biblioteca="#5E1238", palestra=INK, piscina="#0F6A78", lunapark="#2E1D63", campagna="#1E5A44", cantiere="#8A3B12", vulcano="#5E1238", giungla="#1E5A44", savana="#8A3B12", lago="#1D3B73", porto=MARE,
             parigi="#7A2348", londra="#33405C", newyork=INK, giappone="#7A2348", venezia="#0F6A78", castello="#1D3B73", cucina="#0F6A78", cielo="#1D3B73", discoteca="#2E1D63", chiesa="#5E1238", borgo="#8A3B12", temporale=INK, ponte="#0F6A78", arco=INK, roma=INK)
PAROLE = [("temporale", "temporal maltempo pioggia piogge fulmin grandin tempesta"), ("vulcano", "vulcan eruzion etna vesuvio stromboli"), ("giungla", "giungla amazzon tropical foresta gorilla scimmi pappagall"), ("savana", "savana leone leoni giraff zebr elefant rinoceront ippopotam safari africa kenya"), ("aeroporto", "aeroport atterrag decoll passegger bagagl"), ("cielo", "aereo aerei volo voli turbolenz paracadut elicotter mongolfier aquilon"),
          ("stazione", "stazion treno treni ferrovi metro binari"), ("ospedale", "ospedal medic infermier paziente chirurg pronto ambulanz"), ("supermercato", "supermercat negozi saldi spesa scaffal acquist prezzi"), ("palestra", "palestra pesi muscol yoga boxe pugil judo karate ginnast"), ("piscina", "piscin nuot tuff pallanuot"), ("lunapark", "lunapark giostr ruota mirabilandia gardaland fiabilandia"),
          ("discoteca", "discotec dj notte-rosa ballo ballare techno"), ("biblioteca", "bibliotec libro libri romanz scrittor scrittric lettur"), ("castello", "castell rocca medieval cavalier principe principess drago torre re regina sovran"), ("chiesa", "chiesa duomo cattedral basilic messa campan"), ("campagna", "campagn contadin agricol trattor mucca pecor vendemmi fattoria galline cinghial"), ("cantiere", "cantier costruzion costruir operai lavori gru ristruttur"),
          ("ufficio", "ufficio lavoro impiegat azienda manager colleghi stipendi assunzion"), ("cucina", "cucina ricett forno torta uova panettone frittata"), ("lago", "lago laghi laghetto fiume fiumi fenicotter stagn anatr cign"), ("porto", "porto= porti= pescator molo darsena traghett faro"), ("giappone", "giappon tokyo osaka kyoto cina cines pechino corea seul seoul"), ("parigi", "parigi francia francese= francesi="), ("londra", "londra ingles inghilterra britannic"), ("newyork", "york stati uniti usa americ manhattan california washington"),
          ("venezia", "venezia venezian gondol laguna"), ("roma", "roma= romani= romano= romana= romane= colosseo campidoglio capitale"), ("ponte", "tiberio ponte ponti"), ("arco", "augusto centro storico romagnol"), ("borgo", "borgo paese villaggio quartier santarcangelo montefiore verucchio gradara via vie")]
DI_CASA = {"rimini": ["ponte", "arco", "borgo", "porto"], "italia": ["borgo", "citta", "roma", "campagna"], "mondo": ["citta", "newyork", "cielo", "raggi"], "curiosita": ["raggi", "citta", "casa", "borgo"]}
