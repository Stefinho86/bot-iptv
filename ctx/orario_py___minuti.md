# orario.py — _minuti

```
def _minuti(testo):
    m = ORA_RE.match(testo or "")
    if not m:
        return None
    h = int(m.group(1))
    mi = int(m.group(2) or 0)
    if h > 23 or mi > 59:
        return None
    return h * 60 + mi


```
