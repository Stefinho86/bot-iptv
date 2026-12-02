# orario.py — parte 2/2

```
def _valida(da, a):
    d, f = _minuti(da), _minuti(a)
    if d is None or f is None:
        return "Orario non valido, usa HH:MM."
    if d == f:
        return "Inizio e fine uguali: la fascia coprirebbe l'intera giornata."
    return ""


async def salva(da, a):
    errore = _valida(da, a)
    if errore:
        return errore
    await db.set_setting("silenzio_da", da)
    await db.set_setting("silenzio_a", a)
    return ""
```
