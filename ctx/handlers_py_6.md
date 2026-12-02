# handlers.py — parte 6/10

```
        attuale = await db.get_int("thanks_min")
        await state.set_state(SetTxt.minuti)
        await _edit(cb.message, f"Minuti a disposizione per ringraziare: <b>{attuale}</b>.\n\n"
                                f"Mandami il nuovo numero." + HINT, kb.nav("a:frasi"))
        return
    voce = FRASI.get(chiave)
    if not voce:
        return await cb.answer("Frase non valida", show_alert=True)
    etichetta, stato, setting, segnaposto, *significati = voce
    legenda = "\n".join(f"<code>{s}</code> → {m}"
                        for s, m in zip(segnaposto.split(), significati))
    await cb.answer()
    attuale = _esc(await db.get_setting(setting))
    await state.set_state(stato)
    await _edit(cb.message, f"<b>{etichetta}</b>\n\n<b>Attuale</b>\n{attuale}\n\n"
                            f"<b>Segnaposto che puoi usare</b>\n{legenda}\n\n"
                            f"Sono pezzi che il bot riempie da solo: lasciali tra graffe, "
                            f"spostali o togli quelli che non ti servono.\n"
                            f"Mandami il nuovo testo." + HINT, kb.nav("a:frasi"))

@admin_router.message(StateFilter(
    SetTxt.welcome, SetTxt.consegna, SetTxt.richiesta, SetTxt.ok, SetTxt.ko,
    SetTxt.deny, SetTxt.not_member, SetTxt.nolist, SetTxt.broken,
    SetTxt.privato, SetTxt.reclamo))
async def set_frase(msg: Message, state: FSMContext):
    stato = await state.get_state()
    setting = None
    for _chiave, (_e, s, k, *_r) in FRASI.items():
        if s.state == stato:
            setting = k
            break
    if not setting:
        await state.clear()
        return await msg.answer("Frase non riconosciuta, riapri le impostazioni.",
                                reply_markup=await kb.admin_menu())
    if not (msg.text or "").strip():
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:frasi"))
    await db.set_setting(setting, msg.html_text)
    await state.clear()
    await msg.answer("Frase aggiornata.", reply_markup=await _frasi_kb())

@admin_router.message(SetTxt.minuti)
async def set_minuti(msg: Message, state: FSMContext):
    n = (msg.text or "").strip()
    if not n.isdigit() or int(n) < 1:
        return await msg.answer("Serve un numero di minuti maggiore di zero.",
                                reply_markup=kb.nav("a:frasi"))
    await db.set_setting("thanks_min", n)
    await state.clear()
    await msg.answer(f"Tempo di ringraziamento impostato a {n} minuti.",
                     reply_markup=await _frasi_kb())

# ==================== PUNIZIONE MANCATO RINGRAZIAMENTO ====================
PUN_HINT = ("\n\nSegnaposto: <code>{user}</code> menzione dell'utente, <code>{name}</code> "
            "nome, <code>{id}</code> ID, <code>{minuti}</code> minuti, "
            "<code>{punizione}</code> punizione, <code>{lista}</code> numero lista, "
            "<code>{quando}</code> data e ora.")

async def _pun_text():
    punizione = _esc(await db.get_setting("punizione"))
    gruppo = await db.get_setting("pun_gruppo")
    admin = await db.get_setting("pun_admin")
    destinatari = set(config.SUPER_ADMINS)
    for r in await db.all_admins():
        destinatari.add(r["user_id"])
    return ("<b>⚖️ Punizione per mancato ringraziamento</b>\n\n"
            "Allo scadere dei minuti il bot non lancia comandi a bot esterni: avvisa nel "
            "gruppo l'utente e manda un privato a tutti gli admin e superadmin, che "
            "applicano la punizione a mano.\n\n"
            f"<b>Punizione impostata</b>\n{punizione}\n\n"
            f"<b>Messaggio nel gruppo</b>\n{gruppo}\n\n"
            f"<b>Messaggio agli admin</b>\n{admin}\n\n"
            f"Destinatari del privato: <b>{len(destinatari)}</b> admin e superadmin.")

async def _pun_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Cambia punizione", callback_data="pun:azione")],
        [InlineKeyboardButton(text="✏️ Messaggio nel gruppo", callback_data="pun:gruppo")],
        [InlineKeyboardButton(text="✏️ Messaggio agli admin", callback_data="pun:admin")],
        [InlineKeyboardButton(text="🧪 Prova messaggio admin", callback_data="pun:prova")],
        [InlineKeyboardButton(text="♻️ Ripristina predefiniti", callback_data="pun:reset")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ])

@admin_router.callback_query(F.data == "a:pun")
async def cb_pun(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _pun_text(), await _pun_kb())

@admin_router.callback_query(F.data.startswith("pun:"))
async def cb_pun_act(cb: CallbackQuery, state: FSMContext):
    cosa = cb.data.split(":")[1]
    if cosa == "azione":
        await cb.answer()
        attuale = _esc(await db.get_setting("punizione"))
        await state.set_state(SetTxt.punizione)
        return await _edit(cb.message, "Che punizione si applica a chi non ringrazia?\n\n"
                                       f"Attuale: <b>{attuale}</b>\n\n"
                                       "Testo libero e breve: ammonizione, muto 24 ore, ban, "
                                       "richiamo ufficiale... entra in entrambi i messaggi." + HINT,
                          kb.nav("a:pun"))
    if cosa == "gruppo":
        await cb.answer()
        await state.set_state(SetTxt.pun_gruppo)
        return await _edit(cb.message,
                           "Messaggio mandato <b>nel gruppo</b>, taggando l'utente."
                           + PUN_HINT + HINT, kb.nav("a:pun"))
    if cosa == "admin":
        await cb.answer()
        await state.set_state(SetTxt.pun_admin)
        return await _edit(cb.message,
                           "Messaggio mandato <b>in privato agli admin</b>."
                           + PUN_HINT + HINT, kb.nav("a:pun"))
    if cosa == "prova":
        minuti = await db.get_int("thanks_min")
        valori = {"user": "@prova", "name": "Mario Rossi", "id": 123456789,
                  "minuti": minuti,
                  "punizione": _esc(await db.get_setting("punizione")),
                  "lista": 42,
                  "quando": _ora(dt.datetime.now(dt.timezone.utc))}
        testo = _fmt(await db.get_setting("pun_admin"), **valori)
        if cb.from_user.id == kb.ANON_ID:
            destinatario = cb.message.chat.id
        else:
            destinatario = cb.from_user.id
        try:
            await cb.message.bot.send_message(destinatario, testo,
                                              link_preview_options=NO_PREVIEW)
            nota = ("Prova inviata qui nel gruppo (scrivi in anonimo)"
                    if cb.from_user.id == kb.ANON_ID else "Prova inviata in privato")
            await cb.answer(nota)
        except Exception as e:
            await cb.answer(f"Invio non riuscito: {type(e).__name__}", show_alert=True)
        return
    if cosa == "reset":
        for chiave in ("punizione", "pun_gruppo", "pun_admin"):
            await db.set_setting(chiave, db.DEFAULTS[chiave])
        await cb.answer("Predefiniti ripristinati")
        return await _edit(cb.message, await _pun_text(), await _pun_kb())
    await cb.answer("Azione sconosciuta", show_alert=True)

@admin_router.message(SetTxt.punizione)
async def set_punizione(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    if len(t) > 80:
        return await msg.answer("Tienilo sotto gli 80 caratteri: va dentro due frasi.",
                                reply_markup=kb.nav("a:pun"))
    await db.set_setting("punizione", t)
    await state.clear()
    await msg.answer(f"Punizione impostata: <b>{_esc(t)}</b>",
                     reply_markup=await _pun_kb())

@admin_router.message(SetTxt.pun_gruppo)
async def set_pun_gruppo(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    await db.set_setting("pun_gruppo", msg.html_text)
    await state.clear()
    await msg.answer("Messaggio per il gruppo aggiornato.", reply_markup=await _pun_kb())

@admin_router.message(SetTxt.pun_admin)
async def set_pun_admin(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    await db.set_setting("pun_admin", msg.html_text)
    await state.clear()
    await msg.answer("Messaggio per gli admin aggiornato.", reply_markup=await _pun_kb())

# ==================== BARZELLETTE (impostazioni) ====================
async def _joke_text():
    acceso = await db.get_int("joke_on")
    api = _esc(await db.get_setting("joke_api"))
    testo = _esc(await db.get_setting("joke_testo"))
    return ("<b>🤡 Barzellette sul tag</b>\n\n"
            "Quando il bot viene taggato nel gruppo per <b>chiedere una lista</b> risponde "
            "con una battuta e poi con la frase finale.\n"
            "Quando invece lo si tagga per ringraziare non parte nessuna barzelletta: "
            "lo decide il classificatore.\n\n"
            f"Stato: <b>{'ATTIVE' if acceso else 'SPENTE'}</b>\n"
            f"Riserva interna: <b>{len(BARZELLETTE)}</b> battute in italiano\n\n"
            f"<b>Frase finale</b>\n{testo}\n\n"
            f"<b>Servizio esterno</b>\n{api or 'nessuno (solo riserva interna)'}\n\n"
            "Servizio predefinito: archivio Battute.json su GitHub, in italiano. "
            "Se non risponde, il bot usa la riserva interna.")

async def _joke_kb():
    acceso = await db.get_int("joke_on")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=("⛔ Spegni barzellette" if acceso else "✅ Accendi barzellette"),
                              callback_data="j:toggle")],
        [InlineKeyboardButton(text="✏️ Frase finale", callback_data="j:testo")],
        [InlineKeyboardButton(text="🌐 Servizio esterno", callback_data="j:api")],
        [InlineKeyboardButton(text="🎲 Prova ora", callback_data="j:prova")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ])

@admin_router.callback_query(F.data == "a:joke")
async def cb_joke(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _joke_text(), await _joke_kb())

@admin_router.callback_query(F.data.startswith("j:"))
async def cb_joke_act(cb: CallbackQuery, state: FSMContext):
    cosa = cb.data.split(":")[1]
    if cosa == "toggle":
        await cb.answer("Aggiornato")
        cur = await db.get_int("joke_on")
        await db.set_setting("joke_on", "0" if cur else "1")
        return await _edit(cb.message, await _joke_text(), await _joke_kb())
    if cosa == "prova":
        await cb.answer("Eccola")
        battuta = await _barzelletta()
        coda = _fmt(await db.get_setting("joke_testo"),
                    name=_esc(cb.from_user.first_name or "bello"))
        return await _edit(cb.message, f"{battuta}\n\n{coda}\n\n—————\n{await _joke_text()}",
                           await _joke_kb())
    if cosa == "testo":
        await cb.answer()
        await state.set_state(SetTxt.joke_testo)
        return await _edit(cb.message, "Mandami la frase finale della barzelletta.\n\n"
                                       "Segnaposto: <code>{name}</code> (nome di chi ha taggato)."
                                       + HINT, kb.nav("a:joke"))
    if cosa == "api":
        await cb.answer()
        await state.set_state(SetTxt.joke_api)
        return await _edit(cb.message,
                           "Mandami l'indirizzo di un servizio di battute <b>in italiano</b>, "
                           "oppure <code>-</code> per usare solo la riserva interna.\n\n"
                           "Formati accettati: campo <code>joke</code>, campo <code>jokes</code> "
                           "con elenco, o elenco diretto. Attuale predefinito: archivio "
                           "Battute.json." + HINT, kb.nav("a:joke"))
    await cb.answer("Azione sconosciuta", show_alert=True)

@admin_router.message(SetTxt.joke_testo)
async def set_joke_testo(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_testo", msg.html_text)
    await state.clear()
    await msg.answer("Frase finale aggiornata.", reply_markup=await _joke_kb())

@admin_router.message(SetTxt.joke_api)
async def set_joke_api(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if t and t != "-" and not t.startswith("http"):
        return await msg.answer("Serve un indirizzo che inizi con http, oppure <code>-</code>.",
                                reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_api", "" if t == "-" else t)
    await state.clear()
    await msg.answer("Servizio aggiornato." if t != "-" else "Uso solo la riserva interna.",
                     reply_markup=await _joke_kb())

# ==================== COMANDI ELENCO ====================
@admin_router.message(Command("elenco"))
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


# ==================== INSERIMENTO LISTE ====================
@admin_router.message(Command("aggiungi"))
async def add_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer("Che tipo di lista vuoi inserire?", reply_markup=kb.kinds())

@admin_router.callback_query(F.data == "a:add")
async def cb_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())

PROMPT = {
    "m3u": (Add.m3u,
            "Mandami il link M3U.\n\n"
            "Va bene qualsiasi forma: <code>.m3u</code>, <code>.m3u8</code>, oppure "
            "<code>get.php?username=...&amp;password=...&amp;type=m3u_plus</code>.\n"
            "Puoi anche incollare più link, uno per riga."),
    "xtream": (Add.x_server,
               "Mandami indirizzo e porta del pannello.\n\n"
               "Esempio: <code>http://host:8080</code>\n"
               "Per più liste: indirizzo, utente e password, una lista ogni tre righe, "
               "separate da una riga vuota."),
    "stalker": (Add.s_portal,
                "Mandami indirizzo e porta del portale.\n\n"
                "Esempio: <code>http://host:8080/c/</code>\n"
```
