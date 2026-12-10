# orario.py — testo

```
async def testo():
    acceso, da, a = await impostazioni()
    adesso = dt.datetime.now(dt.timezone.utc)
    ora = adesso.astimezone(ROMA).strftime("%H:%M")
    stato = _stato_esteso(acceso, da, a, adesso)
    righe = [
        "<b>🌙 Fascia silenzio</b>",
        "",
        f"{stato} Ora di Roma: <b>{ora}</b>.",
        "",
        "Dentro la finestra il bot non scrive nel gruppo, perché lì i messaggi",
        "vengono cancellati dal bot di sicurezza.",
    ]
    if await silenzio():
        righe += [
            "",
            "🔕 <b>SILENZIO TOTALE ATTIVO</b>: solo gli admin passano.",
            "Utenti senza liste né risposte, gli interruttori qui sotto",
            "restano salvati e tornano attivi quando lo togli.",
        ]
    righe += [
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
    ]
    return "\n".join(righe)


```
