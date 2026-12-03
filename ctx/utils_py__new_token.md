# utils.py — new_token

```
def new_token(chat_id):
    import secrets
    adesso = time.time()
    for t, (_cid, exp) in list(_TOKENS.items()):
        if exp <= adesso:
            _TOKENS.pop(t, None)
    t = secrets.token_urlsafe(9)
    _TOKENS[t] = (chat_id, adesso + _TOKEN_TTL)
    return t


```
