# orario.py — attiva

```
async def attiva(quando=None):
    acceso, da, a = await impostazioni()
    if not acceso:
        return False
    if _valida(da, a):
        return False
    return _in_finestra(quando or dt.datetime.now(dt.timezone.utc), da, a)


```
