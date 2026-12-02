# classificatore.py — parte 2/2

```
            if frammento == mio:
                return True
    return False


async def classifica(msg, bot, testo, ha_attesa):
    testo = (testo or "").strip()

    if _foto(msg):
        return "ringraziamento"

    if _risposta_al_bot(msg, bot.id):
        return "ringraziamento" if ha_attesa else "richiesta"

    menzione = await _menziona(msg, bot, testo)
    chiede = bool(RICHIESTA.search(testo))
    ringrazia = bool(GRAZIE.search(testo))
    nega = bool(NEGAZIONE.search(testo))
    bona = bool(BONTA.search(testo))

    if chiede and not (ringrazia and RIFERIMENTO.search(testo)):
        return "richiesta"

    if nega and not bona and ha_attesa:
        return "reclamo"

    if ringrazia and ha_attesa:
        return "ringraziamento"

    if menzione:
        return "richiesta"

    if ringrazia:
        return "ringraziamento"

    if SALUTO.match(testo) and len(testo) < 40 and not DOMANDA.search(testo):
        return "saluto"

    return "altro"


def contiene_grazie(testo):
    return bool(GRAZIE.search(testo or ""))
```
