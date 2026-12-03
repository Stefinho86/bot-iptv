# orario.py — _in_finestra

```
def _in_finestra(quando, da, a):
    d, f = _minuti(da), _minuti(a)
    if d is None or f is None:
        return False
    locale = quando.astimezone(ROMA)
    m = locale.hour * 60 + locale.minute
    if d == f:
        return True
    if d < f:
        return d <= m < f
    return m >= d or m < f


```
