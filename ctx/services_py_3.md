# services.py — parte 3/4

```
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
    return v[:4]


async def _api_xtream(session, srv, user, pwd, azione=None):
    q = f"username={user}&password={pwd}"
    if azione:
        q += f"&action={azione}"
    return await _get(session, f"{srv}/player_api.php?{q}", timeout=20)


async def _test_xtream(session, p):
    ultimo = "host non raggiungibile"
    buono = None
    for srv in [p["server"], *(p.get("alts") or [])]:
        for pwd in _pwd_varianti(p["password"]):
            try:
                st, body = await _api_xtream(session, srv, p["username"], pwd)
            except Exception as e:
                ultimo = f"{type(e).__name__} su {srv}"
                continue
            if st >= 400:
                ultimo = f"HTTP {st} su {srv}"
                continue
            try:
                j = json.loads(body)
            except Exception:
                ultimo = f"risposta non valida da {srv}"
                continue
            ui = j.get("user_info") or {}
            if ui.get("auth") in (0, False):
                ultimo = "credenziali rifiutate"
                continue
            if str(ui.get("status", "")).lower() not in ("active", "1", "true"):
                ultimo = f"stato {ui.get('status')}"
                continue
            buono = (srv, pwd, ui)
            break
        if buono:
            break
    if not buono:
        return Result(False, ultimo)

    base, p["password"], ui = buono
    info = f"scadenza {ui.get('exp_date') or '-'}"

    ids = []
    try:
        st, body = await _api_xtream(session, base, p["username"], p["password"],
                                     "get_live_streams")
        for c in json.loads(body) or []:
            sid = c.get("stream_id") or c.get("id")
            if sid:
                ids.append(sid)
    except Exception:
        ids = []

    urls = []
    for sid in _mescola(ids, 6):
        for ext in ("m3u8", "ts"):
            urls.append(f"{base}/live/{p['username']}/{p['password']}/{sid}.{ext}")
    if urls:
        f = await _primo_frame(urls)
        if f:
            return Result(True, "ok", f, info)

    try:
        st, corpo = await _get(
            session, f"{base}/get.php?username={p['username']}&password={p['password']}"
                     f"&type=m3u_plus&output=m3u8", timeout=30)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}", info=info)
    if st < 400:
        f = await _primo_frame(_mescola(_canali_m3u(corpo), 9))
        if f:
            return Result(True, "ok", f, info)
    return Result(False, "nessun canale riproducibile", info=info)


async def _test_stalker(session, p):
    if not p.get("mac"):
        return Result(False, "MAC mancante")
    base = p["portal"].rstrip("/")
    ck = {"Cookie": f"mac={p['mac']}; stb_lang=en; timezone=Europe/Rome"}
    try:
        st, body = await _get(
            session,
            f"{base}/server/load.php?type=stb&action=handshake&token=&JsHttpRequest=1-xml",
            ck)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}")
    try:
        tok = (json.loads(body).get("js") or {}).get("token")
    except Exception:
        tok = None
    if not tok:
        return Result(False, "handshake fallito")
    ck["Authorization"] = f"Bearer {tok}"
    try:
        st, body = await _get(
            session,
```
