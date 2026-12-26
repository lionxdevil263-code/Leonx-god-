# ═══════════════════════════════════════════════════════════════
#  LUFFY CREW MULTI-BOT v3.1 — RENDER + SS PING + SONG + HYBRID
#  Prefix: .   |  PTB v20.x / v21.x + Optional Pyrogram Userbot
# ═══════════════════════════════════════════════════════════════
import asyncio
import ast
import json
import logging
import os
import random
import tempfile
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from html import escape as esc
from typing import Any, Dict, List, Optional, Set, Tuple

import aiohttp
from telegram import (
    Bot,
    ChatPermissions,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReactionTypeEmoji,
    Update,
)
from telegram.constants import ChatAction, ParseMode
from telegram.error import BadRequest, Forbidden, RetryAfter
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

try:
    from telegram import ReplyParameters
    HAS_RP = True
except ImportError:
    HAS_RP = False

try:
    from pyrogram import Client as PyroClient
    from pyrogram import filters as pyro_filters
    HAS_PYRO = True
except ImportError:
    PyroClient = None
    pyro_filters = None
    HAS_PYRO = False

try:
    import yt_dlp
    HAS_YTDLP = True
except ImportError:
    yt_dlp = None
    HAS_YTDLP = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("luffy")

# ─────────────── CONFIG (NO INPUT PROMPTS — RENDER SAFE) ────────────────
OWNER_ID: int = int(os.getenv("OWNER_ID", "6746030040"))
MAIN_TOKEN: str = os.getenv("BOT_TOKEN", "9085733577:AAGA3pNG1vJ6KYrlH7BBppm-UZmVYVrTL9E")
API_ID: int = int(os.getenv("API_ID", "34640941"))
API_HASH: str = os.getenv("API_HASH", "8271ede093e2d7ec0d021872448da126")
SESSION_STRING: str = os.getenv("TELEGRAM_SESSION_STRING", "").strip()

DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "Sk-f41e002b9df44cac85a34792f146d951")
DEEPSEEK_MODEL: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

BOTS_FILE = "bots.json"
SUDO_FILE = "sudo_users.json"
TARGETS_FILE = "targets.json"
PFP_FILE = "pfp_loops.json"
WARNS_FILE = "warns.json"

AUTH_MSG = "𓆩💢𓆪 SAY LUFFY DADDY FIRST"
OWNER_ONLY = "🚫 ᴏɴʟʏ ꜱᴇʀᴠᴇʀ ᴏᴡɴᴇʀ ¡!"
DEFAULT_SPEED = 3
SPEED_MAP = {1: 5.0, 2: 3.0, 3: 2.0, 4: 1.0, 5: 0.3, 6: 0.0}

# ─────────────── RATEGUARD ────────────────
class RateGuard:
    GLOBAL_RATE = 80
    GLOBAL_BURST = 90
    MAX_CONC = 120
    CHAT_RATE = 6.5
    CHAT_BURST = 10
    CHAT_WINDOW = 1.0
    CHAT_CEILING = 28
    _INVIS = ["\u200b", "\u200c", "\u200d", "\u2060", "\ufeff",
              "\u00ad", "\u034f", "\u17b5", "\u180e", "\u3164"]

    def __init__(self, bid, rate=None, burst=None, conc=None):
        self.bot_id = bid
        self.base_rate = rate or self.GLOBAL_RATE
        self.rate = self.base_rate
        self.capacity = float(burst or self.GLOBAL_BURST)
        self.tokens = self.capacity
        self.last_refill = time.monotonic()
        self._sem = asyncio.Semaphore(conc or self.MAX_CONC)
        self._lk = asyncio.Lock()
        self._flood_until = 0.0
        self._penalty = 0.0
        self._errors = deque(maxlen=128)
        self._chat_slow = {}
        self._chat_lk = {}
        self._chat_tok = {}
        self._chat_refill = {}
        self._chat_window = {}
        self._rng = random.Random(bid ^ 0xC0FFEE)

    def _chat_lock(self, cid):
        lk = self._chat_lk.get(cid)
        if lk is None:
            lk = asyncio.Lock()
            self._chat_lk[cid] = lk
        return lk

    async def _chat_gate(self, cid):
        async with self._chat_lock(cid):
            now = time.monotonic()
            slow = self._chat_slow.get(cid, 0.0)
            r = self.CHAT_RATE / (1.0 + slow)
            tok = self._chat_tok.get(cid, float(self.CHAT_BURST))
            ref = self._chat_refill.get(cid, now)
            tok = min(float(self.CHAT_BURST), tok + (now - ref) * r)
            self._chat_refill[cid] = now
            win = self._chat_window.setdefault(cid, deque())
            while win and now - win[0] > self.CHAT_WINDOW:
                win.popleft()
            if len(win) >= self.CHAT_CEILING:
                sf = self.CHAT_WINDOW - (now - win[0])
                if sf > 0:
                    await asyncio.sleep(max(0.02, sf))
                now = time.monotonic()
                while win and now - win[0] > self.CHAT_WINDOW:
                    win.popleft()
            wait = 0.0
            if tok < 1.0:
                wait = (1.0 - tok) / r
            self._chat_tok[cid] = max(0.0, tok - 1.0)
            self._chat_refill[cid] = now
        if wait > 0:
            await asyncio.sleep(wait + self._rng.uniform(0, 0.0008))
        async with self._chat_lock(cid):
            self._chat_window.setdefault(cid, deque()).append(time.monotonic())

    async def _gate(self):
        async with self._lk:
            now = time.monotonic()
            self.tokens = min(self.capacity, self.tokens + (now - self.last_refill) * self.rate)
            self.last_refill = now
            wait = 0.0
            if self.tokens < 1.0:
                wait = (1.0 - self.tokens) / self.rate
            n2 = time.monotonic()
            if self._flood_until > n2:
                wait = max(wait, self._flood_until - n2)
            if wait > 0:
                await asyncio.sleep(wait + self._rng.uniform(0, 0.0008))
                self.last_refill = time.monotonic()
            self.tokens = max(0.0, self.tokens - 1.0)

    def _on_flood(self, ra, cid=None):
        now = time.monotonic()
        self._flood_until = now + min(float(ra), 2.5)
        self._penalty = min(2.5, self._penalty * 1.5 + 0.05)
        self._errors.append(now)
        if cid is not None:
            self._chat_slow[cid] = min(4.0, self._chat_slow.get(cid, 0) + 0.5)
        recent = [t for t in self._errors if now - t < 30]
        if len(recent) >= 4:
            self.rate = max(14.0, self.rate * 0.9)
            self.tokens = min(self.tokens, 18.0)
        else:
            self.rate = min(self.base_rate, self.rate + 2.0)

    def _on_success(self, cid=None):
        if self._penalty > 0:
            self._penalty *= 0.97
        if self.rate < self.base_rate:
            self.rate = min(self.base_rate, self.rate + 0.6)
        if cid is not None and cid in self._chat_slow:
            self._chat_slow[cid] = max(0.0, self._chat_slow[cid] * 0.85)

    async def _wrap(self, coro, *a, **kw):
        cid = kw.get("chat_id")
        if cid is None and a and isinstance(a[0], int):
            cid = a[0]
        if isinstance(cid, int):
            await self._chat_gate(cid)
        async with self._sem:
            await self._gate()
            for _ in range(5):
                try:
                    r = await coro(*a, **kw)
                    self._on_success(cid)
                    return r
                except RetryAfter as e:
                    ra = float(getattr(e, "retry_after", 1.0))
                    self._on_flood(ra, cid)
                    await asyncio.sleep(ra * (1 + self._rng.uniform(0, 0.15)))
                except (Forbidden, BadRequest):
                    return None
                except Exception:
                    await asyncio.sleep(0.01 + self._rng.uniform(0, 0.01))
            return None

    async def send_message(self, bot, cid, text, **kw):
        return await self._wrap(bot.send_message, cid, text, **kw)
    async def set_chat_title(self, bot, cid, t):
        return await self._wrap(bot.set_chat_title, cid, t[:128])
    async def set_chat_photo(self, bot, cid, p):
        return await self._wrap(bot.set_chat_photo, cid, photo=p)
    async def set_chat_description(self, bot, cid, d):
        return await self._wrap(bot.set_chat_description, cid, d[:255])
    async def send_photo(self, bot, cid, p, **kw):
        return await self._wrap(bot.send_photo, cid, p, **kw)
    async def send_video(self, bot, cid, v, **kw):
        return await self._wrap(bot.send_video, cid, v, **kw)
    async def send_audio(self, bot, cid, a, **kw):
        return await self._wrap(bot.send_audio, cid, a, **kw)
    async def delete_message(self, bot, cid, mid):
        return await self._wrap(bot.delete_message, cid, mid)
    async def set_message_reaction(self, bot, **kw):
        return await self._wrap(bot.set_message_reaction, **kw)
    async def restrict_chat_member(self, bot, *a, **kw):
        return await self._wrap(bot.restrict_chat_member, *a, **kw)
    async def ban_chat_member(self, bot, *a, **kw):
        return await self._wrap(bot.ban_chat_member, *a, **kw)
    async def unban_chat_member(self, bot, *a, **kw):
        return await self._wrap(bot.unban_chat_member, *a, **kw)
    async def promote_chat_member(self, bot, *a, **kw):
        return await self._wrap(bot.promote_chat_member, *a, **kw)
    async def set_chat_permissions(self, bot, *a, **kw):
        return await self._wrap(bot.set_chat_permissions, *a, **kw)
    async def pin_chat_message(self, bot, *a, **kw):
        return await self._wrap(bot.pin_chat_message, *a, **kw)
    async def unpin_chat_message(self, bot, *a, **kw):
        return await self._wrap(bot.unpin_chat_message, *a, **kw)
    def suffix(self, i):
        return self._INVIS[i % len(self._INVIS)]

_guards: dict = {}
def get_limiter(bid):
    g = _guards.get(bid)
    if g is None:
        g = RateGuard(bid)
        _guards[bid] = g
    return g

# ─────────────── STORAGE ────────────────
ALL_BOTS: List[Dict[str, Any]] = []
SUDO_USERS: Set[int] = set()
TARGETS: Dict[str, Dict[str, int]] = {}
TASKS: Dict[Tuple[int, str], List[asyncio.Task]] = {}
RAID_TARGETS: Dict[Tuple[int, int], List[str]] = {}
REPLY_ONLY: Dict[Tuple[int, int], str] = {}
PFP_LOOPS: Dict[int, asyncio.Task] = {}
SAVED_PFP: Dict[int, List[str]] = {}
WARNS: Dict[int, Dict[int, int]] = {}
ANTILINK: Dict[int, bool] = {}
WELCOME: Dict[int, Dict[str, Any]] = {}
SPEED_LEVEL: Dict[int, int] = {}
START_TIME = time.time()
USERBOT_CLIENT: Optional[Any] = None
USERBOT_STATUS = "OFF (set TELEGRAM_SESSION_STRING)"

def _load(p, d):
    try:
        with open(p) as f:
            return json.load(f)
    except Exception:
        return d

def _save(p, d):
    try:
        with open(p, "w") as f:
            json.dump(d, f)
    except Exception as e:
        log.warning(f"save {p}: {e}")

def load_all():
    global SUDO_USERS, TARGETS, SAVED_PFP, WARNS
    SUDO_USERS = set(_load(SUDO_FILE, {"users": []}).get("users", []))
    TARGETS = _load(TARGETS_FILE, {})
    raw_pfp = _load(PFP_FILE, {})
    for k, v in raw_pfp.items():
        try:
            SAVED_PFP[int(k)] = list(v)
        except Exception:
            pass
    raw_warns = _load(WARNS_FILE, {})
    for ck, uv in raw_warns.items():
        try:
            WARNS[int(ck)] = {int(uk): int(w) for uk, w in uv.items()}
        except Exception:
            pass

def save_sudo():
    _save(SUDO_FILE, {"users": list(SUDO_USERS)})

def save_targets():
    _save(TARGETS_FILE, TARGETS)

def save_pfp():
    _save(PFP_FILE, {str(k): list(v) for k, v in SAVED_PFP.items()})

def save_warns():
    _save(WARNS_FILE, {str(c): {str(u): w for u, w in uw.items()} for c, uw in WARNS.items()})

def load_bots():
    for b in _load(BOTS_FILE, {"bots": []}).get("bots", []):
        if b.get("token"):
            ALL_BOTS.append({
                "token": b["token"],
                "bot_id": b.get("bot_id", 0),
                "username": b.get("username", ""),
                "bot": None,
                "app": None,
                "guard": None,
            })

def save_bots():
    _save(BOTS_FILE, {
        "bots": [{"token": b["token"], "bot_id": b["bot_id"], "username": b["username"]} for b in ALL_BOTS]
    })

# ─────────────── AUTH ────────────────
def is_auth(uid):
    return uid == OWNER_ID or uid in SUDO_USERS

def only_sudo(fn):
    async def w(u, c, *a, **k):
        if not u.effective_user:
            return
        if not is_auth(u.effective_user.id):
            try:
                await u.effective_message.reply_text(AUTH_MSG)
            except Exception:
                pass
            return
        return await fn(u, c, *a, **k)
    return w

def only_owner(fn):
    async def w(u, c, *a, **k):
        if not u.effective_user:
            return
        if u.effective_user.id != OWNER_ID:
            try:
                await u.effective_message.reply_text(OWNER_ONLY)
            except Exception:
                pass
            return
        return await fn(u, c, *a, **k)
    return w

# ─────────────── HELPERS ────────────────
def progress_bar(pct: int, width: int = 12) -> str:
    pct = max(0, min(100, pct))
    filled = round((pct / 100) * width)
    return "▰" * filled + "▱" * (width - filled) + f" {pct}%"

async def reply_safe(bot, cid, text, reply_to=None, **kw):
    try:
        if reply_to is not None:
            if HAS_RP:
                try:
                    return await bot.send_message(
                        cid, text, reply_parameters=ReplyParameters(message_id=reply_to), **kw
                    )
                except TypeError:
                    return await bot.send_message(cid, text, reply_to_message_id=reply_to, **kw)
            return await bot.send_message(cid, text, reply_to_message_id=reply_to, **kw)
        return await bot.send_message(cid, text, **kw)
    except (Forbidden, BadRequest):
        return None

def get_speed(cid):
    return SPEED_MAP.get(SPEED_LEVEL.get(cid, DEFAULT_SPEED), 2.0)

# ─────────────── BOT MGMT ────────────────
async def _bootstrap_bot(info):
    try:
        bot = Bot(info["token"])
        me = await bot.get_me()
        info["bot_id"] = me.id
        info["username"] = me.username or ""
        info["bot"] = bot
        info["guard"] = get_limiter(me.id)
        return True
    except Exception as e:
        log.error(f"bootstrap {info.get('token', '')[:10]}: {e}")
        return False

async def _spawn_child_app(info):
    try:
        c = Application.builder().token(info["token"]).build()
        c.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, raid_listener), group=1)
        await c.initialize()
        await c.start()
        await c.updater.start_polling(drop_pending_updates=True)
        info["app"] = c
        log.info(f"child spawned @{info['username']}")
    except Exception as e:
        log.warning(f"spawn {info.get('username', '?')}: {e}")

# ─────────────── TASK MGMT ────────────────
def register_tasks(cid, name, tasks):
    TASKS.setdefault((cid, name), []).extend(tasks)

def cancel_tasks(cid, name=None):
    n = 0
    for (c, tname), tlist in list(TASKS.items()):
        if c != cid:
            continue
        if name and tname != name:
            continue
        for t in tlist:
            if not t.done():
                t.cancel()
                n += 1
        TASKS.pop((c, tname), None)
    return n

async def run_bot_loops(cid, task_name, loop_fn):
    tasks = []
    for b in ALL_BOTS:
        if b["guard"] is None or b["bot"] is None:
            continue
        async def _r(bi=b):
            await asyncio.sleep(0.1)
            try:
                await loop_fn(bi, cid)
            except asyncio.CancelledError:
                return
            except Exception as e:
                log.debug(f"loop {bi.get('bot_id')}: {e}")
        tasks.append(asyncio.create_task(_r()))
    register_tasks(cid, task_name, tasks)
    return tasks

async def _each_bot(fn, *args):
    async def _r(b):
        try:
            await asyncio.sleep(0.1)
            if b["guard"] is None or b["bot"] is None:
                return None
            return await fn(b, *args)
        except Exception:
            return None
    if not ALL_BOTS:
        return []
    return await asyncio.gather(*[asyncio.create_task(_r(b)) for b in ALL_BOTS], return_exceptions=True)

# ─────────────── PERMISSIONS ────────────────
LOCKED = ChatPermissions(
    can_send_messages=False, can_send_audios=False, can_send_documents=False,
    can_send_photos=False, can_send_videos=False, can_send_video_notes=False,
    can_send_voice_notes=False, can_send_polls=False, can_send_other_messages=False,
    can_add_web_page_previews=False, can_change_info=False,
    can_invite_users=False, can_pin_messages=False,
)
UNLOCKED = ChatPermissions(
    can_send_messages=True, can_send_audios=True, can_send_documents=True,
    can_send_photos=True, can_send_videos=True, can_send_video_notes=True,
    can_send_voice_notes=True, can_send_polls=True, can_send_other_messages=True,
    can_add_web_page_previews=True, can_change_info=False,
    can_invite_users=True, can_pin_messages=False,
)
MUTED_PERMS = ChatPermissions(
    can_send_messages=False, can_send_audios=False, can_send_documents=False,
    can_send_photos=False, can_send_videos=False, can_send_polls=False,
    can_send_other_messages=False, can_add_web_page_previews=False,
)
UNMUTED_PERMS = ChatPermissions(
    can_send_messages=True, can_send_audios=True, can_send_documents=True,
    can_send_photos=True, can_send_videos=True, can_send_polls=True,
    can_send_other_messages=True, can_add_web_page_previews=True,
)

# ═══════════════════════════════════════════════════════════════
#  TEMPLATES (PRESERVED)
# ═══════════════════════════════════════════════════════════════
LN1E = ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘", "🌙", "🌚", "🌝", "🌛", "🌜"]
LN1W = ["𝗧ᴍᴋʙ", "𝗧ᴍᴋᴄ", "𝗥ᴀɴᴅ", "𝗕ᴋʟ", "𝗧ᴍʀ", "𝗟ᴜɴ𝗞ʜᴀ", "𝗠ᴀᴅᴇʀᴄʜᴏᴅ", "𝗕ꜱᴅᴋ",
        "𝗚ᴀɴᴅᴜ", "𝗧ᴍᴋᴄ𝗠ᴀᴄᴄʜᴀʀ", "𝗣ʟᴀʏ𝗚ɪʀʟ", "𝗔ꜱꜱ𝗛ᴏʟᴇ", "𝗡ɪɢɢᴀ", "𝗙ᴜᴄᴋ𝗬ᴏᴜ", "𝗣ᴇʀᴠᴇʀᴛ",
        "𝗦ᴛᴇᴘꜱɪꜱ", "𝗠ᴏᴛʜᴇʀ𝗙ᴜᴄᴋᴇʀ", "𝗕ᴏʙʙɪᴇ", "𝗕ᴀꜱᴛᴀʀᴅ", "𝗣ɪᴇᴄᴇ𝗢ꜰ𝗦ʜɪᴛ"]
LN1T = "𒈙🦋🌙⃤" * 70
def luffy_nc1(t): return f"•{random.choice(LN1E)}• {t} {random.choice(LN1W)} {LN1T}"

LN2E = ["☠️", "👾", "🫐", "✨", "🖤", "🤍", "💖", "❤️‍🔥", "🌺", "🌷", "🌸", "🛸", "🧃",
        "🍌", "🍁", "🌿", "🍀", "🔥", "🌋", "🌊", "❄️", "🌈", "🪐", "🪼"]
LN2T = "🈲∿∿∿" * 30
def luffy_nc2(t): return f"≼ {random.choice(LN2E)} ≽ {t} ʟꪊꪀᴅ ᥴʜᴜડ {LN2T}"

LN3E = ["🥱", "😱", "🤨", "😒", "😡", "🤬", "😤", "😮‍💨", "🥵", "🥶", "🤢", "🤮", "🫩",
        "😈", "👿", "👽", "🧃", "🧋", "🗻", "🃏", "💠"]
def luffy_nc3(t):
    e = random.choice(LN3E)
    return f"⪻{e}⪼ {t} ⪻{e}⪼"

LN4E = ["🇦🇨", "🇦🇩", "🇦🇪", "🇦🇫", "🇦🇬", "🇦🇮", "🇦🇱", "🇦🇲", "🇦🇴", "🇦🇶", "🇦🇷",
        "🇦🇸", "🇦🇹", "🇦🇺", "🇦🇼", "🇧🇦", "🇧🇶", "🇧🇱", "🇧🇫", "🇨🇮", "🇨🇩", "🇨🇦",
        "🇨🇿", "🇩🇯", "🇨🇭", "🇪🇬", "🇨🇨", "🇧🇯", "🇰🇿", "🇰🇼", "🇰🇳", "🇲🇭", "🇲🇪",
        "🇲🇬", "🇮🇴", "🇯🇵", "🇷🇺", "🇳🇺", "🇵🇬", "🇸🇩", "🇵🇷", "🇵🇳", "🇵🇭", "🇳🇫",
        "🇳🇪", "🇺🇾", "🇺🇸", "🇻🇪"]
LN4T = "ᥫ᭡.🌏" * 34
def luffy_nc4(t):
    e = random.choice(LN4E)
    return f"⊱{e}⊰ {t} {LN4T} ⊱{e}⊰"

LN5E = ["🌟", "💫", "✨", "🌈", "🦋", "🌸", "🎀", "🕊️", "🌺", "🌷", "🌠", "☄️", "👾",
        "💢", "🕸️", "🗿", "💸", "🔮", "📿", "🚬"]
LN5T = "༻༺🩷" * 50
def luffy_nc5(t):
    e = random.choice(LN5E)
    return f"𓆩{e}𓆪 {t} MADARCH⭕️D {LN5T} 𓆩{e}𓆪"

LN6E = ["❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "🩷", "🩵", "🩶",
        "💔", "❣️", "💕", "💞", "💓", "💗", "💖", "💘", "💝"]
def luffy_nc6(t):
    e = random.choice(LN6E)
    tail = f"—({e})" * 50
    return f"«{e}» {t} ᴛᴍᴋᴄ {tail} «{e}»"

LN7E = ["🌬️", "❄️", "🌀", "🌪️", "⚡", "☔", "🌈", "💧", "☁️", "🌨️", "🌧️", "🌩️",
        "⛈️", "🌦️", "🌥️", "⛅"]
def luffy_nc7(t):
    e = random.choice(LN7E)
    return f"<<{e}>> {t} <<{e}>>"

LN8E = ["🐶", "🐰", "🐻‍❄️", "🐮", "🐵", "🐒", "🐤", "🐱", "🦊", "🐭", "🐻", "🐹",
        "🐼", "🐸", "🦁", "🐯", "🐥", "🪿", "🐦", "🐣"]
LN8T = "ဪ🟪🟩🟪🟩🟡🔵ဪ" * 40
def luffy_nc8(t):
    e = random.choice(LN8E)
    return f"{e} {t} {LN8T} {e}"

LN9E = ["🦋⃟🌑", "🦋⃟🌒", "🦋⃟🌔", "🦋⃟🌕", "🦋⃟🌖", "🦋⃟🌗", "🦋⃟🌘", "🦋⃟🪐",
        "🦋⃟🌍", "🦋⃟🌎", "🦋⃟🌙", "🦋⃟☄️", "🦋⃟🫧"]
def luffy_nc9(t):
    e = random.choice(LN9E)
    return f"({e}) {t} ———🌙"

LN10E = ["🪠", "🪒", "🪫", "🪸", "🪷", "🪹", "🪺", "🫧", "🫘", "🫚", "🫛", "🪮", "🪭"]
def luffy_nc10(t):
    e = random.choice(LN10E)
    return f"[{e}] {t} 𝐋ᴜғғʏ Bһᴀɢᴡᴀꪀ है ~//~ 🦢💘"

LUFFY_NC = [luffy_nc1, luffy_nc2, luffy_nc3, luffy_nc4, luffy_nc5,
            luffy_nc6, luffy_nc7, luffy_nc8, luffy_nc9, luffy_nc10]

VN1E = ["😀", "😃", "😄", "😁", "😂", "😅", "🥹", "😆", "🤣", "🥲", "☺️", "😊"]
VN1T = "𒈙👑" * 60
def vegeta_nc1(t):
    return f"{t} 𝐓ᴇƦꞮ 𝐌ᴀᴀ 𝐊Ɪ 𝐂ʜᴜᴛ 𝐒ꞮʟᴀʏꞮ 𝐊Ʀ 𝐃ᴇɴɢᴇ 𝐇ᴜᴍ 𝐁ʜᴀꞮ {VN1T}<{random.choice(VN1E)}>"
VN2E = ["🍏", "🍋", "🍎", "🍐", "🍊", "🍈", "🫐", "🍉", "🍓", "🍇"]
VN2T = "𒐫𒐫𒐫💚" * 40
def vegeta_nc2(t):
    return f"{random.choice(VN2E)} {t} 𝙇𝙐𝙉𝘿 𝘾𝙃⭕⭕𝙎𝙎 /-{VN2T}𒐫𒐫"
def vegeta_nc3(t):
    tail = "𒈙⸻🩵𒈙⸻❤️𒈙⸻🩷𒈙⸻🧡𒈙⸻💛𒈙⸻💚𒈙⸻💙𒈙⸻💜𒈙⸻🖤𒈙⸻🩶𒈙⸻🤍𒈙⸻❣️"
    return f"{t} 匚卄ㄩ卩 ᥅ꪖꪀᦔﺃᛕꫀ ᥇ꪖᥴᥴ𝙃ꫀ {tail}"
def vegeta_nc4(t):
    return f"{t} 𝐏𝐈𝐋𝐋𝐄 😩 𝐒ᴀʏ 𝗩𝗘𝗚𝗘𝗧𝗔 𝐃ᴀᴅʏ 𓆩💗𓆪x {'𒀱ꪳ💝'*40}"
def vegeta_nc5(t):
    return f"{t} ƇӇƲƤ ƦƝƊƖƘЄ {'𒈙⸻🐬'*40}"
VN6E = ["🪬", "🧿", "🪞", "🪆", "🪩", "🗿", "🪦", "🪚", "🪓", "🪤", "🪱", "🪰"]
def vegeta_nc6(t):
    return f"{t} PILLA 😭 SAY VEGETA BAGWAN {random.choice(VN6E)}{'𒈙'*70}"
VN7E = ["😺", "😸", "😹", "😻", "😼", "😽", "🙀", "😿", "😾"]
def vegeta_nc7(t):
    return f"{t} ༆𝐇𝟖𝐑 𝐑𝐀𝐍𝐃𝐀𝐋 𝐍𝐎𝐑𝐈𝐌𝐄 𝐂𝐕𝐑 𝐊𝐑,᭄⫸{random.choice(VN7E)}⫷🔥🤟࿐{'𒐫'*70}"
def vegeta_nc8(t): return f"{t} 𓆃𒁃🖤{'𒁃🖤'*55}"
def vegeta_nc9(t):
    return f"{t} 𝗧ᴍᴋᴄ {'〄💜꧅🩵〄🩷꧅❤️〄💛꧅🤎'*6}"
VN10E = ["🕛", "🕧", "🕐", "🕜", "🕑", "🕝", "🕒", "🕞", "🕓", "🕟", "🕔", "🕠",
         "🕕", "🕡", "🕖", "🕢", "🕗", "🕣", "🕘", "🕤"]
def vegeta_nc10(t):
    return f"{t} 𓆩{random.choice(VN10E)}𓆪{'█'*200} TMKC"

VEGETA_NC = [vegeta_nc1, vegeta_nc2, vegeta_nc3, vegeta_nc4, vegeta_nc5,
             vegeta_nc6, vegeta_nc7, vegeta_nc8, vegeta_nc9, vegeta_nc10]

SPAM1_B = ("#{text} #𝗚𝗔𝗡𝗗𝗠𝗔𝗥𝗘 𝗧𝗘𝗥𝗜 𝗜𝗧𝗡𝗜 𝗛𝗜𝗠𝗠𝗔𝗧 𝗧𝗨 #𝗟𝗨𝗙𝗙𝗬 "
           "𝗕𝗔𝗔𝗣 𝗞𝗘 𝗦𝗔𝗠𝗡𝗘 #𝗔𝗪𝗔𝗭 𝗨𝗖𝗛𝗜 𝗞𝗥𝗘𝗚𝗔 ?? 𝗠𝗔𝗗𝗥𝗖𝗛⭕️𝗗 "
           "🤍🌙🕊️_____________________/ ")
def spam1(t): return (SPAM1_B * 8).replace("{text}", t)
S2E = ["❤️", "🧡", "💛", "💚", "💙", "💜", "🖤"]
def spam2(t):
    blk = f"{t} Tᴇʀɪ Mᴀᴀ Kᴇ Bʜᴏsᴅᴇ Mᴇ 𝟼𝟺ɢʙ rᴅᴘ ᴅᴀʟᴅᴜ <{random.choice(S2E)}>"
    return blk + "\n" * 20 + blk
S3E = ["❄️", "🥶", "🧊", "🌨️", "☃️", "⛄", "🌬️", "💨", "🌫️"]
def spam3(t):
    blk = f"#{t}  ᴛᴇʀɪ  ᴍᴀᴀ  ᴄʜᴏᴅ  ᴋᴇ  ᴍᴀᴀʀ  ᴅᴜɴɢᴀ  ᴋᴜᴛᴛɪᴋᴇ  /-----------------------------‐--------{random.choice(S3E)} "
    return blk * 10
def spam4(t):
    blk = (f"─── ⋆⋅☆⋅⋆ ──{t} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃 ⭕ 𝘿─── ⋆⋅☆⋅⋆ ──"
           "─── ⋆⋅☆⋅⋆ ── 🩵 𝗨𝗧𝗛 𝗚𝗨𝗟𝗔𝗠 𝗠𝗔𝗥𝗔 𝗞𝗘𝗦𝗘 ─── ⋆⋅☆⋅⋆ ──")
    return (blk + "\n") * 5
SPAM5E = ["🖤", "❤️", "🩶", "🤍", "🧡", "💛", "💚", "🩵", "💙", "💜", "🤎", "🩷",
          "💘", "💝", "💖", "💗", "💓", "💞", "💕", "💌", "💟", "♥️", "❣️", "❤️‍🩹",
          "💔", "❤️‍🔥", "🫀"]
def spam5(t):
    return "\n".join(f"⋆⋅☆⋅ {t}  रंडी पुत्र  ({e}) ⋆⋅☆⋅⋆" for e in SPAM5E)
SPAM_T = [spam1, spam2, spam3, spam4, spam5]

RR_T = [
    "{text} ᴛᴇʀɪ Dᴀᴅɪ ᴋ ᴄʜᴍᴜᴛ ᴍᴀɪ ᴛᴀɴɢ ᴀᴛᴋᴀ ᴅᴜɴɢᴀ ғɪʀ ᴛᴇʀʏ ᴅᴀᴅᴜ sᴜsᴜ ᴋᴀɪsᴀ ᴋʀᴇɢɪ😍?",
    "{text} ᴛᴇʀʏ ᴍᴍʏ ᴋ ᴄʜᴜᴛᴀᴅᴏ ᴍᴀɪ 𝐃ɪɴᴏsᴀᴜʀ ᴋɪ ᴘᴏᴛʏʏ😁",
    "{text} ᴍᴀᴊᴅᴜʀɪ ᴋʀᴇɢᴀ ɢᴀʀᴇᴇʙ ᴛᴇʀʏ ᴍᴍʏ ᴋɪ ᴛᴀɴɢ ᴜᴛʜᴀᴋᴇ👻 ᴄʜᴜᴛ ᴍᴀᴊ ғɪᴋᴀʀɪ ᴊᴀʟᴀ ᴅᴜɴɢᴀ🙈",
]
CHUD_T = [
    "TERY MA RAND BTT KHTMM", "TERI MA KI KACCHI ME LAWDA MERA OK?",
    "TERA REAL FATHER LUFFY", "CHUDAI FEEL KRR RUNDYKE",
]
HEART_RR = [f"⤹𝀘{e}⤸ ⛧ 𝐒𝐋𝐀𝐕𝐄 ⛧ 𓊈 𝐓𝐌𝐊𝐂 𓊉 ⛧ ⤹𝀘{e}⤸" for e in ["🧡", "💛", "💚", "💙", "💜", "🖤", "💖"]]
FLAG_RR = [" ོ༘₊⁺🇮🇳 ₊⁺⋆.˚ TERI MA KO INDIA ME CHODU", " ₊⁺🇺🇸 ₊⁺⋆.˚ TERI MA KO USA ME CHODU"]
PILLE_T = "{user} 𝗕𝗛𝗔𝗡𝗚𝗜 𝗠𝗔𝗗𝗔𝗥𝗖𝗛⭕️𝗗 𓂃𓂃𓂃𓂃〉〈{e}〉〈𓂃𓂃𓂃𓂃𓂃𓂃..!¡"
PILLE_E = ["❄️", "🧊", "🥶", "🌨️", "☃️", "⛄", "⛷️", "🏂", "⛸️", "🏔️"]

# ═══════════════════════════════════════════════════════════════
#  CLEAN MENU & KEYBOARDS
# ═══════════════════════════════════════════════════════════════
MAIN_TXT = (
    "🍭 <b>𝗟𝗨𝗙𝗙𝗬 𝗖𝗥𝗘𝗪 𝘃𝟯.𝟭 — 𝗛𝗬𝗕𝗥𝗜𝗗 𝗖𝗢𝗡𝗧𝗥𝗢𝗟</b> 🍭\n"
    "<code>━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
    "🤖 Bots: <b>{bots}</b>  │  ⚡ Speed: <b>{speed}/5</b>\n"
    "👑 Owner: <code>{owner}</code>  │  🛡️ Sudo: <b>{sudo}</b>\n"
    "⏱️ Uptime: <b>{up}</b>  │  🕹️ Self/DM: <b>{self_status}</b>\n"
    "🎯 Raids: <b>{raids}</b>  │  📋 Tasks: <b>{tasks}</b>\n"
    "<code>━━━━━━━━━━━━━━━━━━━━━━━</code>\n"
    "• <b>.ssping</b> — SS status + progress bar\n"
    "• <b>.song &lt;name&gt;</b> — Audio/Voice + Cover")

def main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📡 𝗦𝗦 𝗣𝗜𝗡𝗚", callback_data="set:ssping"),
         InlineKeyboardButton("🎵 𝗦𝗢𝗡𝗚 (.song)", callback_data="fun:song")],
        [InlineKeyboardButton("➕ 𝗔𝗗𝗗 𝗕𝗢𝗧", callback_data="menu:addbot"),
         InlineKeyboardButton("🕹️ 𝗦𝗘𝗟𝗙 / 𝗗𝗠", callback_data="menu:selfmode")],
        [InlineKeyboardButton("🍭 𝗟𝗨𝗙𝗙𝗬 𝗡𝗖", callback_data="menu:luffy"),
         InlineKeyboardButton("🥊 𝗩𝗘𝗚𝗘𝗧𝗔 𝗡𝗖", callback_data="menu:vegeta")],
        [InlineKeyboardButton("💢 𝗦𝗣𝗔𝗠", callback_data="menu:spam"),
         InlineKeyboardButton("🚨 𝗥𝗔𝗜𝗗", callback_data="menu:raid")],
        [InlineKeyboardButton("🤖 𝗔𝗜", callback_data="menu:ai"),
         InlineKeyboardButton("🎮 𝗙𝗨𝗡", callback_data="menu:fun")],
        [InlineKeyboardButton("🛠️ 𝗨𝗧𝗜𝗟𝗦", callback_data="menu:utils"),
         InlineKeyboardButton("📊 𝗦𝗧𝗔𝗧𝗦", callback_data="menu:stats")],
        [InlineKeyboardButton("⚙️ 𝗦𝗘𝗧𝗧𝗜𝗡𝗚𝗦", callback_data="menu:settings"),
         InlineKeyboardButton("🛡️ 𝗚𝗥𝗢𝗨𝗣", callback_data="menu:group")],
        [InlineKeyboardButton("🛑 𝗦𝗧𝗢𝗣 𝗧𝗔𝗦𝗞", callback_data="menu:stop"),
         InlineKeyboardButton("❌ 𝗖𝗟𝗢𝗦𝗘", callback_data="menu:close")],
    ])

def back_kb(t="menu:main"):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 BACK", callback_data=t),
         InlineKeyboardButton("❌ CLOSE", callback_data="menu:close")]
    ])

# ═══════════════════════════════════════════════════════════════
#  CORE + PING + SS PING + SONG
# ═══════════════════════════════════════════════════════════════
def _main_text():
    up_sec = int(time.time() - START_TIME)
    h, r = divmod(up_sec, 3600)
    m, s = divmod(r, 60)
    up = f"{h}h {m}m" if h else f"{m}m {s}s"
    return MAIN_TXT.format(
        bots=len(ALL_BOTS),
        owner=OWNER_ID,
        sudo=len(SUDO_USERS),
        up=up,
        self_status="ON" if USERBOT_CLIENT else "OFF",
        speed=SPEED_LEVEL.get(0, DEFAULT_SPEED),
        raids=len(RAID_TARGETS),
        tasks=sum(len(v) for v in TASKS.values()),
    )

async def cmd_start(update: Update, context, args):
    if not update.effective_user:
        return
    txt = _main_text()
    cid = update.effective_chat.id if update.effective_chat else 0
    txt = txt.replace(f"Speed: <b>{DEFAULT_SPEED}/5</b>", f"Speed: <b>{SPEED_LEVEL.get(cid, DEFAULT_SPEED)}/5</b>")
    await update.effective_message.reply_text(txt, reply_markup=main_kb(), parse_mode=ParseMode.HTML)

@only_sudo
async def cmd_ping(update: Update, context, args):
    t0 = time.monotonic()
    msg = await update.effective_message.reply_text(f"🏓 Pinging...\n<code>{progress_bar(35)}</code>", parse_mode=ParseMode.HTML)
    ms = (time.monotonic() - t0) * 1000
    await msg.edit_text(f"🏓 <b>PONG!</b> <code>{ms:.1f}ms</code>\n<code>{progress_bar(100)}</code>", parse_mode=ParseMode.HTML)

@only_sudo
async def cmd_ssping(update: Update, context, args):
    t0 = time.monotonic()
    msg = await update.effective_message.reply_text(f"📡 Checking SS Status...\n<code>{progress_bar(25)}</code>", parse_mode=ParseMode.HTML)
    try:
        await context.bot.get_me()
    except Exception:
        pass
    await asyncio.sleep(0.15)
    await msg.edit_text(f"📡 Collecting Metrics...\n<code>{progress_bar(70)}</code>", parse_mode=ParseMode.HTML)
    ms = (time.monotonic() - t0) * 1000
    up_sec = int(time.time() - START_TIME)
    h, r = divmod(up_sec, 3600)
    m, s = divmod(r, 60)
    try:
        import psutil
        cpu = f"{psutil.cpu_percent(interval=0.2):.1f}%"
        ram = f"{psutil.virtual_memory().percent:.1f}%"
    except Exception:
        cpu = "N/A"
        ram = "N/A"
    txt = (
        f"📡 <b>LUFFY SS STATUS</b>\n"
        f"<code>{progress_bar(100)}</code>\n"
        f"├ Latency: <b>{ms:.1f} ms</b>\n"
        f"├ Uptime: <b>{h}h {m}m {s}s</b>\n"
        f"├ Bots: <b>{len(ALL_BOTS)}</b> │ Tasks: <b>{sum(len(v) for v in TASKS.values())}</b>\n"
        f"├ CPU: <b>{cpu}</b> │ RAM: <b>{ram}</b>\n"
        f"└ Self/DM: <b>{esc(USERBOT_STATUS)}</b>"
    )
    await msg.edit_text(txt, parse_mode=ParseMode.HTML)

async def _fetch_song_ytdlp(query: str, out_dir: str) -> Tuple[Optional[str], Optional[str], str]:
    if not HAS_YTDLP:
        return None, None, query
    opts = {
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "outtmpl": os.path.join(out_dir, "%(title)s.%(ext)s"),
        "writethumbnail": True,
        "postprocessors": [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"},
        ],
    }
    def _run():
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{query}", download=True)
            entry = info["entries"][0] if "entries" in info and info["entries"] else info
            title = entry.get("title") or query
            audio_path = None
            thumb_path = None
            for fn in os.listdir(out_dir):
                fp = os.path.join(out_dir, fn)
                if fn.endswith(".mp3"):
                    audio_path = fp
                elif fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    thumb_path = fp
            return audio_path, thumb_path, title
    return await asyncio.to_thread(_run)

@only_sudo
async def cmd_song(update: Update, context, args):
    if not args:
        await update.effective_message.reply_text("🎵 Usage: <code>.song &lt;name&gt;</code>", parse_mode=ParseMode.HTML)
        return
    q = " ".join(args)
    cid = update.effective_chat.id
    msg = await update.effective_message.reply_text(
        f"🎵 Searching <b>{esc(q)}</b>...\n<code>{progress_bar(20)}</code>", parse_mode=ParseMode.HTML
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        audio_path, thumb_path, title = await _fetch_song_ytdlp(q, tmpdir)
        if audio_path and os.path.exists(audio_path):
            await msg.edit_text(
                f"📤 Uploading <b>{esc(title)}</b>...\n<code>{progress_bar(85)}</code>", parse_mode=ParseMode.HTML
            )
            if thumb_path and os.path.exists(thumb_path):
                try:
                    await context.bot.send_photo(cid, open(thumb_path, "rb"), caption=f"🖼️ <b>{esc(title)}</b>", parse_mode=ParseMode.HTML)
                except Exception:
                    pass
            try:
                await context.bot.send_voice(cid, open(audio_path, "rb"), caption=f"🎙️ <b>{esc(title)}</b>", parse_mode=ParseMode.HTML)
            except Exception:
                await context.bot.send_audio(cid, open(audio_path, "rb"), title=title, performer="Luffy Crew")
            await msg.edit_text(f"✅ Sent <b>{esc(title)}</b>\n<code>{progress_bar(100)}</code>", parse_mode=ParseMode.HTML)
            return

    # Fallback API if yt-dlp/ffmpeg not available in runtime
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(f"https://wlzbi-music-api.vercel.app/music?q={q}", timeout=aiohttp.ClientTimeout(total=20)) as r:
                if r.status == 200:
                    data = await r.json()
                    url = next((data.get(k) for k in ("url", "audio", "link", "stream") if isinstance(data, dict) and data.get(k)), None)
                    cover = data.get("thumbnail") or data.get("cover") if isinstance(data, dict) else None
                    if url:
                        if cover:
                            try:
                                await context.bot.send_photo(cid, cover, caption=f"🖼️ <b>{esc(q)}</b>", parse_mode=ParseMode.HTML)
                            except Exception:
                                pass
                        await context.bot.send_audio(cid, url, title=q, performer="Luffy Crew")
                        await msg.edit_text(f"✅ Sent <b>{esc(q)}</b>\n<code>{progress_bar(100)}</code>", parse_mode=ParseMode.HTML)
                        return
    except Exception as e:
        log.debug(f"song fallback: {e}")
    await msg.edit_text(f"❌ Couldn't fetch <b>{esc(q)}</b> (install <code>yt-dlp</code> + <code>ffmpeg</code> for YouTube).", parse_mode=ParseMode.HTML)

@only_owner
async def cmd_addbot(update: Update, context, args):
    if not args:
        await update.effective_message.reply_text("📥 <code>.addbot 123456:ABC...</code>", parse_mode=ParseMode.HTML)
        return
    tok = args[0].strip()
    if ":" not in tok or any(b["token"] == tok for b in ALL_BOTS):
        await update.effective_message.reply_text("❌ Invalid or duplicate token.")
        return
    info = {"token": tok, "bot_id": 0, "username": "", "bot": None, "app": None, "guard": None}
    if not await _bootstrap_bot(info):
        await update.effective_message.reply_text("❌ Token invalid.")
        return
    ALL_BOTS.append(info)
    save_bots()
    await _spawn_child_app(info)
    await update.effective_message.reply_text(f"✅ Connected @{info['username']} (Total: {len(ALL_BOTS)})")

@only_sudo
async def cmd_s(u, c, a):
    if not a:
        await u.effective_message.reply_text("🛑 <code>.s &lt;task&gt;</code>", parse_mode=ParseMode.HTML)
        return
    n = cancel_tasks(u.effective_chat.id, a[0].lower())
    await u.effective_message.reply_text(f"🛑 Stopped {n} task(s): {a[0]}")

@only_sudo
async def cmd_sall(u, c, a):
    cid = u.effective_chat.id
    n = cancel_tasks(cid)
    if cid in PFP_LOOPS:
        PFP_LOOPS[cid].cancel()
        PFP_LOOPS.pop(cid, None)
        n += 1
    RAID_TARGETS.clear()
    REPLY_ONLY.clear()
    await u.effective_message.reply_text(f"⚠️ Stopped ALL {n} task(s).")

@only_owner
async def cmd_ok(u, c, a):
    uid = int(a[0]) if a else (u.effective_message.reply_to_message.from_user.id if u.effective_message.reply_to_message else 0)
    if not uid:
        return
    SUDO_USERS.add(uid)
    save_sudo()
    await u.effective_message.reply_text(f"✅ <code>{uid}</code> added as sudo.", parse_mode=ParseMode.HTML)

@only_sudo
async def cmd_dk(u, c, a):
    if not a or not DEEPSEEK_API_KEY:
        await u.effective_message.reply_text("🤖 <code>.dk &lt;prompt&gt;</code>", parse_mode=ParseMode.HTML)
        return
    prompt = " ".join(a)
    msg = await u.effective_message.reply_text(f"🤖 Thinking...\n<code>{progress_bar(50)}</code>", parse_mode=ParseMode.HTML)
    headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": DEEPSEEK_MODEL, "messages": [{"role": "user", "content": prompt}], "stream": False}
    try:
        async with aiohttp.ClientSession() as s:
            async with s.post("https://api.deepseek.com/v1/chat/completions", headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=60)) as r:
                data = await r.json()
                reply = data["choices"][0]["message"]["content"].strip()[:4000]
                await msg.edit_text(reply)
    except Exception:
        await msg.edit_text("❌ SERVER IS OFF")

# ─────────────── RAID LISTENER + DISPATCHER ────────────────
async def raid_listener(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_message or not update.effective_user or update.effective_user.is_bot:
        return
    uid = update.effective_user.id
    cid = update.effective_chat.id
    name = update.effective_user.first_name or "user"
    mid = update.effective_message.message_id
    key = (cid, uid)
    try:
        if key in RAID_TARGETS:
            text = random.choice(RAID_TARGETS[key]).replace("{text}", name)
            await reply_safe(context.bot, cid, text, reply_to=mid)
        elif key in REPLY_ONLY:
            text = REPLY_ONLY[key].replace("{text}", name)
            await reply_safe(context.bot, cid, text, reply_to=mid)
    except (Forbidden, BadRequest):
        pass

COMMANDS = {
    "start": cmd_start, "menu": cmd_start, "help": cmd_start,
    "ping": cmd_ping, "ssping": cmd_ssping, "song": cmd_song,
    "addbot": cmd_addbot, "ok": cmd_ok, "dk": cmd_dk,
    "s": cmd_s, "sall": cmd_sall,
}

async def dot_dispatch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    m = update.effective_message
    if not m or not m.text or not m.text.startswith("."):
        return
    parts = m.text[1:].split(maxsplit=1)
    cmd = parts[0].lower()
    args = parts[1].split() if len(parts) > 1 else []
    h = COMMANDS.get(cmd)
    if h:
        await h(update, context, args)

async def cb_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data or ""
    user = update.effective_user
    if not user or not is_auth(user.id):
        await q.edit_message_text(AUTH_MSG)
        return
    if data == "menu:main":
        await q.edit_message_text(_main_text(), reply_markup=main_kb(), parse_mode=ParseMode.HTML)
    elif data == "menu:close":
        try:
            await q.delete_message()
        except Exception:
            pass
    elif data == "set:ssping":
        await cmd_ssping(update, context, [])
    elif data == "fun:song":
        await q.edit_message_text("🎵 Use <code>.song &lt;name&gt;</code>", reply_markup=back_kb(), parse_mode=ParseMode.HTML)
    elif data == "menu:selfmode":
        await q.edit_message_text(
            f"🕹️ <b>Self / DM Mode</b>\nStatus: <b>{esc(USERBOT_STATUS)}</b>\n"
            "Set <code>TELEGRAM_SESSION_STRING</code> on Render to enable userbot DM control.",
            reply_markup=back_kb(), parse_mode=ParseMode.HTML,
        )
    else:
        await q.edit_message_text(f"📌 Section: <code>{esc(data)}</code>", reply_markup=back_kb(), parse_mode=ParseMode.HTML)

# ─────────────── OPTIONAL PYROGRAM USERBOT (SELF/DM) ────────────────
async def start_userbot_if_configured():
    global USERBOT_CLIENT, USERBOT_STATUS
    if not SESSION_STRING:
        USERBOT_STATUS = "OFF (no TELEGRAM_SESSION_STRING)"
        return
    if not HAS_PYRO:
        USERBOT_STATUS = "OFF (pyrogram not installed)"
        return
    client = PyroClient(
        name="luffy_self",
        api_id=API_ID,
        api_hash=API_HASH,
        session_string=SESSION_STRING,
        in_memory=True,
    )
    @client.on_message(pyro_filters.me & pyro_filters.text)
    async def _self_cmd(_, m):
        if not m.text.startswith("."):
            return
        if m.text.strip() == ".ssping":
            up_sec = int(time.time() - START_TIME)
            await m.edit(f"📡 <b>SELF SS PING</b>\n<code>{progress_bar(100)}</code>\nUptime: {up_sec}s")
    await client.start()
    USERBOT_CLIENT = client
    USERBOT_STATUS = "ON (Pyrogram)"
    log.info("✅ Pyrogram userbot active.")

async def post_init(app: Application):
    for b in ALL_BOTS[1:]:
        if b["bot"] is None and not await _bootstrap_bot(b):
            continue
        if b["app"] is None:
            await _spawn_child_app(b)
    await start_userbot_if_configured()

async def main():
    if not MAIN_TOKEN or OWNER_ID <= 0:
        raise SystemExit("❌ Set MAIN_TOKEN and OWNER_ID.")
    load_all()
    load_bots()

    idx = next((i for i, b in enumerate(ALL_BOTS) if b["token"] == MAIN_TOKEN), None)
    if idx is None:
        ALL_BOTS.insert(0, {"token": MAIN_TOKEN, "bot_id": 0, "username": "", "bot": None, "app": None, "guard": None})
        save_bots()
    elif idx != 0:
        ALL_BOTS.insert(0, ALL_BOTS.pop(idx))
        save_bots()

    if not await _bootstrap_bot(ALL_BOTS[0]):
        raise SystemExit("❌ Main bot token invalid.")

    app = Application.builder().token(MAIN_TOKEN).post_init(post_init).build()
    app.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"^\."), dot_dispatch), group=0)
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, raid_listener), group=1)
    app.add_handler(CallbackQueryHandler(cb_query))

    log.info("🚀 Starting LUFFY CREW v3.1...")
    await app.initialize()
    await app.start()
    await app.updater.start_polling(drop_pending_updates=True)

    try:
        await asyncio.Event().wait()
    finally:
        if USERBOT_CLIENT:
            try:
                await USERBOT_CLIENT.stop()
            except Exception:
                pass
        for b in ALL_BOTS:
            if b.get("app"):
                try:
                    await b["app"].updater.stop()
                    await b["app"].stop()
                    await b["app"].shutdown()
                except Exception:
                    pass
        await app.updater.stop()
        await app.stop()
        await app.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
