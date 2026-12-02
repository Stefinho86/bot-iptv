# classificatore.py — parte 1/2

```
"""Decide cosa ha scritto l'utente nel gruppo.

Esiti: ringraziamento, richiesta, reclamo, saluto, altro.
Regola: una richiesta esplicita vince sul grazie, ma un grazie che si limita a
citare la lista ("grazie per la lista") resta ringraziamento. Una bontà
esplicita vince sulla negazione ("nessun problema" non è un reclamo).
"""

import re

RICHIESTA = re.compile(
    r"\b(lista|liste|link|m3u|m3u8|iptv|xtream|stalker|"
    r"mi serve|mi servirebbe|mi mandate|me la mandi|me la passi|"
    r"posso avere|posso averla|vorrei|voglio|riesco ad avere|"
    r"come faccio|come si fa|info|disponibil\w*)\b", re.I)
RIFERIMENTO = re.compile(
    r"\b(per|della|delle|sulla|sulle)\s+(la\s+|le\s+)?(lista|liste)\b", re.I)
GRAZIE = re.compile(
    r"\b(grazie|ringrazi\w*|grz|thx|thanks|thank\s*you|gentilissim\w*|"
    r"funziona|funge|va benissimo|tutto ok|ottim\w*|perfett\w*|"
    r"sei un grande|top|spettacol\w*)\b", re.I)
NEGAZIONE = re.compile(
    r"\b(non funziona|non va|non si vede|non parte|ko|"
    r"problema|problemi|errore|errori|rotto|rotta|scadut\w*)\b", re.I)
BONTA = re.compile(
    r"\b(nessun problema|nessun errore|tutto bene|va bene|tutto ok|"
    r"nessun intoppo|funziona|perfett\w*|ottim\w*)\b", re.I)
SALUTO = re.compile(r"^\s*(ciao|buongiorno|buonasera|salve|ehi|hey)\b", re.I)
DOMANDA = re.compile(r"\?")
FOTO_MIME = ("image/",)


def _foto(msg):
    if msg.photo:
        return True
    doc = getattr(msg, "document", None)
    if doc and (doc.mime_type or "").startswith(FOTO_MIME):
        return True
    return False


def _risposta_al_bot(msg, bot_id):
    rip = msg.reply_to_message
    if not rip:
        return False
    autore = getattr(rip, "from_user", None)
    return bool(autore and autore.id == bot_id)


async def _menziona(msg, bot, testo):
    ent = msg.entities or msg.caption_entities or []
    if not ent:
        return False
    try:
        mio = (await bot.me()).username.lower()
    except Exception:
        return False
    for e in ent:
        if e.type == "mention":
            frammento = testo[e.offset:e.offset + e.length].lstrip("@").lower()
```
