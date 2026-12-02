# handlers.py — parte 11/58

```
        if d.get("uid") == uid:
            MULTI.pop(cid, None)
    for cid, it in list(TMP.items()):
        if it.get("uid") == uid:
            TMP.pop(cid, None)
    for cid, d in list(BULK.items()):
        if d.get("uid") == uid:
            BULK.pop(cid, None)

# ==================== BARZELLETTE ====================
def _barzelletta_interna():
    """Pesca una barzelletta italiana diversa dall'ultima usata."""
    if not BARZELLETTE:
        return "..."
    scelta = random.choice(BARZELLETTE)
    for _ in range(8):
        if scelta != _ULTIMA[0]:
            break
        scelta = random.choice(BARZELLETTE)
    _ULTIMA[0] = scelta
    return scelta

def _da_json(dati):
    """Estrae una battuta dai formati possibili del servizio."""
    if isinstance(dati, dict):
        elenco = dati.get("jokes")
        if isinstance(elenco, list):
            valide = [str(x).strip() for x in elenco if str(x).strip()]
            if valide:
                return random.choice(valide)
        testo = (dati.get("joke") or dati.get("text") or dati.get("battuta") or "")
        if not testo and dati.get("setup"):
            testo = (str(dati["setup"]) + "\n\n" +
                     str(dati.get("delivery") or dati.get("punchline") or ""))
        if str(testo).strip():
            return str(testo).strip()
        return ""
    if isinstance(dati, list) and dati:
        primo = dati[0]
        if isinstance(primo, str):
            valide = [str(x).strip() for x in dati if str(x).strip()]
            return random.choice(valide) if valide else ""
        if isinstance(primo, dict):
            testo = primo.get("joke") or primo.get("text") or ""
            return str(testo).strip()
    return ""

async def _barzelletta():
    url = (await db.get_setting("joke_api") or "").strip()
    if not url:
        return _barzelletta_interna()
    try:
        timeout = aiohttp.ClientTimeout(total=6)
        async with aiohttp.ClientSession(timeout=timeout) as s:
            async with s.get(url) as r:
                if r.status == 200:
                    dati = await r.json(content_type=None)
                    testo = _da_json(dati)
                    if testo:
                        _ULTIMA[0] = testo
```
