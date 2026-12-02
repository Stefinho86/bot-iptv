# handlers.py — parte 1/23

```
import asyncio
import datetime as dt
import io
import random
import shutil
import json
import re
import uuid
import inspect
from html import escape as _esc
from pathlib import Path
from zoneinfo import ZoneInfo

import aiohttp
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandStart, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (Message, CallbackQuery, FSInputFile,
                           InlineKeyboardMarkup, InlineKeyboardButton,
                           LinkPreviewOptions)

import classificatore
import db
import config
import orario
import utils as kb
from services import detect, detect_many, ocr_bytes, preview, test_list
from utils import IsAdmin, Trigger, NotCommand, AnonUnverified, Ringrazia

page_router = Router()
admin_router = Router()
admin_router.message.filter(IsAdmin())
admin_router.callback_query.filter(IsAdmin())
anon_router = Router()
user_router = Router()

BUSY = set()
TMP = {}
BULK = {}
MULTI = {}
DSEL = {}

ROMA = ZoneInfo("Europe/Rome")

MAC_RE = re.compile(r"^(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
SEGNAPOSTO_RE = re.compile(r"\{(\w+)\}")

HINT = "\n\nScrivi /annulla per interrompere."

MAX_ANTEPRIMA = 15
PER_PAGE = 10
PER_PAGE_MAN = 8
PER_PAGE_HIST = 8

NONMOD = object()
NO_PREVIEW = LinkPreviewOptions(is_disabled=True)

BARZELLETTE = [
    "Un uomo entra in un bar e chiede un caffè. Il barista: «Decaffeinato?» "
    "«No, grazie, lo prendo qui.»",
    "Perché gli italiani non usano il GPS? Perché conoscono già tutte le scorciatoie "
    "e tutte le scuse.",
    "«Dottore, mi sento come un ponte.» «E cosa c'è sotto?» «L'acqua, dottore.»",
    "Al ristorante: «Cameriere, questo pollo è duro!» «E chi se ne frega, mica deve "
    "fare la caccia.»",
    "Perché il mare è salato? Perché ci hanno pisciato dentro i pesci per secoli.",
    "«Mamma, mi compri il gelato?» «No.» «E allora lo rubo.» «E allora compralo.»",
    "Un uomo va dal medico: «Dottore, quando mi alzo la mattina mi gira la testa.» "
    "«E chi te lo dice di alzarti?»",
    "Perché le donne vivono più degli uomini? Perché non devono sposarsi con un uomo.",
    "«Pronto, è il 118? Mia moglie sta per partorire!» «Respiri, signore.» "
    "«E poi?» «E poi si calmi, non è lei che deve partorire.»",
    "Un ubriaco entra in un bar alle nove del mattino e chiede un bicchiere d'acqua. "
    "Il barista lo guarda: «Ti senti bene?»",
    "Perché l'italiano medio mette il sale nel caffè? Perché ha sentito che fa bene "
    "alla pressione e lui non si fida di nessuno.",
    "«Come si chiama suo figlio?» «Mario, come il padre.» «E il padre?» «Mario.» "
    "«E suo marito?» «Mario.» «E lei?» «Maria.»",
    "Un uomo dice alla moglie: «Ho comprato una macchina nuova.» «E i soldi?» "
    "«Quelli li ho comprati dopo.»",
    "Perché il pesce non prende mai il raffreddore? Perché sta sempre in acqua e "
    "non si scopre.",
    "«Cameriere, c'è una mosca nel mio piatto.» «Normale, signore, il pesce è fresco.»",
    "Pierino torna da scuola: «Mamma, oggi ho preso dieci!» «In cosa?» «In condotta, "
    "però dieci.»",
    "Un tizio in farmacia: «Avete qualcosa per l'insonnia?» «Sì, questo.» "
    "«Funziona?» «Boh, io non lo uso mai.»",
    "Perché il caffè è meglio del sesso? Perché dopo non devi fumare e non devi "
    "chiamarlo il giorno dopo.",
    "«Dottore, mia moglie crede di essere un frigorifero.» «E da quanto?» «Da quando "
    "ha chiuso la porta e non parla più.»",
    "Un siciliano a Milano: «Scusi, per il Duomo?» «Sempre dritto.» «E chi si ferma?»",
    "Perché gli uomini amano le donne con il senso dell'umorismo? Perché così almeno "
    "una delle due ride.",
    "«Caro, mi trovi bella?» «Sì.» «E intelligente?» «Adesso non esageriamo.»",
    "Un prete in motorino viene fermato: «Patente e libretto.» «Guardi che sono un "
    "prete.» «E allora?» «E allora benedico la macchina.»",
    "Perché il matrimonio è come un assedio? Perché chi sta fuori vuole entrare e "
    "chi sta dentro vuole uscire.",
    "«Cameriere, il vino sa di tappo.» «Signore, è il tappo.»",
    "Un uomo al bar: «Un caffè e un bicchiere d'acqua.» «Per il caffè?» «No, per "
    "il bicchiere.»",
    "Perché a Napoli il mare è azzurro? Perché è tifoso.",
    "«Mamma, papà è caduto dalle scale!» «Si è fatto male?» «No, è caduto "
    "dall'ultimo gradino.»",
    "Un tizio al telefono: «Pronto, parlo con l'idraulico?» «Sì.» «Ho il lavandino "
    "otturato.» «E io che c'entro, mica l'ho otturato io.»",
    "Perché gli italiani scrivono le ricette? Perché non si fidano di chi cucina "
    "meglio di loro.",
    "«Dottore, ho perso la memoria.» «E da quando?» «Da quando? Da quando cosa?»",
    "Un uomo entra in banca: «Vorrei aprire un conto.» «Certo, quanto versa?» "
    "«Un litro.»",
    "Perché il gallo canta all'alba? Perché non ha il telefono e non può mettere "
    "la sveglia.",
    "«Caro, se morissi rifaresti il matrimonio?» «Con chi?» «Con te.» «Ah.»",
    "Perché i pesci non giocano a calcio? Perché hanno paura del portiere "
    "che è un polpo.",
    "Un tizio al ristorante: «Cameriere, questo vino è tappato.» «Ma è acqua.» "
    "«Appunto, è tappata.»",
]

_ULTIMA = [""]

class Add(StatesGroup):
    m3u = State()
    x_server = State()
    x_user = State()
    x_pass = State()
    s_portal = State()
    s_mac = State()
    confirm = State()
    bulk = State()

class SetTxt(StatesGroup):
    welcome = State()
    deny = State()
    not_member = State()
    consegna = State()
    richiesta = State()
    ok = State()
    ko = State()
    nolist = State()
    broken = State()
    privato = State()
    reclamo = State()
    minuti = State()
    punizione = State()
    pun_gruppo = State()
    pun_admin = State()
```
