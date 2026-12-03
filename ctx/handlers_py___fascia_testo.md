# handlers.py — _fascia_testo

```
async def _fascia_testo():
    base = await orario.testo()
    totale = await db.get_int("sil_totale") == 1
    stato = "ON — solo gli admin passano, liste e risposte sospese" if totale else "OFF"
    return base + f"\n\n🔕 <b>Silenzio totale: {stato}</b>"


```
