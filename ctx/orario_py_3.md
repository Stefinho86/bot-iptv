# orario.py — parte 3/3

```
    righe.append([B(text="⬅️ Indietro", callback_data="a:set")])
    righe.append([B(text="🏠 Menu", callback_data="a:menu")])
    return K(inline_keyboard=righe)


async def testo():
    acceso, da, a = await impostazioni()
    adesso = dt.datetime.now(dt.timezone.utc)
    ora = adesso.astimezone(ROMA).strftime("%H:%M")
    stato = _stato_esteso(acceso, da, a, adesso)
    return "\n".join([
        "<b>🌙 Fascia silenzio</b>",
        "",
        f"{stato} Ora di Roma: <b>{ora}</b>.",
        "",
        "Dentro la finestra il bot non scrive nel gruppo, perché lì i messaggi",
        "vengono cancellati dal bot di sicurezza.",
        "",
        "<b>Cosa resta sempre attivo</b>",
        "• i ringraziamenti vengono letti e registrati;",
        "• la conferma parte in privato;",
        "• chi chiede una lista riceve tutto in privato.",
        "",
        "Le voci qui sotto decidono cosa passa <b>durante</b> la fascia:",
        "🟢 ammesso · 🔴 bloccato.",
        "",
        f"Finestra: <code>{da}</code> → <code>{a}</code> (ora di Roma)",
    ])


def _valida(da, a):
    d, f = _minuti(da), _minuti(a)
    if d is None or f is None:
        return "Orario non valido, usa HH:MM."
    if d == f:
        return "Inizio e fine uguali: la fascia coprirebbe l'intera giornata."
    return ""


async def salva(da, a):
    errore = _valida(da, a)
    if errore:
        return errore
    await db.set_setting("silenzio_da", da)
    await db.set_setting("silenzio_a", a)
    return ""
```
