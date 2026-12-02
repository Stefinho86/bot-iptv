# handlers.py — parte 1/58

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
```
