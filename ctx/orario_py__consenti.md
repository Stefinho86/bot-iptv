# orario.py — consenti

```
async def consenti(chiave):
    """True se l'azione è ammessa in questo momento."""
    if not await attiva():
        return True
    return await db.get_int(chiave) == 1


```
