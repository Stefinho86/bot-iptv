# orario.py — consenti

```
async def consenti(chiave):
    """True se l'azione è ammessa in questo momento."""
    if not await attiva():
        return True
    for nome in (chiave, f"sleep_{chiave}"):
        valore = await db.get_setting(nome)
        if valore not in (None, ""):
            return valore == "1"
    return True


```
