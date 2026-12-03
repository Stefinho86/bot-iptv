# handlers.py — _etichetta

```
def _etichetta(r, stato=""):
    nome = _nome(r)[:9]
    user = _pulisci_user(r["username"])[:9]
    user = f"@{user}" if user else "no username"
    return f"{stato} {nome} {user} · {r['user_id']}"[:48]

```
