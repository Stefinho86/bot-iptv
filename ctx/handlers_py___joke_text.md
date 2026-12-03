# handlers.py — _joke_text

```
async def _joke_text():
    acceso = await db.get_int("joke_on")
    api = _esc(await db.get_setting("joke_api"))
    testo = _esc(await db.get_setting("joke_testo"))
    return ("<b>🤡 Barzellette sul tag</b>\n\n"
            "Quando il bot viene taggato nel gruppo per <b>chiedere una lista</b> risponde "
            "con una battuta e poi con la frase finale.\n"
            "Quando invece lo si tagga per ringraziare non parte nessuna barzelletta: "
            "lo decide il classificatore.\n\n"
            f"Stato: <b>{'ATTIVE' if acceso else 'SPENTE'}</b>\n"
            f"Riserva interna: <b>{len(BARZELLETTE)}</b> battute in italiano\n\n"
            f"<b>Frase finale</b>\n{testo}\n\n"
            f"<b>Servizio esterno</b>\n{api or 'nessuno (solo riserva interna)'}\n\n"
            "Servizio predefinito: archivio Battute.json su GitHub, in italiano. "
            "Se non risponde, il bot usa la riserva interna.")

```
