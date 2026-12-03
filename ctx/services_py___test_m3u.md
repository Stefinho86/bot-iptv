# services.py — _test_m3u

```
async def _test_m3u(session, p):
    try:
        st, body = await _get(session, p["url"], timeout=25)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}")
    if st >= 400:
        return Result(False, f"HTTP {st}")
    try:
        urls = _canali_m3u(body)
    except Exception as e:
        return Result(False, f"playlist illeggibile: {type(e).__name__}")
    if not urls:
        return Result(False, "playlist vuota o non valida")
    try:
        f = await _primo_frame(_mescola(urls, 9))
    except Exception as e:
        return Result(False, f"prova stream: {type(e).__name__}")
    if f:
        return Result(True, "ok", f, f"{len(urls)} canali")
    return Result(False, "nessuno stream riproducibile")


```
