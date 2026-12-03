# orario.py — kb

```
async def kb():
    acceso, da, a = await impostazioni()
    adesso = dt.datetime.now(dt.timezone.utc)
    if not acceso:
        etichetta = "🔴 Fascia SPENTA — tocca per accendere"
    elif _in_finestra(adesso, da, a):
        etichetta = f"🔴 IN CORSO fino alle {a} — tocca per spegnere"
    else:
        etichetta = f"🟢 Fascia attiva {da}–{a} — tocca per spegnere"
    righe = [
        [B(text=etichetta, callback_data="o:toggle")],
        [B(text=f"🕐 Inizio: {da}", callback_data="o:da"),
         B(text=f"🕘 Fine: {a}", callback_data="o:a")],
    ]
    for chiave, etichetta_voce in SCOPES:
        si = await db.get_int(chiave) == 1
        righe.append([B(text=f"{'🟢' if si else '🔴'} {etichetta_voce}",
                        callback_data=f"o:f:{chiave}")])
    righe.append([B(text="⬅️ Indietro", callback_data="a:set")])
    righe.append([B(text="🏠 Menu", callback_data="a:menu")])
    return K(inline_keyboard=righe)


```
