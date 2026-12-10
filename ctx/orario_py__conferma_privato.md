# orario.py — conferma_privato

```
async def conferma_privato():
    if await silenzio():
        return False
    return await consenti("sil_p_conferme")


```
