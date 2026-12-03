# handlers.py — _coppia

```
def _coppia(data):
    """Legge a:u:<pagina>:<corrente> (o a:n:...) oppure lu:<pagina>."""
    pezzi = (data or "").split(":")
    if len(pezzi) >= 4 and pezzi[1] in ("u", "n"):
        try:
            return int(pezzi[2]), int(pezzi[3])
        except ValueError:
            pass
    if len(pezzi) >= 2:
        try:
            return int(pezzi[1]), None
        except ValueError:
            pass
    return 0, None

```
