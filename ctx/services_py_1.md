# services.py — parte 1/2

```
import asyncio
import io
import json
import os
import random
import re
import shutil
import subprocess
import uuid

import aiohttp
import pytesseract
from PIL import Image, ImageOps, ImageStat

import config

MAC = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
URL = re.compile(r"https?://[^\s<>\"']+")
HOST = re.compile(r"\b((?:[a-z0-9](?:[a-z0-9\-]*[a-z0-9])?\.)+[a-z]{2,})(?::(\d{2,5}))?\b", re.I)
KV_U = re.compile(r"(?:username|user|login|utente|usr)\s*[:=]\s*([^\s&,;\"']+)", re.I)
KV_P = re.compile(r"(?:password|pass|pwd|senha|clave)\s*[:=]\s*([^\s&,;\"']+)", re.I)
PAIR = re.compile(r"^\s*([A-Za-z0-9._\-]{2,40})\s*[:/|]\s*([^\s]{2,40})\s*$", re.M)
CLEAN = re.compile(r"^(?:user(?:name)?|login|pass(?:word)?|pwd|utente)\s*[:=]\s*", re.I)
M3U_EXT = re.compile(r"\.m3u8?(?:$|[?#])", re.I)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
HEAD = {"User-Agent": UA, "Accept": "*/*"}

TEST_BUDGET = int(os.environ.get("TEST_BUDGET", "75") or 75)
MAX_PIXEL = 24_000_000

_BINS_OK = False
_LINGUE = None


def _LANCZOS():
    return getattr(getattr(Image, "Resampling", Image), "LANCZOS")


def _ensure_bins():
    """Solo controllo: nessuna installazione a runtime (blocca l'event loop
    e in un container non-root fallisce comunque)."""
    global _BINS_OK
    if _BINS_OK:
        return
    _BINS_OK = True
    manca = [p for p in ("tesseract", "ffmpeg") if not shutil.which(p)]
    if not manca:
        return
    print("mancano:", manca)
    if os.environ.get("AUTO_INSTALL", "").strip() in ("1", "true", "yes"):
        pacchetti = [{"tesseract": "tesseract-ocr", "ffmpeg": "ffmpeg"}[p] for p in manca]
        try:
            subprocess.run(["apt-get", "update", "-qq"], timeout=180)
            subprocess.run(["apt-get", "install", "-y", "-qq", *pacchetti,
                            "tesseract-ocr-ita", "tesseract-ocr-eng"], timeout=420)
        except Exception as e:
            print("installazione fallita:", e)
    print("ffmpeg:", shutil.which("ffmpeg"), "tesseract:", shutil.which("tesseract"))


def _lingue():
    global _LINGUE
    if _LINGUE is not None:
        return _LINGUE
    try:
        disp = set(pytesseract.get_languages(config=""))
    except Exception:
        disp = set()
    if "ita" in disp and "eng" in disp:
        _LINGUE = "ita+eng"
    elif "ita" in disp:
        _LINGUE = "ita"
    else:
        _LINGUE = "eng"
    return _LINGUE


def ocr_bytes(data):
    _ensure_bins()
    img = Image.open(io.BytesIO(data)).convert("L")
    w, h = img.size
    if w < 2200:
        k = min(3, max(2, 2200 // max(w, 1)))
        if w * k * h * k <= MAX_PIXEL:
            img = img.resize((w * k, h * k), _LANCZOS())
    if ImageStat.Stat(img).mean[0] < 110:
        img = ImageOps.invert(img)
    img = ImageOps.autocontrast(img)
    lingua = _lingue()
    migliore = ""
    for psm in ("4", "6", "11"):
        try:
            out = pytesseract.image_to_string(img, lang=lingua,
                                              config=f"--oem 3 --psm {psm}")
        except Exception:
            try:
                out = pytesseract.image_to_string(img, lang="eng",
                                                  config=f"--oem 3 --psm {psm}")
            except Exception:
                continue
        if out.count("http") > migliore.count("http"):
            migliore = out
        elif not migliore.strip() and out.strip():
            migliore = out
    return migliore


def _base(url):
    m = re.match(r"(https?://)([^/\s]+)", url)
    if not m:
        return url
    scheme, netloc = m.group(1), m.group(2)
    if "@" in netloc:
        u, h = netloc.split("@", 1)
        return scheme + u + h
    return scheme + netloc


def _xtream(host, user, pwd):
    port = host.group(2)
    server = f"http://{host.group(1)}" + (f":{port}" if port else ":8080")
    return {"kind": "xtream", "label": host.group(1),
            "payload": {"server": server, "username": user, "password": pwd}}


def detect(text):
    if not text:
        return None
    text = text.strip()
    mac = MAC.search(text)
    host = HOST.search(text)

    if mac and host:
        port = host.group(2)
        portal = f"http://{host.group(1)}" + (f":{port}" if port else "")
        return {"kind": "stalker", "label": host.group(1),
                "payload": {"portal": portal, "mac": mac.group(0).upper()}}

    url = URL.search(text)
    if url:
        u = url.group(0).rstrip(".,;)")
        low = u.lower()
        qu = re.search(r"[?&]username=([^&\s]+)", u)
        qp = re.search(r"[?&]password=([^&\s]+)", u)
        if qu and qp and ("type=m3u" in low or M3U_EXT.search(low) or "output=" in low):
            return {"kind": "m3u", "label": _base(u), "payload": {"url": u}}
        if qu and qp:
            return {"kind": "xtream", "label": _base(u),
                    "payload": {"server": _base(u), "username": qu.group(1),
                                "password": qp.group(1)}}
        if "/c/" in low or "portal.php" in low or "stalker" in low:
            if not mac:
                return None
            return {"kind": "stalker", "label": _base(u),
                    "payload": {"portal": _base(u), "mac": mac.group(0).upper()}}
        if M3U_EXT.search(low) or "get.php" in low or "type=m3u" in low:
            return {"kind": "m3u", "label": _base(u), "payload": {"url": u}}

    if host:
        ku, kp = KV_U.search(text), KV_P.search(text)
        if ku and kp:
            return _xtream(host, ku.group(1), kp.group(1))
        lines = [CLEAN.sub("", l).strip() for l in text.splitlines()]
        lines = [l for l in lines if l]
        if len(lines) == 2 and all(" " not in l for l in lines):
            return _xtream(host, lines[0], lines[1])
        m = PAIR.search(text)
        if m:
            return _xtream(host, m.group(1), m.group(2))
    return None


def preview(item):
    p = item["payload"]
    if item["kind"] == "xtream":
        return (f"Tipo: Xtream Codes\nServer: <code>{p['server']}</code>\n"
                f"Utente: <code>{p['username']}</code>\nPassword: <code>{p['password']}</code>")
    if item["kind"] == "stalker":
        return (f"Tipo: Stalker Portal\nPortal: <code>{p['portal']}</code>\n"
                f"MAC: <code>{p['mac']}</code>")
    return f"Tipo: M3U\nURL: <code>{p['url']}</code>"


# ---------- confronto doppioni ----------
def _host_norm(valore):
    s = (valore or "").strip().lower()
    s = re.sub(r"^[a-z]+://", "", s)
    s = s.split("/")[0]
    if "@" in s:
        s = s.split("@", 1)[1]
    s = s.split(":")[0]
    return s.strip(".")


def _url_norm(u):
    s = (u or "").strip().lower()
    s = re.sub(r"^[a-z]+://", "", s).rstrip("/")
    host, _, resto = s.partition("/")
    host = host.split(":")[0]
    if "@" in host:
        host = host.split("@", 1)[1]
    utente = password = ""
    for parte in re.split(r"[?&]", resto):
        if parte.startswith("username="):
            utente = parte.split("=", 1)[1]
        elif parte.startswith("password="):
            password = parte.split("=", 1)[1]
    return f"{host}|{resto.split('?')[0]}|{utente}|{password}"


def chiavi_lista(kind, p):
    out = set()
    if kind == "xtream":
        h = _host_norm(p.get("server"))
        u = (p.get("username") or "").strip().lower()
        w = (p.get("password") or "").strip().lower()
        if h and u:
            out.add(f"xt|{h}|{u}")
        if u and w:
            out.add(f"xp|{u}|{w}")
    elif kind == "stalker":
        h = _host_norm(p.get("portal"))
        m = (p.get("mac") or "").replace("-", ":").upper()
        if h and m:
            out.add(f"sp|{h}|{m}")
        elif m:
            out.add(f"sm|{m}")
    else:
        u = _url_norm(p.get("url"))
        if u.strip("|"):
            out.add("m3u|" + u)
    return out


class Result:
    def __init__(self, ok, note="", frame=None, info=""):
        self.ok, self.note, self.frame, self.info = ok, note, frame, info


def _out():
    return config.MEDIA_DIR / f"{uuid.uuid4().hex}.jpg"


async def grab_frame(url, timeout=20):
    out = _out()
    cmd = [config.FFMPEG, "-y", "-loglevel", "error", "-user_agent", UA,
           "-rw_timeout", "10000000", "-probesize", "500000",
           "-analyzeduration", "1200000",
           "-i", url, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "3", str(out)]
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        try:
            await asyncio.wait_for(proc.communicate(), timeout=timeout)
        except asyncio.TimeoutError:
            raise
    except FileNotFoundError:
        return None
    except (asyncio.TimeoutError, asyncio.CancelledError) as e:
        if proc is not None:
            try:
                proc.kill()
                await asyncio.shield(proc.wait())
            except Exception:
                pass
        out.unlink(missing_ok=True)
        if isinstance(e, asyncio.CancelledError):
            raise
        return None
    except Exception:
        if proc is not None:
            try:
                proc.kill()
            except Exception:
                pass
        out.unlink(missing_ok=True)
        return None
    if out.exists() and out.stat().st_size > 4000:
        return out
    out.unlink(missing_ok=True)
    return None


async def _primo_frame(urls, blocchi=3):
    for i in range(0, len(urls), blocchi):
        gruppo = urls[i:i + blocchi]
        esiti = await asyncio.gather(*(grab_frame(u) for u in gruppo),
                                     return_exceptions=True)
        buoni = [f for f in esiti if f and not isinstance(f, Exception)]
        if buoni:
            for f in buoni[1:]:
                f.unlink(missing_ok=True)
            return buoni[0]
    return None


def _mescola(urls, quanti):
    if not urls:
        return []
    c = list(urls)
    random.shuffle(c)
    return c[:quanti]


async def _get(session, url, headers=None, timeout=20):
    h = {**HEAD, **(headers or {})}
    async with session.get(url, headers=h, ssl=False, allow_redirects=True,
                           timeout=aiohttp.ClientTimeout(total=timeout)) as r:
        return r.status, await r.text(errors="ignore")


def _canali_m3u(corpo):
    urls = []
    for riga in corpo.splitlines():
        riga = riga.strip()
        if riga.startswith(("http://", "https://")):
            urls.append(riga)
    return urls


async def _test_m3u(session, p):
    try:
        st, body = await _get(session, p["url"], timeout=25)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}")
    if st >= 400:
        return Result(False, f"HTTP {st}")
    urls = _canali_m3u(body)
    if not urls:
        return Result(False, "playlist vuota o non valida")
    f = await _primo_frame(_mescola(urls, 9))
    if f:
        return Result(True, "ok", f, f"{len(urls)} canali")
    return Result(False, "nessuno stream riproducibile")


def _pwd_varianti(pwd):
    v = [pwd]
    for a, b in (("0", "o"), ("o", "0"), ("1", "l"), ("l", "1")):
        x = pwd.replace(a, b)
        if x != pwd and x not in v:
            v.append(x)
    for x in list(v):
        if x.endswith(".") and (x[:-1] + "0") not in v:
            v.append(x[:-1] + "0")
        if x.endswith("0") and (x[:-1] + ".") not in v:
            v.append(x[:-1] + ".")
```
