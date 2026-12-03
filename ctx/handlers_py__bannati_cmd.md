# handlers.py — bannati_cmd

```
@admin_router.message(Command("bannati"))
async def bannati_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await _mostra_bannati(msg, 0, edit=False)

# ==================== LOG ATTIVITA ====================
AZIONI = {
    "add": "lista aggiunta",
    "bulk_add": "import massivo",
    "del_lists": "liste eliminate",
    "consegna": "lista consegnata",
    "thanks": "ringraziamento ricevuto",
    "thanks_miss": "ringraziamento mancante",
    "thanks_man": "ringraziamento forzato",
    "reclamo": "reclamo in gruppo",
    "pun_notify": "avviso punizione",
    "revoca": "assegnazione revocata",
    "ban": "utente bannato",
    "admin_add": "admin aggiunto",
    "admin_add_name": "admin aggiunto per username",
    "admin_del": "admin rimosso",
    "admin_del_name": "admin rimosso per username",
    "anon_verify": "verifica admin anonimo",
    "silenzio": "fascia silenzio",
}

```
