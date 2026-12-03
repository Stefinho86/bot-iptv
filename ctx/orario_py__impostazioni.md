# orario.py — impostazioni

```
async def impostazioni():
    acceso = await db.get_int("silenzio_on") == 1
    da = normalizza(await db.get_setting("silenzio_da")) or "00:00"
    a = normalizza(await db.get_setting("silenzio_a")) or "07:00"
    return acceso, da, a


```
