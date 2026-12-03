# services.py — _api_xtream

```
async def _api_xtream(session, srv, user, pwd, azione=None):
    q = f"username={quote(user, safe='')}&password={quote(pwd, safe='')}"
    if azione:
        q += f"&action={quote(azione, safe='')}"
    return await _get(session, f"{srv.rstrip('/')}/player_api.php?{q}", timeout=20)


```
