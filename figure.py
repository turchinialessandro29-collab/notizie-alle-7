"""Figure disegnate (Fluent Emoji Flat, Microsoft, licenza MIT): ogni forma passa dal pennello, quindi prende lo stile del giorno."""
import gzip, json, random
from pathlib import Path
import stili

_d = json.loads(gzip.decompress((Path(__file__).resolve().parent / "figure.dat").read_bytes()))
FIGURE, EMOJI = _d["figure"], _d["emoji"]
PERSONE = ("man-", "woman-", "person-", "baby", "singer", "judge", "student", "teacher", "health-worker", "firefighter", "astronaut", "detective", "ninja", "older-", "old-", "people-", "guard", "farmer", "mechanic", "pilot", "cook", "scientist", "technologist", "artist", "police-officer", "prince", "santa", "skier", "snowboarder", "clapping", "raised-", "flexed", "handshake")
PELLE, OMBRA, PELO = {"#ffc83d"}, {"#f1a11e", "#d67d00"}, {"#fcb100", "#ed9200", "#fdbb11", "#f59f00"}


# persone disegnate dal programma, ogni volta diverse: la funzione che le disegna la mette video.py
GENTE = {"gente", "gente-lui", "gente-lei", "gente-gruppo"}
disegna_gente = None


def esiste(k):
    return k in FIGURE or k in GENTE


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def nome(e):
    """Da emoji a figura (senza variante di pelle)."""
    e = "".join(x for x in (e or "").strip() if ord(x) not in (0xFE0F,) and not 0x1F3FB <= ord(x) <= 0x1F3FF)
    return EMOJI.get(e)


def disegna(c, chi, x, y, lato, rot=0, specchio=False, sy=1, tipo=0):
    """Figura centrata in x, y. tipo: da questo numero dipendono pelle e capelli delle persone."""
    if chi in GENTE:
        if disegna_gente and lato >= 4: disegna_gente(c, chi, x, y, lato, rot, specchio, sy, tipo)
        return
    f = FIGURE.get(chi)
    if not f or lato < 4: return
    umano = chi.startswith(PERSONE); r = random.Random(stili.oggi.get("seme", 1) * 97 + tipo * 13 + len(chi)); pelle = r.choice(stili.PELLI); pelo = r.choice(stili.CAPELLI); q = lato / 320
    for colore, a, linea, d in f:
        if umano: colore = pelle[0] if colore in PELLE else pelle[1] if colore in OMBRA else pelo if colore in PELO else colore
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(-q if specchio else q, q * sy); c.translate(-160, -160); c.new_path(); i = 0
        while i < len(d):
            k = d[i]
            if k == 0: c.move_to(d[i + 1], d[i + 2]); i += 3
            elif k == 1: c.line_to(d[i + 1], d[i + 2]); i += 3
            elif k == 2: c.curve_to(*d[i + 1:i + 7]); i += 7
            else: c.close_path(); i += 1
        c.restore()
        c.colore(*_rgb(colore), a) if hasattr(c, "colore") else c.set_source_rgba(*_rgb(colore), a)
        if linea: c.set_line_width(linea * 10 * q); c.set_line_cap(1); c.stroke()
        else: c.fill()
