# services.py — parte 8/10

```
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
```
