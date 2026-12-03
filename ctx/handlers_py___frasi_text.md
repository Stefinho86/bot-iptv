# handlers.py — _frasi_text

```
async def _frasi_text():
    righe = ["<b>✏️ Frasi per l'utente</b>", "",
             "Questi sono i testi che il bot manda agli utenti. Tocca una frase per "
             "riscriverla.", "",
             "<b>Che cosa sono i segnaposto</b>",
             "I segnaposto sono i pezzi tra graffe, per esempio <code>{name}</code>. "
             "Il bot li sostituisce da solo al momento dell'invio: tu scrivi "
             "<code>{name}</code> e l'utente legge il suo nome. Servono perché la stessa "
             "frase va bene per tutti. <b>Non vanno tradotti né cancellati</b>: se li "
             "togli, quell'informazione sparisce dalla frase.", "",
             "<b>Legenda</b>",
             "<code>{name}</code> → nome dell'utente",
             "<code>{bot}</code> → @ del bot",
             "<code>{days}</code> → giorni di attesa",
             "<code>{minuti}</code> → minuti per ringraziare",
             "<code>{group}</code> → link del gruppo",
             "<code>{when}</code> → data e ora della prossima lista",
             "<code>{left}</code> → tempo che manca",
             "<code>{link}</code> → link d'invito al gruppo", "",
             "Ogni frase accetta solo i suoi segnaposto: quelli elencati quando la apri. "
             "Una graffa scritta male o un segnaposto inesistente non blocca l'invio: "
             "resta stampato così com'è e te ne accorgi subito.", "",
             "Il messaggio di punizione per il ringraziamento mancante non è qui: si "
             "imposta da Impostazioni → ⚖️ Punizione mancato ringraziamento.", ""]
    for chiave, (etichetta, _s, _k, segnaposto, *_r) in FRASI.items():
        righe.append(f"{etichetta} → <code>{segnaposto}</code>")
    return "\n".join(righe)

```
