# orario.py — salva

```
async def salva(da, a):
    errore = _valida(da, a)
    if errore:
        return errore
    await db.set_setting("silenzio_da", da)
    await db.set_setting("silenzio_a", a)
    return ""
```
