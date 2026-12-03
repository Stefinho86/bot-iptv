# handlers.py — _settings_kb

```
async def _settings_kb():
    acceso, da, a = await orario.impostazioni()
    fascia = orario.stato_breve(acceso, da, a)
    if await _silenzio_totale():
        fascia = "🔕 silenzio totale"
    return kb.settings_kb(await db.get_int("cooldown_days"),
                          await db.get_int("send_proof"),
                          await db.get_int("enabled"),
                          await db.get_int("group_only"),
                          await db.get_setting("group_id"),
                          fascia)

```
