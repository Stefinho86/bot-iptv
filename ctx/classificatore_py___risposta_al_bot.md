# classificatore.py — _risposta_al_bot

```
def _risposta_al_bot(msg, bot_id):
    rip = msg.reply_to_message
    if not rip:
        return False
    autore = getattr(rip, "from_user", None)
    return bool(autore and autore.id == bot_id)


```
