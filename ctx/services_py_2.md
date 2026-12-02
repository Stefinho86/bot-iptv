# services.py — parte 2/4

```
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
```
