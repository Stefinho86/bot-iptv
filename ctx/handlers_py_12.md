# handlers.py — parte 12/58

```
                        return testo
    except Exception as e:
        print(f"barzelletta: {type(e).__name__}: {e}")
    return _barzelletta_interna()

def _kbd_privato(me):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✍️ Scrivimi in privato",
                             url=f"https://t.me/{me.username}")]])

async def _vai_privato(msg, bot, battuta=True, extra=""):
    """Nel gruppo il bot non consegna mai: barzelletta e pulsante per il privato."""
    nome = _esc(msg.from_user.first_name or "bello")
    parti = [extra] if extra else []
    if battuta and await db.get_int("joke_on") == 1:
        parti.append(await _barzelletta())
        parti.append(_fmt(await db.get_setting("joke_testo"), name=nome))
    elif not extra:
        parti.append(_fmt(await db.get_setting("ph_privato"), name=nome))
    try:
        await msg.reply("\n\n".join(parti),
                        reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception as e:
        print(f"vai_privato: {type(e).__name__}: {e}")

async def _conferma_grazie(msg, bot, registrato=True):
    testo = ("🙏 Grazie a te! Ringraziamento registrato."
             if registrato else "🙏 Prego!")
    try:
        await msg.reply(testo, reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception:
        pass

async def _reclamo(msg, bot):
    testo = _fmt(await db.get_setting("ph_reclamo"),
                 name=_esc(msg.from_user.first_name or "bello"),
                 bot=await _bot_tag(bot))
    try:
        await msg.reply(testo, reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception:
        pass

# ============================================================
# FINE BLOCCO 1 — nel tuo file, subito dopo, c'è:
# # ==================== PAGINE ====================
# ============================================================

# ==================== PAGINE ====================
async def _sono_admin(cb):
    """Risponde solo se NON e' admin: e' l'unica risposta in quel caso."""
    try:
        if await kb.is_admin_cb(cb):
            return True
    except Exception as e:
        await _avvisa(cb, e)
        return True
    try:
```
