# handlers.py — _fascia_kbd

```
async def _fascia_kbd():
    """Tastiera della fascia: quella di orario, più il pulsante del silenzio totale."""
    kbd = await orario.kb()
    totale = await db.get_int("sil_totale") == 1
    bottone = [InlineKeyboardButton(
        text=("🔕 Silenzio totale: ON — tocca per togliere"
              if totale else "🔔 Silenzio totale: OFF — tocca per attivare"),
        callback_data="o:totale")]
    righe = list(kbd.inline_keyboard)
    posizione = max(0, len(righe) - 2)
    righe.insert(posizione, bottone)
    return InlineKeyboardMarkup(inline_keyboard=righe)


```
