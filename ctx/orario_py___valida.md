# orario.py — _valida

```
def _valida(da, a):
    d, f = _minuti(da), _minuti(a)
    if d is None or f is None:
        return "Orario non valido, usa HH:MM."
    if d == f:
        return "Inizio e fine uguali: la fascia coprirebbe l'intera giornata."
    return ""


```
