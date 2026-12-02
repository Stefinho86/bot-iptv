# handlers.py — parte 35/56

```
async def elenco_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    pagina = int(p[1]) - 1 if len(p) > 1 and p[1].strip().isdigit() else 0
    await _mostra_utenti(msg, max(0, pagina), edit=False)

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

def _log_txt(righe):
    out = ["LOG ATTIVITA-LISTE PIAZZA ANDROID ITA", ""]
    for r in reversed(righe):
        quando = _ora(r["ts"])
        chi = f"@{r['username']}" if r["username"] else (r["full_name"] or str(r["actor"]))
        cosa = AZIONI.get(r["action"], r["action"])
        det = f" · {r['detail']}" if r["detail"] else ""
        out.append(f"{quando} · {chi} · {cosa}{det}")
    out.append("")
    out.append(f"Totale righe: {len(righe)}")
    return "\n".join(out)

async def _manda_log(target):
    righe = await db.all_logs()
    path = Path("/tmp/log_attivita.txt")
    path.write_text(_log_txt(righe), encoding="utf-8")
    await target.answer_document(FSInputFile(path),
                                 caption=f"Log attività: {len(righe)} righe")

@admin_router.message(Command("log"))
async def log_cmd(msg: Message):
    await _manda_log(msg)

@admin_router.callback_query(F.data == "a:log")
async def cb_log(cb: CallbackQuery):
    await cb.answer()
    await _manda_log(cb.message)

```
