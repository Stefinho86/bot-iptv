# handlers.py — _utente

```
def _utente(r):
    return f"@{r['username']}" if r["username"] else "no username"

```
