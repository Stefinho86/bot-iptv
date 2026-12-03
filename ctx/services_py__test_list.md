# services.py — test_list

```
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


```
