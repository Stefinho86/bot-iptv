# handlers.py — _pulisci_user

```
def _pulisci_user(nome):
    n = (nome or "").strip().lstrip("@").strip()
    n = re.sub(r"[^A-Za-z0-9_]", "", n)
    return n[:32]

```
