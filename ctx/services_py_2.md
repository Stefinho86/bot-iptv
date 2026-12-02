# services.py — parte 2/2

```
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
            f"{base}/server/load.php?type=itv&action=get_all_channels&JsHttpRequest=1-xml",
            ck, 30)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}")
    try:
        chans = (json.loads(body).get("js") or {}).get("data") or []
    except Exception:
        chans = []
    if not chans:
        return Result(False, "nessun canale nell'elenco")
    urls = [f"{base}/play/live.php?mac={p['mac']}&stream={c.get('id')}&extension=m3u8"
            for c in _mescola(chans, 6)]
    f = await _primo_frame(urls)
    if f:
        return Result(True, "ok", f, f"{len(chans)} canali")
    return Result(False, "nessun canale riproducibile")


async def test_list(kind, payload):
    try:
        _ensure_bins()
    except Exception:
        pass
    try:
        conn = aiohttp.TCPConnector(force_close=True, limit=8)
        async with aiohttp.ClientSession(connector=conn) as s:
            if kind == "xtream":
                coro = _test_xtream(s, payload)
            elif kind == "stalker":
                coro = _test_stalker(s, payload)
            else:
                coro = _test_m3u(s, payload)
            return await asyncio.wait_for(coro, timeout=TEST_BUDGET)
    except asyncio.TimeoutError:
        return Result(False, f"tempo scaduto ({TEST_BUDGET}s)")
    except Exception as e:
        return Result(False, f"errore: {type(e).__name__}")


GETPHP = re.compile(r"https?://[^\s<>\"']*?/get\.php\?[^\s<>\"']*?username=([^&\s]+)"
                    r"[^\s<>\"']*?password=([^&\s]+)", re.I)


def _host_voto(text, host):
    parti = host.split(".")
    if len(parti) < 2:
        return host
    dominio = ".".join(parti[-2:])
    conta = {}
    pat = r"(?<![a-z0-9.\-@/])[a-z0-9][a-z0-9.\-]*\." + re.escape(dominio)
    for m in re.finditer(pat, text, re.I):
        h = m.group(0).lower().rstrip(".")
        conta[h] = conta.get(h, 0) + 1
    if not conta:
        return host
    return max(conta, key=conta.get)


def detect_many(text):
    if not text:
        return []
    items, seen = [], set()

    def add(it):
        p = it["payload"]
        key = "|".join([it["kind"], str(p.get("server", "")), str(p.get("url", "")),
                        str(p.get("portal", "")), str(p.get("username", "")),
                        str(p.get("password", "")), str(p.get("mac", ""))])
        if key in seen:
            return
        seen.add(key)
        items.append(it)

    for m in GETPHP.finditer(text):
        raw = m.group(0)
        user = m.group(1).rstrip(".,;:)]'\"")
        pwd = m.group(2).rstrip(".,;:)]'\"")
        alts = []
        net = re.match(r"(https?://)([^/\s]+)", raw)
        if net:
            scheme, netloc = net.group(1), net.group(2)
            if ":" in netloc:
                host, port = netloc.rpartition(":")[0], netloc.rpartition(":")[2]
            else:
                host, port = netloc, ""
            host = _host_voto(text, host.rsplit("@", 1)[-1])
            server = f"{scheme}{host}" + (f":{port}" if port else "")
            if "@" in netloc:
                alts.append(f"{scheme}{netloc.split('@', 1)[1]}")
        else:
            server = _base(raw)
        add({"kind": "xtream", "label": f"{server} · {user}",
             "payload": {"server": server, "username": user,
                         "password": pwd, "alts": alts}})

    for m in URL.finditer(text):
        u = m.group(0).rstrip(".,;)")
        low = u.lower()
        if "get.php" in low:
            continue
        if M3U_EXT.search(low):
            add({"kind": "m3u", "label": _base(u), "payload": {"url": u}})
        elif "/c/" in low or "portal.php" in low:
            it = {"kind": "stalker", "label": _base(u),
                  "payload": {"portal": _base(u), "mac": ""}}
            it["_pos"] = m.start()
            add(it)

    mac_pos = [(m.start(), m.group(0).upper()) for m in MAC.finditer(text)]
    usati = set()
    for it in items:
        if it["kind"] != "stalker" or it["payload"].get("mac"):
            it.pop("_pos", None)
            continue
        pos = it.pop("_pos", None)
        if pos is None:
            continue
        candidati = [(abs(pos - mp), i, mm) for i, (mp, mm) in enumerate(mac_pos)
                     if i not in usati]
        if candidati:
            _, i, mm = min(candidati)
            usati.add(i)
            it["payload"]["mac"] = mm

    senza_mac = [i for i in items if i["kind"] == "stalker" and not i["payload"]["mac"]]
    if senza_mac:
        print(f"detect_many: {len(senza_mac)} portali scartati, MAC non trovato")
    return [i for i in items if i["kind"] != "stalker" or i["payload"]["mac"]]
```
