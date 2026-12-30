"""MA DAI! - crea ogni mattina i video di Rimini, Italia e Mondo e prepara l'app per il telefono."""
import json, os, shutil, subprocess, sys, tempfile, traceback, urllib.request
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import notizie as N
import scrittore as S
import regia, varieta as A
import stili
import video as V

GIORNI = "lunedì martedì mercoledì giovedì venerdì sabato domenica".split()
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()


def log(m):
    print(f"{datetime.now():%H:%M:%S}  {m}", flush=True)


def tempi(testo, segni, durata):
    """A che secondo viene detta ogni parola. segni = [(parola, inizio)] dalla voce; se mancano si stima."""
    toks = testo.split(); norm = lambda x: "".join(c for c in N.piatto(x) if c.isalnum()); lung = [max(1, len(norm(p))) for p in toks]
    if segni:
        flusso = "".join(norm(p) for p in toks); px, py, k = [], [], 0
        for w, t in segni:
            q = norm(w); j = flusso.find(q, k) if q else -1
            if 0 <= j <= k + 25: px.append(j); py.append(t); k = j + len(q)
        if len(px) >= max(2, len(segni) * .6):
            pos = V.np.cumsum([0] + [len(norm(p)) for p in toks][:-1]); px.append(len(flusso)); py.append(durata)
            return [(p, float(V.np.interp(x, px, py))) for p, x in zip(toks, pos)]
    peso = [l + 2 + (7 if p[-1] in ".!?" else 3 if p[-1] in ",:" else 0) for p, l in zip(toks, lung)]; tot = sum(peso); q, out = 0, []
    for p, w in zip(toks, peso): out.append((p, q / tot * durata)); q += w
    return out


def voce_edge(testo, cfg, base, nome=None):
    import asyncio, edge_tts
    p, segni = base.with_suffix(".mp3"), []

    async def vai():
        with open(p, "wb") as f:
            async for x in edge_tts.Communicate(testo, nome or cfg["voce"], rate=cfg["velocita_voce"], pitch=cfg.get("tono", "+0Hz"), boundary="WordBoundary").stream():
                if x["type"] == "audio": f.write(x["data"])
                elif x["type"] == "WordBoundary": segni.append((x["text"], x["offset"] / 1e7))
    asyncio.run(asyncio.wait_for(vai(), 60))
    return p, segni


def voce_piper(testo, cfg, base):
    """Voce italiana libera (Piper), scaricata solo se le altre non rispondono."""
    d, nome = Path(tempfile.gettempdir()) / "voci-piper", "it_IT-paola-medium"
    if not (d / f"{nome}.onnx").exists():
        d.mkdir(exist_ok=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "piper-tts"], check=True, timeout=300)
        subprocess.run([sys.executable, "-m", "piper.download_voices", nome, "--download-dir", str(d)], check=True, timeout=300)
    p, t = base.with_suffix(".wav"), base.with_suffix(".txt"); t.write_text(testo, encoding="utf-8")
    subprocess.run([sys.executable, "-m", "piper", "-m", nome, "--data-dir", str(d), "--length-scale", "0.9", "-i", str(t), "-f", str(p)], check=True, timeout=120)
    return p, []


class Voce:
    def __init__(self, cfg, tmp):
        self.cfg, self.tmp, self.k = cfg, Path(tmp), 0; nomi = list(dict.fromkeys([cfg["voce"], "it-IT-IsabellaNeural"]))
        self.motori = [(n, lambda t, c, b, n=n: voce_edge(t, c, b, n)) for n in nomi] + [("voce di riserva", voce_piper)] if cfg["voce"] else []

    def __call__(self, testo):
        """(audio o None, [(parola, inizio)], durata)"""
        self.k += 1
        while self.motori:
            nome, f = self.motori[0]
            for prova in range(2):
                try:
                    p, segni = f(testo, self.cfg, self.tmp / f"voce{self.k}"); a, tolto = V.leggi_audio(p); d = len(a) / V.SR
                    return a, tempi(testo, [(w, max(0, t - tolto)) for w, t in segni], d), d
                except Exception as e:
                    log(f"  {nome} non risponde ({type(e).__name__}: {str(e)[:100]})")
            self.motori.pop(0)
        d = len(testo) / 15.5
        return None, tempi(testo, [], d), d

    @property
    def usata(self):
        return self.motori[0][0] if self.motori else "nessuna"


VARIANTI = {"scienza": "mondo", "eventi": "mare", "cinema": "eventi", "calcio": "sport"}   # se due storie hanno lo stesso tema


def bestia(emoji, i):
    """L'animale della storia: quello dell'emoji se c'è, altrimenti uno sempre diverso."""
    return stili.EMOJI_ANIMALI.get(emoji) or stili.ANIMALI[(stili.oggi.get("seme", 0) + i * 3) % len(stili.ANIMALI)]


def protagonista(quadri, riserva="sparkles"):
    ff = [f for q in quadri for _, f in q["figure"]]
    return next((f for f in ff if f not in regia.ATTREZZI), ff[0] if ff else riserva)


def copione(storie, gancio, domanda, cfg, zona, canale, voce):
    """storie: [dict(battute, tag, immagini, serio)]. Ogni frase diventa un'inquadratura con quello che viene detto."""
    scene = []

    def scena(testi, anticipo, coda, immagini=None, riserva="sparkles", generale=None, **k):
        a, parole, d = voce(" ".join(testi)); parole = [(p, t + anticipo) for p, t in parole]; inizi, i = [], 0
        for t in testi: inizi.append(parole[min(i, len(parole) - 1)][1]); i += len(t.split())
        qq = regia.monta(testi, parole, inizi, immagini, zona, k.get("serio", False), riserva, generale)
        s = dict(k, zona=zona, canale=canale, parole=parole, frasi=inizi, audio=[(a, anticipo)] if a is not None else [], durata=anticipo + d + coda, quadri=qq); scene.append(s); return s
    forte = storie[-1]; anteprima = regia.monta(forte["battute"], [(p, 0) for b in forte["battute"] for p in b.split()], [0] * len(forte["battute"]), forte.get("immagini"), zona)
    s = scena([gancio], .05, .2, tipo="apertura", riserva=protagonista(anteprima), generale=gancio + " " + " ".join(forte["battute"]), immagini=(forte.get("immagini") or [])[:1])
    s["quadri"][0]["da"] = -1; s["quadri"][0]["figure"][0] = (-.4, s["quadri"][0]["figure"][0][1])                     # il primo fotogramma e gia pieno
    fine = []
    for i, x in enumerate(storie):
        s = scena(x["battute"], .2, .22, immagini=x.get("immagini"), tipo="storia", serio=x.get("serio", False), tag=x["tag"], numero=len(storie) - i, passo=i, tot=len(storie))
        if not x.get("serio"): fine.append(protagonista(s["quadri"]))
    scena([domanda], .15, 1.0, tipo="chiusura", profilo=cfg["profilo_social"], emojis=list(dict.fromkeys(fine)))
    return scene


def testo_post(scelte, gancio, domanda, cfg, z):
    r = [f"{gancio} 👀", ""] + [f"{x['emoji'] or '📌'} {x['tag']}" for x in scelte] + ["", f"{domanda} 💬", "", z["hashtag"]]
    if cfg["fonti_nel_testo"]:
        r += ["", "Fonti: " + ", ".join(sorted({x["storia"].scelta.fonte for x in scelte}))]
    return "\n".join(r)


FATTE = []      # zone gia pronte oggi: le loro storie non si ripetono nelle altre


def crea_zona(zona, cfg, storico, uscita, scaricatore=N.scarica, adesso=None):
    adesso = adesso or datetime.now(timezone.utc); oggi = adesso.astimezone(); g = f"{oggi:%Y-%m-%d}"; z = cfg["zone"][zona]
    log(f"=== {z['luogo']}: cerco storie")
    trovate, attive = N.raccogli({**cfg, "fonti": z["fonti"]}, log, scaricatore, adesso)
    if not attive:
        raise RuntimeError("nessuna fonte raggiungibile")
    st = storico.setdefault(zona, {})
    cand = N.candidate(trovate, cfg, [l for k, v in st.items() if k != g for l in v] + [l for q in cfg["zone"] if q != zona for l in storico.get(q, {}).get(g, []) if q in FATTE], adesso,
                       soglia=3 if zona == "italia" else 2, zona=zona)
    if len(cand) < 2:
        raise RuntimeError("troppo poche storie leggere oggi")
    for s in cand:
        log(f"  {s.punti:.1f} {s.etichetta}{' (fatto grosso)' if s.grossa else ''}: {s.titolo}")
    scelte, gancio, domanda, ia = S.scrivi(cand, cfg, zona, log)
    log("GANCIO: " + gancio)
    for x in scelte: log(f"  [{x['tag']}] " + " / ".join(x["battute"]))
    aspetto(zona, oggi)
    with tempfile.TemporaryDirectory() as tmp:
        voce = Voce(cfg, tmp); scene = copione([dict(battute=x["battute"], tag=x["tag"], immagini=x.get("immagini"), serio=x["storia"].seria) for x in scelte], gancio, domanda, cfg, zona, z["canale"], voce)
        log(f"Creo il video ({sum(x['durata'] for x in scene):.0f} secondi, voce: {voce.usata})")
        V.crea(scene, uscita / f"{zona}.mp4", tmp, cfg["musica"]); usata = voce.usata
    subprocess.run([V.ffmpeg(), "-y", "-v", "error", "-ss", "0.5", "-i", str(uscita / f"{zona}.mp4"), "-frames:v", "1", "-vf", "scale=720:-1", "-q:v", "4", str(uscita / f"{zona}.jpg")], check=True)
    st[g] = [n.link for x in scelte for n in x["storia"].articoli]
    storico[zona] = dict(sorted(st.items())[-14:])
    return dict(giorno=g, data=f"{GIORNI[oggi.weekday()]} {oggi.day} {MESI[oggi.month - 1]}", ora=f"{oggi:%H:%M}", versione=int(adesso.timestamp()), post=testo_post(scelte, gancio, domanda, cfg, z),
                voce=usata, ia=ia, fonti_lette=sorted(attive), fonti_mancate=sorted({f["nome"] for f in z["fonti"]} - attive),
                storie=[dict(testo=" ".join(x["battute"]), articoli=[dict(fonte=n.fonte, titolo=n.titolo, link=n.link) for n in x["storia"].articoli]) for x in scelte])


VOCI = [("it-IT-GiuseppeMultilingualNeural", "Giuseppe"), ("en-US-AvaMultilingualNeural", "Ava"), ("en-US-AndrewMultilingualNeural", "Andrew"), ("en-US-EmmaMultilingualNeural", "Emma"),
        ("en-US-BrianMultilingualNeural", "Brian"), ("it-IT-IsabellaNeural", "Isabella"), ("it-IT-DiegoNeural", "Diego")]


def prove_voce(cfg, uscita):
    """Pagina per ascoltare le voci e scegliere la preferita."""
    fatte = []
    for v, nome in VOCI:
        try:
            p, _ = voce_edge("Senti questa: quando hai il raffreddore, la colpa dei sapori spariti è del naso, non della lingua. E tu, lo sapevi?", cfg, uscita / f"voce-{nome.lower()}", v)
            fatte.append(dict(nome=nome, codice=v, file=p.name, attuale=v == cfg["voce"]))
        except Exception as e:
            (uscita / f"voce-{nome.lower()}.mp3").unlink(missing_ok=True); log(f"  prova voce {nome} non riuscita ({type(e).__name__})")
    return fatte


def dati_base(oggi, adesso):
    return dict(giorno=f"{oggi:%Y-%m-%d}", data=f"{GIORNI[oggi.weekday()]} {oggi.day} {MESI[oggi.month - 1]}", ora=f"{oggi:%H:%M}", versione=int(adesso.timestamp()))


def aspetto(nome, oggi):
    s = stili.imposta(oggi.date(), nome); log("Aspetto di oggi: " + ", ".join([s["tecnica"], s["tavolozza"][0], s["carattere"][0][:-4], s["scritte"], s["bordo"], s["moto"], s["transizione"], s["ritmo"]]))


def salva(nome, scene, cfg, uscita, tmp, quando="0.5"):
    log(f"Creo il video ({sum(x['durata'] for x in scene):.0f} secondi)"); V.crea(scene, uscita / f"{nome}.mp4", tmp, cfg["musica"])
    subprocess.run([V.ffmpeg(), "-y", "-v", "error", "-ss", quando, "-i", str(uscita / f"{nome}.mp4"), "-frames:v", "1", "-vf", "scale=720:-1", "-q:v", "4", str(uscita / f"{nome}.jpg")], check=True)


def usati_prima(st, g):
    return {l for k, v in st.items() if k != g for l in v}


def crea_curiosita(cfg, storico, uscita, adesso=None, scarica=A.scarica_json):
    adesso = adesso or datetime.now(timezone.utc); oggi = adesso.astimezone(); st = storico.setdefault("curiosita", {}); g = f"{oggi:%Y-%m-%d}"; festa = A.festa(oggi.date())
    if festa:
        log(f"=== Oggi è festa: {festa['nome']}, cinque tradizioni"); fatti, gancio, domanda, nuove = festa["fatti"], festa["gancio"], festa["domanda"], 5
    else:
        log("=== Curiosità: cerco fatti strani e veri"); fatti, gancio, domanda, nuove = A.curiosita(cfg, oggi, usati_prima(st, g), log, scarica)
    log(f"GANCIO: {gancio} ({nuove} nuove, {len(fatti) - nuove} di riserva)")
    for x in fatti: log(f"  [{x['tag']}] " + " / ".join(x["battute"]))
    aspetto("curiosita", oggi)
    with tempfile.TemporaryDirectory() as tmp:
        voce = Voce(cfg, tmp); scene = copione(fatti, gancio, domanda, cfg, "curiosita", "5 TRADIZIONI, MA DAI!" if festa else cfg["canale_extra"], voce)
        salva("curiosita", scene, cfg, uscita, tmp)
    st[g] = [x["chiave"] for x in fatti]; storico["curiosita"] = dict(sorted(st.items())[-120:])
    chiude = [f"{domanda} 💬", "", f"#{festa['nome'].lower().replace(' ', '').replace(chr(39), '')} #tradizioni #losapevi #curiosita #perte", "", "Testi e voce realizzati con l'IA."] if festa else [f"{domanda} 💬", "", "#curiosita #losapevi #strano #perte #imparacontiktok", "", "Fonte: Wikipedia. Testi e voce realizzati con l'IA."]
    post = "\n".join([f"{gancio} 🤯", ""] + [f"{len(fatti) - i}. {x['emoji']} {x['tag']}" for i, x in enumerate(fatti)] + [""] + chiude)
    return dict(dati_base(oggi, adesso), nome="5 tradizioni" if festa else "5 curiosità", post=post, nuove=nuove, storie=[dict(testo=" ".join(x["battute"]), articoli=[dict(fonte="", titolo=x["titolo"], link=x["link"])]) for x in fatti])


RISATE = ["AHAHAH!", "MA DAI!", "NOOO!", "BASTA!", "MUOIO!"]


def crea_intervista(cfg, storico, uscita, adesso=None):
    """Il video delle battute (nell'app e nei file si chiama ancora 'intervista')."""
    adesso = adesso or datetime.now(timezone.utc); oggi = adesso.astimezone(); st = storico.setdefault("battute", {}); g = f"{oggi:%Y-%m-%d}"; storico.pop("intervista", None)
    log("=== Le battute di oggi"); aspetto("intervista", oggi); scelte, sfida, finale = A.battute(oggi, st); log(sfida)
    for _, b in scelte: log("  " + " / ".join(t for _, t in b))
    donna = stili.oggi["persona"]["donna"]; seme = stili.oggi["seme"]; lui = stili.oggi["persona"]
    spalla = next(p for p in (stili.umano(seme * 3 + k, not donna) for k in range(1, 400)) if all(p[q] != lui[q] for q in ("collo", "giacca", "capelli", "pelle")) and (p["extra"] != lui["extra"] or not p["extra"]))
    voci = {"I": cfg["voce_donna"] if donna else cfg["voce"], "U": ["it-IT-GiuseppeMultilingualNeural", "en-US-AndrewMultilingualNeural"][seme % 2] if donna else ["en-US-AvaMultilingualNeural", "it-IT-IsabellaNeural"][seme % 2]}
    with tempfile.TemporaryDirectory() as tmp:
        parla = {}
        for c in "IU": (Path(tmp) / c).mkdir(); parla[c] = Voce({**cfg, "voce": cfg["voce"] and voci[c]}, Path(tmp) / c)
        base = dict(zona="intervista", canale="LE BATTUTE, MA DAI!", spalla=spalla); a, p, d = parla["I"](sfida)
        scene = [dict(base, tipo="titolo", parole=[(w, x + .1) for w, x in p], audio=[(a, .1)] if a is not None else [], durata=d + .35, turni=[], stacchi=[])]
        for i, (_, bb) in enumerate(scelte):
            t, audio, parole, turni, quadri = .25, [], [], [], []; tutto = " ".join(x for _, x in bb)
            for k, (c, testo) in enumerate(bb):
                if k == len(bb) - 1: t += .18                       # un attimo di pausa prima della battuta
                a, p, d = parla[c](testo); pp = [(w, x + t) for w, x in p]
                if a is not None: audio.append((a, t))
                q = regia.monta([testo], pp, [t], None, "intervista", riserva="", generale=tutto)[0]
                q["figure"] = [x for x in q["figure"] if x[1] not in ("calendar", "gente-gruppo")]
                if q["figure"] and q["figure"][0][1]: quadri.append(q)
                parole += [(w, x, c) for w, x in pp]; turni.append((t, t + d, c)); t += d + .12
            scene.append(dict(base, tipo="intervista", parole=parole, audio=audio, turni=turni, quadri=quadri, stacchi=[t], durata=t + 1.05, numero=i + 1, passo=i, tot=len(scelte), risata=RISATE[(seme + i) % len(RISATE)]))
        a, p, d = parla["I"](finale); scene.append(dict(tipo="chiusura", zona="intervista", canale="", parole=[(w, x + .2) for w, x in p], frasi=[], audio=[(a, .2)] if a is not None else [], durata=d + 1.2, profilo=cfg["profilo_social"], emojis=["😂", "🤣", "😭", "👏"]))
        salva("intervista", scene, cfg, uscita, tmp, "0.9")
    st[g] = [k for k, _ in scelte]; storico["battute"] = dict(sorted(st.items())[-400:])
    post = "\n".join([f"{sfida} 😂", "", f"{finale} 💬", "", "#battute #barzellette #ridere #comicita #perte"])
    return dict(dati_base(oggi, adesso), nome="Battute", post=post, nuove=len(scelte), storie=[dict(testo=" - ".join(t for _, t in b), articoli=[]) for _, b in scelte])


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
    if not Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf").exists():
        subprocess.run("sudo apt-get install -y -q fonts-noto-color-emoji", shell=True, stdout=subprocess.DEVNULL)
    uscita = QUI / "pubblica"; shutil.rmtree(uscita, ignore_errors=True); shutil.copytree(QUI / "sito", uscita)
    shutil.copy(QUI / "font" / "Anton-Regular.ttf", uscita); shutil.copy(QUI / "font" / "FiraSans-Medium.ttf", uscita)
    dati, riuscite = {}, 0
    for zona in cfg["zone"]:
        try:
            dati[zona] = crea_zona(zona, cfg, storico, uscita, scaricatore, adesso); riuscite += 1; FATTE.append(zona)
        except Exception as e:
            log(f"ERRORE {zona}: {e}"); traceback.print_exc()
            dati[zona] = recupera(zona, uscita)
    for nome, fai in (("curiosita", crea_curiosita), ("intervista", crea_intervista)):
        if not cfg.get("video_" + nome): continue
        try:
            dati[nome] = fai(cfg, storico, uscita, adesso); riuscite += 1
        except Exception as e:
            log(f"ERRORE {nome}: {e}"); traceback.print_exc(); dati[nome] = recupera(nome, uscita)
    if cfg["voce"]: dati["voci"] = prove_voce(cfg, uscita)
    dati["repo"] = os.environ.get("GITHUB_REPOSITORY", "")
    (uscita / "dati.json").write_text(json.dumps(dati, ensure_ascii=False), encoding="utf-8")
    fs.write_text(json.dumps(storico, indent=1), encoding="utf-8")
    if not riuscite:
        sys.exit("Nessun video creato oggi: leggi gli errori qui sopra.")
    log("FATTO")


if __name__ == "__main__":
    principale()
