# bot.py — _get

```
async def _get(url, proxy=None, etichetta=""):
    try:
        conn = make_connector(proxy)
        kw = {}
        if proxy and not proxy.startswith("socks"):
            kw["proxy"] = proxy
        async with aiohttp.ClientSession(
                connector=conn, timeout=aiohttp.ClientTimeout(total=20, connect=8)) as s:
            async with s.get(url, **kw) as r:
                corpo = (await r.text())[:90]
                print(f"   {etichetta}: HTTP {r.status} {corpo}")
                return r.status == 200
    except Exception as e:
        print(f"   {etichetta}: {type(e).__name__}")
        return False


```
