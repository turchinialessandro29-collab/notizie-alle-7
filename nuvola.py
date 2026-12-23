"""NOTIZIE ALLE 7 - crea ogni mattina i video di Rimini e dell'Italia e prepara l'app per il telefono."""
import json, os, shutil, subprocess, sys, tempfile, traceback, urllib.request
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import notizie as N
import video as V

GIORNI = "lunedì martedì mercoledì giovedì venerdì sabato domenica".split()
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
NUMERI = {1: "una notizia", 2: "due notizie", 3: "tre notizie", 4: "quattro notizie", 5: "cinque notizie"}


def log(m):
    print(f"{datetime.now():%H:%M:%S}  {m}", flush=True)


def voce_edge(testo, cfg, base):
    import asyncio, edge_tts
    p = base.with_suffix(".mp3")
    asyncio.run(asyncio.wait_for(edge_tts.Communicate(testo, cfg["voce"], rate=cfg["velocita_voce"]).save(str(p)), 60))
    return p


def voce_piper(testo, cfg, base):
    """Voce italiana libera (Piper), scaricata solo se la prima non risponde."""
    d, nome = Path(tempfile.gettempdir()) / "voci-piper", "it_IT-paola-medium"
    if not (d / f"{nome}.onnx").exists():
        d.mkdir(exist_ok=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "piper-tts"], check=True, timeout=300)
        subprocess.run([sys.executable, "-m", "piper.download_voices", nome, "--download-dir", str(d)], check=True, timeout=300)
    p, t = base.with_suffix(".wav"), base.with_suffix(".txt")
    t.write_text(testo, encoding="utf-8")
    subprocess.run([sys.executable, "-m", "piper", "-m", nome, "--data-dir", str(d), "--length-scale", "0.9", "-i", str(t), "-f", str(p)], check=True, timeout=120)
    return p


class Voce:
    def __init__(self, cfg, tmp):
        self.cfg, self.tmp, self.k = cfg, Path(tmp), 0
        self.motori = [("voce naturale", voce_edge), ("voce di riserva", voce_piper)] if cfg["voce"] else []

    def __call__(self, testo):
        self.k += 1
        while self.motori:
            nome, f = self.motori[0]
            try:
                return V.leggi_audio(f(testo, self.cfg, self.tmp / f"voce{self.k}"))
            except Exception as e:
                log(f"  {nome} non disponibile ({type(e).__name__}: {str(e)[:120]})"); self.motori.pop(0)
        return None


def per_voce(t):
    for a, b in (("«", ""), ("»", ""), ("“", ""), ("”", ""), (" - ", ", "), (" – ", ", ")):
        t = t.replace(a, b)
    return t


def illustrazione(s, zona):
    if s.triste and s.cat in ("eventi", "spettacolo", "sport", "calcio", "mare"):
        return "cronaca" if zona == "rimini" else "colosseo"      # niente fuochi d'artificio su un lutto
    return "colosseo" if zona == "italia" and s.cat == "cronaca" else s.cat


def copione(scelte, cfg, zona, voce, oggi):
    z = cfg["zone"][zona]; luogo = z["luogo"]
    data = f"{GIORNI[oggi.weekday()]} {oggi.day} {MESI[oggi.month - 1]}"

    def durata(a, testo, minimo):
        return max(minimo, len(a) / V.SR if a is not None else len(testo) / 15)
    quante = NUMERI.get(len(scelte), f"{len(scelte)} notizie"); audio = lambda a, t: [(a, t)] if a is not None else []
    a = voce(f"{luogo}, {data}: {quante} di cui si parla adesso.")
    scene = [dict(tipo="apertura", righe=[(luogo.upper() + ",", 170), ("COSA SUCCEDE?", 150)], data=data[0].upper() + data[1:],
                  sotto=quante[0].upper() + quante[1:] + ", fonti a confronto", audio=audio(a, .1), durata=durata(a, "", 2.6) + .5)]
    for i, s in enumerate(scelte):
        a = voce(per_voce(s.titolo) + "."); dt = durata(a, s.titolo, 2)
        b = voce(per_voce(s.testo)) if s.testo else None; db = durata(b, s.testo, 0) if s.testo else 1.5
        inizio = .5 + dt
        scene.append(dict(tipo="notizia", storia=s, disegno=illustrazione(s, zona), canale=z["canale"], indice=i, quante=len(scelte), voce_titolo=dt,
                          inizio_testo=inizio, durata=inizio + db + .7, audio=audio(a, .35) + audio(b, inizio)))
    a = voce("E tu, cosa ne pensi? Scrivilo nei commenti.")
    scene.append(dict(tipo="chiusura", profilo=cfg["profilo_social"], fonti=sorted({f for s in scelte for f in s.fonti}), audio=audio(a, .15), durata=durata(a, "", 2.6) + .9))
    for S in scene:
        S["zona"] = zona
    return scene, data


def testo_post(scelte, data, z):
    r = [f"{z['luogo']}, cosa succede? Le notizie di {data} 👇", ""]
    r += [f"{i}. {s.titolo} (fonti: {', '.join(s.fonti)})" for i, s in enumerate(scelte, 1)]
    return "\n".join(r + ["", "E tu, cosa ne pensi? Scrivilo nei commenti 💬", "", z["hashtag"]])


def crea_zona(zona, cfg, storico, uscita, scaricatore=N.scarica, adesso=None):
    adesso = adesso or datetime.now(timezone.utc); oggi = adesso.astimezone(); g = f"{oggi:%Y-%m-%d}"; z = cfg["zone"][zona]
    log(f"=== {z['luogo']}: leggo le notizie")
    trovate, attive = N.raccogli({**cfg, "fonti": z["fonti"]}, log, scaricatore, adesso)
    if not attive:
        raise RuntimeError("nessuna fonte raggiungibile")
    st = storico.setdefault(zona, {})
    scelte, storie = N.scegli(trovate, cfg, [l for k, v in st.items() if k != g for l in v], adesso, zona)
    if not scelte:
        raise RuntimeError("nessuna notizia adatta")
    for s in scelte:
        log(f"  SCELTA ({s.conferme} testate): {s.titolo}")
    with tempfile.TemporaryDirectory() as tmp:
        scene, data = copione(scelte, cfg, zona, Voce(cfg, tmp), oggi)
        log(f"Creo il video ({sum(S['durata'] for S in scene):.0f} secondi)")
        V.crea(scene, uscita / f"{zona}.mp4", tmp, cfg["musica"])
    subprocess.run([V.ffmpeg(), "-y", "-v", "error", "-ss", "1.5", "-i", str(uscita / f"{zona}.mp4"), "-frames:v", "1", "-vf", "scale=720:-1", "-q:v", "4", str(uscita / f"{zona}.jpg")], check=True)
    st[g] = [n.link for s in scelte for n in s.articoli]
    storico[zona] = dict(sorted(st.items())[-7:])
    return dict(giorno=g, data=data, ora=f"{oggi:%H:%M}", versione=int(adesso.timestamp()), post=testo_post(scelte, data, z), fonti_lette=sorted(attive),
                fonti_mancate=sorted({f["nome"] for f in z["fonti"]} - attive),
                notizie=[dict(titolo=s.titolo, conferme=s.conferme, differenze=s.discordanze,
                              articoli=[dict(fonte=n.fonte, titolo=n.titolo, link=n.link) for n in s.articoli]) for s in scelte])


def recupera(zona, uscita):
    """Se oggi una zona non riesce, l'app tiene il suo ultimo video buono."""
    rep = os.environ.get("GITHUB_REPOSITORY", "")
    if "/" not in rep:
        return None
    u, r = rep.split("/"); base = f"https://{u}.github.io/" + ("" if r.lower() == f"{u}.github.io".lower() else r + "/")
    try:
        dati = json.loads(urllib.request.urlopen(base + "dati.json", timeout=20).read())[zona]
        for est in ("mp4", "jpg"):
            (uscita / f"{zona}.{est}").write_bytes(urllib.request.urlopen(f"{base}{zona}.{est}", timeout=60).read())
        return dati
    except Exception:
        return None


def principale(scaricatore=N.scarica, adesso=None):
    cfg = json.loads((QUI / "config.json").read_text(encoding="utf-8-sig")); fs = QUI / "storico.json"
    storico = json.loads(fs.read_text(encoding="utf-8")) if fs.exists() else {}
    uscita = QUI / "pubblica"; shutil.rmtree(uscita, ignore_errors=True); shutil.copytree(QUI / "sito", uscita)
    shutil.copy(QUI / "font" / "Anton-Regular.ttf", uscita); shutil.copy(QUI / "font" / "FiraSans-Medium.ttf", uscita)
    dati, riuscite = {}, 0
    for zona in cfg["zone"]:
        try:
            dati[zona] = crea_zona(zona, cfg, storico, uscita, scaricatore, adesso); riuscite += 1
        except Exception as e:
            log(f"ERRORE {zona}: {e}"); traceback.print_exc()
            dati[zona] = recupera(zona, uscita)
    dati["repo"] = os.environ.get("GITHUB_REPOSITORY", "")
    (uscita / "dati.json").write_text(json.dumps(dati, ensure_ascii=False), encoding="utf-8")
    fs.write_text(json.dumps(storico, indent=1), encoding="utf-8")
    if not riuscite:
        sys.exit("Nessun video creato oggi: leggi gli errori qui sopra.")
    log("FATTO")


if __name__ == "__main__":
    principale()
