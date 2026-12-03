# handlers.py — _silenzio_totale

```
async def _silenzio_totale():
    """Silenzio totale: solo gli admin passano, nessuna lista, nessuna risposta."""
    return await db.get_int("sil_totale") == 1

```
