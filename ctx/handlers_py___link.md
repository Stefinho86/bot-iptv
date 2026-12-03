# handlers.py — _link

```
def _link(uid, username):
    n = _pulisci_user(username)
    return f"https://t.me/{n}" if n else f"tg://user?id={uid}"

```
