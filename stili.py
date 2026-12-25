"""Ogni giorno, e per ogni video, un aspetto diverso: tecnica dei disegni, colori, carattere, scritte, forme, animazioni, transizioni, musica."""
import colorsys, math, random
from datetime import date
import cairo

# Tecniche di disegno: tutte le illustrazioni si ridisegnano da sole in questi modi
TECNICHE = ["fumetto", "neon", "carta", "pixel", "schizzo", "piatto", "vetrata", "inchiostro"]
# nome, giallo, corallo, mare, blu scuro, chiaro, giro di tinta, saturazione, schiarita
TAVOLOZZE = [("riviera", "#FFC02E", "#F0523A", "#12808F", "#14233F", "#FFF9EC", 0, 1, 0), ("ghiacciolo", "#FF9FCB", "#FF4F8B", "#4B4ACF", "#22124F", "#FFF6FB", 300, 1, .03), ("giungla", "#D7F04A", "#FF7A1A", "#127A4B", "#0D2B22", "#FAFFEC", 65, 1, 0),
             ("tramonto", "#FFB347", "#E8345E", "#8A2C7D", "#2B1036", "#FFF3E4", 285, 1.05, 0), ("menta", "#8EF0C8", "#FF6B6B", "#1C7FB8", "#0C2A45", "#F3FFFB", 25, .85, .05), ("anni 70", "#F2B632", "#C8553D", "#588157", "#2F2A25", "#FBF1DC", 350, .75, 0),
             ("elettrico", "#F5FF3D", "#FF2E63", "#3D3DF5", "#0E0E3A", "#F8F8FF", 215, 1.2, 0), ("caramella", "#FFD6F2", "#FF5D8F", "#00A5A5", "#3A1846", "#FFFBFF", 130, .9, .05), ("arancia", "#FFD166", "#FF5400", "#0077B6", "#03045E", "#FFFDF5", 180, 1, 0)]
CARATTERI = [("Anton-Regular.ttf", 1), ("Bangers.ttf", 1.0), ("LilitaOne.ttf", .84), ("BebasNeue.ttf", 1.0), ("TitanOne.ttf", .78), ("PassionOne.ttf", .84), ("LuckiestGuy.ttf", .84)]
SCRITTE = ["riquadro", "contorno", "sottolinea", "onda", "timbro"]
BORDI = ["dritto", "onde", "zigzag", "diagonale", "tendone", "gradini"]
MOTI = ["colpo", "altalena", "scatto", "molleggio", "deriva"]
TRANSIZIONI = ["ombrellone", "cerchio", "strisce", "mattoncini", "sipario", "diagonale", "stella"]
ENTRATE = ["fontana", "esplosione", "pioggia", "spirale"]
RITMI = ["dance", "funk", "lofi", "ska"]
VIDEO = ["rimini", "italia", "mondo", "curiosita", "intervista"]
PELLI = [("#DE9A6C", "#C97F55"), ("#F3C6A0", "#DFA57C"), ("#8A5636", "#6F4228"), ("#B97A4E", "#9C6139"), ("#5F3B28", "#4A2C1D"), ("#EBB48A", "#D39669")]
CAPELLI = ["#4A2F24", "#1F1A1A", "#C98B3A", "#A8452B", "#D9D4CC", "#7A4A2A", "#E8C46A"]
# le IA intervistate: nome, donna, forma, voce, tono
CAST = [("Ugo", False, "monitor", "it-IT-GiuseppeMultilingualNeural", "+18Hz"), ("Gina", True, "lavatrice", "it-IT-IsabellaNeural", "+12Hz"), ("Tino", False, "tostapane", "it-IT-DiegoNeural", "+30Hz"), ("Ada", True, "telefono", "en-US-AvaMultilingualNeural", "+15Hz"),
        ("Pippo", False, "latta", "it-IT-GiuseppeMultilingualNeural", "-18Hz"), ("Olga", True, "sfera", "en-US-EmmaMultilingualNeural", "-10Hz"), ("Birillo", False, "aspirapolvere", "en-US-AndrewMultilingualNeural", "+25Hz"), ("Zelda", True, "frigo", "it-IT-ElsaNeural", "+5Hz"),
        ("Carmela", True, "moka", "it-IT-ElsaNeural", "-12Hz"), ("Rocco", False, "semaforo", "it-IT-DiegoNeural", "-20Hz"), ("Nilla", True, "radio", "it-IT-IsabellaNeural", "+28Hz"), ("Gino", False, "microonde", "en-US-AndrewMultilingualNeural", "-8Hz"),
        ("Berta", True, "sveglia", "en-US-EmmaMultilingualNeural", "+30Hz"), ("Elio", False, "ventilatore", "it-IT-GiuseppeMultilingualNeural", "+35Hz"), ("Wanda", True, "stampante", "en-US-AvaMultilingualNeural", "-12Hz"), ("Lucio", False, "lampada", "it-IT-DiegoNeural", "+10Hz")]
ANIMALI = ["gatto", "cane", "pinguino", "gufo", "polpo", "orso", "rana", "coniglio"]
EMOJI_ANIMALI = {"🐱": "gatto", "🐈": "gatto", "🐶": "cane", "🐕": "cane", "🐧": "pinguino", "🦉": "gufo", "🐦": "gufo", "🐙": "polpo", "🐻": "orso", "🐼": "orso", "🐸": "rana", "🐰": "coniglio", "🐇": "coniglio"}
FERMI = {"#C4364A", "#DE9A6C", "#C97F55", "#D98A5E", "#B86B45", "#4A2F24", "#7A2B22", "#1E8A56", "#D93A2F"} | {x for p in PELLI for x in p} | set(CAPELLI)   # pelle, capelli, bandiera
BASE = ("#FFC02E", "#F0523A", "#12808F", "#14233F", "#FFF9EC")
oggi = {}


GIACCHE = ["#F0523A", "#12808F", "#5B3FA0", "#FFC02E", "#1E7A4C", "#E2527F", "#2F5BD0", "#46557A"]


def umano(seme, donna=None):
    """Una persona inventata, diversa per ogni numero."""
    r = random.Random(seme * 7919 + 13); d = r.random() < .5 if donna is None else donna
    return dict(donna=d, pelle=r.choice(PELLI), capelli=r.choice(CAPELLI), taglio=r.choice([0, 1, 2, 3] if d else [0, 0, 1, 3, 4, 5]), giacca=r.choice(GIACCHE), collo=r.choice(["cravatta", "papillon", "maglia", "sciarpa", "collana" if d else "bretelle"]),
                occhiali=r.choice(["", "", "tondi", "quadri", "sole"]), extra=r.choice(["", "", "orecchini", "cappello", "cuffie", "fiore"] if d else ["", "", "baffi", "barba", "cappello", "cuffie"]))


def imposta(giorno, video):
    """Passi diversi per ogni elemento: da un giorno all'altro cambia tutto, e i video dello stesso giorno sono diversi tra loro."""
    g = giorno.toordinal() if isinstance(giorno, date) else int(giorno); v = VIDEO.index(video) if video in VIDEO else 0
    prendi = lambda lista, passo, scarto: lista[(g * passo + v * scarto) % len(lista)]
    oggi.clear(); oggi.update(tecnica=prendi(TECNICHE, 3, 1), tavolozza=prendi(TAVOLOZZE, 2, 4), carattere=prendi(CARATTERI, 3, 2), scritte=prendi(SCRITTE, 2, 1), bordo=prendi(BORDI, 1, 1), moto=prendi(MOTI, 3, 2),
                              transizione=prendi(TRANSIZIONI, 2, 3), entrata=prendi(ENTRATE, 1, 1), ritmo=prendi(RITMI, 1, 1), specchio=(g + v) % 2 == 1)
    c = random.Random(g * 31 + v); donna = (g // 2 + v) % 2 == 0
    oggi.update(seme=g * 31 + v, animale=prendi(ANIMALI, 3, 1), ia=CAST[(g * 3) % len(CAST)], persona=dict(donna=donna, pelle=PELLI[(g * 5 + v) % len(PELLI)], capelli=CAPELLI[(g * 3 + v) % len(CAPELLI)], taglio=(g % 4 if donna else [0, 3, 4, 1, 5][g % 5]), giacca=GIACCHE[g * 3 % 8],
                collo=["cravatta", "papillon", "maglia", "sciarpa", "collana" if donna else "bretelle"][(g * 3) % 5], occhiali=["", "tondi", "", "quadri", "sole"][g * 2 % 5], extra=(["", "orecchini", "cappello", "cuffie", "fiore"] if donna else ["", "baffi", "barba", "cappello", "cuffie"])[g * 2 % 5]))
    _tinte.clear()
    return oggi


_tinte = {}


def tinta(h):
    """Colore del giorno corrispondente a un colore base delle illustrazioni."""
    if h in _tinte: return _tinte[h]
    r = tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    if oggi and h not in FERMI:
        n = oggi["tavolozza"]
        if h in BASE: r = tuple(int(n[1 + BASE.index(h)][i:i + 2], 16) / 255 for i in (1, 3, 5))
        else:
            q, l, s = colorsys.rgb_to_hls(*r); lum = .3 * r[0] + .59 * r[1] + .11 * r[2]
            r = colorsys.hls_to_rgb((q + n[6] / 360) % 1, min(1, l + n[8]), min(1, s * n[7])); dopo = .3 * r[0] + .59 * r[1] + .11 * r[2]
            r = tuple(max(0, min(1, x + (lum - dopo) * .8)) for x in r)                # stessa luminosità: le scritte restano leggibili
    _tinte[h] = r
    return r


class Penna(cairo.Context):
    """Un pennello che sa cambiare tecnica: ogni forma riempita viene ridisegnata nello stile del giorno."""
    tecnica, tempo, _rgba = None, 0, (0, 0, 0, 1)

    def colore(self, r, g, b, a):
        self._rgba = (r, g, b, a); self.set_source_rgba(r, g, b, a)

    def _segno(self, rgba, largo):
        self.save(); self.set_source_rgba(*rgba); self.set_line_width(largo); self.set_line_join(cairo.LINE_JOIN_ROUND); self.set_dash([]); super().stroke_preserve(); self.restore()

    def fill(self):
        k = self.tecnica; r, g, b, a = self._rgba
        if not k or k in ("piatto", "pixel") or a < .9 or self.get_operator() != cairo.OPERATOR_OVER:
            super().fill(); return
        ink = tinta("#14233F"); x0, y0, x1, y1 = self.path_extents(); grande = x1 - x0 > 1000; piccolo = min(x1 - x0, y1 - y0) < 16
        if k == "fumetto":
            super().fill_preserve(); self._segno((*ink, 1), 3 if piccolo else 8)
        elif k == "neon":
            self.save(); self.set_source_rgba(ink[0] * .55 + r * .07, ink[1] * .55 + g * .07, ink[2] * .55 + b * .07, 1); super().fill_preserve(); self.restore()
            m = max(r, g, b, .01); v = [min(1, .25 + .9 * c / m) for c in (r, g, b)]
            if not grande:
                if not piccolo: self._segno((*v, .16), 26); self._segno((*v, .3), 14)
                self._segno((*v, 1), 3 if piccolo else 6)
        elif k == "carta":
            if not grande and not piccolo:
                p = self.copy_path(); self.save(); self.new_path(); self.translate(9, 12); self.append_path(p); self.set_source_rgba(0, 0, 0, .28); super().fill(); self.restore(); self.append_path(p)
                self._segno((1, 1, 1, 1), 13)
            self.set_source_rgba(r, g, b, a); super().fill_preserve()
        elif k == "schizzo":
            n = int(self.tempo * 7); q = .82; self.save(); self.set_source_rgba(r * q + 1 - q, g * q + 1 - q, b * q + 1 - q, 1); super().fill_preserve(); self.restore(); p = self.copy_path(); self.new_path()
            for j in range(1 if piccolo else 2):          # tratto a matita che trema, come un cartone fatto a mano
                s = n * 12.9 + j * 5.3 + x0 * .13 + y0 * .07; self.save(); self.translate((x0 + x1) / 2, (y0 + y1) / 2); self.rotate(.011 * math.sin(s * 3.1)); self.translate(-(x0 + x1) / 2 + 5 * math.sin(s), -(y0 + y1) / 2 + 5 * math.cos(s * 1.7))
                self.append_path(p); self._segno((*ink, .9), 3 if piccolo else 5); self.new_path(); self.restore()
            self.append_path(p)
        elif k == "vetrata":
            self.save(); f = cairo.LinearGradient(x0, y0, x1, y1); f.add_color_stop_rgb(0, *[min(1, c * 1.28 + .07) for c in (r, g, b)]); f.add_color_stop_rgb(1, *[c * .74 for c in (r, g, b)]); self.set_source(f); super().fill_preserve(); self.restore()
            if not piccolo: self._segno((*ink, 1), 13)
            if not piccolo: self._segno((*tinta("#FFC02E"), 1), 3)
        elif k == "inchiostro":                            # stampa a due colori con retino
            l = .3 * r + .59 * g + .11 * b; c1, c2 = ink, tinta("#F0523A"); ch = tinta("#FFF9EC"); q = [ch, tuple(.55 * x + .45 * y for x, y in zip(c2, ch)), c2, c1][0 if l > .78 else 1 if l > .58 else 2 if l > .2 else 3]
            self.save(); self.set_source_rgba(*q, 1); super().fill_preserve(); self.restore()
            if not grande: self._segno((*ink, 1), 3 if piccolo else 6)
        self.new_path()
