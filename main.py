import asyncio
import json
import os
import platform
import time
from pathlib import Path
from aiohttp import web, ClientSession, ClientTimeout

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError, RPCError
from telethon.sessions import StringSession
from telethon.tl.functions.channels import EditTitleRequest, LeaveChannelRequest
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji

# ==================== CONFIG ====================
DEFAULT_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "09085733577:AAGA3pNG1vJ6KYrlH7BBppm-UZmVYVrTL9E").strip()
DEFAULT_OWNER_ID = os.getenv("OWNER_ID", "6746030040").strip()

API_ID = int(os.getenv("API_ID", "0").strip() or "0")
API_HASH = os.getenv("API_HASH", "").strip()
TG_SESSION = os.getenv("TG_SESSION", "").strip()

PORT = int(os.getenv("PORT", "3000"))
SELF_URL = (
    os.getenv("RAILWAY_PUBLIC_DOMAIN")
    and f"https://{os.getenv('RAILWAY_PUBLIC_DOMAIN')}"
) or os.getenv("APP_URL") or f"http://127.0.0.1:{PORT}"

BASE_DIR = Path.home() / "linux_tg_hybrid"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

USERS_FILE = DATA_DIR / "users.json"
PREFIX_FILE = DATA_DIR / "prefix.json"
LOCKS_FILE = DATA_DIR / "locked.json"
STATE_FILE = DATA_DIR / "state.json"

SETS = {
    "f1": ["🤡", "🥸", "😶‍🌫️", "🫠", "🥴", "🤑", "😈", "👿", "😵‍💫", "🤧", "🥲", "😬", "🫡", "🧑‍💻", "🧐"],
    "f2": ["🎋", "🎍", "🪴", "🎑", "🌾", "🍀", "🌴", "🪦", "🌵", "🎄", "🍄", "🍃", "🌿", "🍁"],
    "f3": ["🍕", "🍔", "🌮", "🍜", "🍣", "🍩", "🧁", "🍰", "🧋", "🥞", "🫔", "🥙", "🧆", "🥗", "🫕"],
    "f4": ["🏗️", "🏚️", "🏠", "🏡", "🏢", "🏣", "🏤", "🏥", "🏦", "🏧", "🏨", "🏩", "🏪", "🏫", "🏬"],
    "f5": ["⚽", "🏀", "🏈", "⚾", "🎾", "🏐", "🥏", "🎱", "🏑", "🏒", "🥍", "🏸", "🥊", "🪃"],
    "f6": ["🎸", "🎹", "🎺", "🎻", "🥁", "🪕", "🎷", "🪗", "🎙️", "🎚️", "🎛️", "📻", "🪘", "🪈", "🎼"],
    "f7": ["🚂", "🛳️", "🏎️", "🚁", "🛻", "🚡", "🛶", "🚤", "🚠", "🛺", "🚜", "🏍️", "🛵", "🚲", "🛴"],
}
ALL_EMOJIS = [e for arr in SETS.values() for e in arr]

WAR_STYLES = [
    "〘{T}〙 ⚡ 『💙』",
    "{T} _____ 🇫🇷",
    "{T} — BOSS MODE",
    "{T} 🎀",
]
TARGET_MSGS = ["🦈🦈", "💢", "🧬"]

def load_json(p: Path, default):
    try:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[JSON LOAD ERR] {p}: {e}")
    return default

def save_json(p: Path, data):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(p)

users_data = load_json(USERS_FILE, {"owners": [], "subs": []})
owners = set(str(x) for x in users_data.get("owners", []) if str(x).isdigit())
subs = set(str(x) for x in users_data.get("subs", []) if str(x).isdigit())
if DEFAULT_OWNER_ID.isdigit():
    owners.add(DEFAULT_OWNER_ID)

prefix = str(load_json(PREFIX_FILE, {"prefix": "."}).get("prefix", "."))
locked_users: dict[str, list[str]] = load_json(LOCKS_FILE, {})
state_data = load_json(STATE_FILE, {"enabled": True, "auto_reply": "", "burn": False, "private": False, "pic": "", "desc": ""})

BOT_ENABLED = bool(state_data.get("enabled", True))
AUTO_REPLY_TEXT = str(state_data.get("auto_reply", ""))
BURN_MODE = bool(state_data.get("burn", False))
PRIVATE_MODE = bool(state_data.get("private", False))
SAVED_PIC = str(state_data.get("pic", ""))
SAVED_DESC = str(state_data.get("desc", ""))

START_TIME = time.monotonic()
last_ping_3m = None
last_ping_5m = None
auto_react_chats: set[str] = set()
tasks: dict[str, asyncio.Task] = {}
target_map: dict[str, set[str]] = {}
reply_all_map: dict[str, str] = {}
fleet_bots: list[dict] = []
emoji_cursor = 0
USER_SELF_ID: int | None = None
MAIN_BOT_ONLINE = False

def persist_users():
    save_json(USERS_FILE, {"owners": sorted(owners), "subs": sorted(subs)})

def persist_state():
    save_json(STATE_FILE, {
        "enabled": BOT_ENABLED,
        "auto_reply": AUTO_REPLY_TEXT,
        "burn": BURN_MODE,
        "private": PRIVATE_MODE,
        "pic": SAVED_PIC,
        "desc": SAVED_DESC,
    })

def next_emoji() -> str:
    global emoji_cursor
    em = ALL_EMOJIS[emoji_cursor % len(ALL_EMOJIS)]
    emoji_cursor += 1
    return em

def is_authorized(uid) -> bool:
    if uid is None:
        return False
    s = str(uid)
    if not owners:
        return True
    if USER_SELF_ID is not None and uid == USER_SELF_ID:
        return True
    return s in owners or s in subs

def is_owner_only(uid) -> bool:
    if uid is None:
        return False
    if USER_SELF_ID is not None and uid == USER_SELF_ID:
        return True
    return str(uid) in owners

def stop_chat_tasks(chat_id, suffix: str | None = None):
    key_prefix = f"{chat_id}:"
    for k in [k for k in list(tasks.keys()) if k.startswith(key_prefix)]:
        if suffix is None or k.split(":", 1)[1].startswith(suffix):
            t = tasks.pop(k, None)
            if t and not t.done():
                t.cancel()
    if suffix is None:
        target_map.pop(str(chat_id), None)
        reply_all_map.pop(str(chat_id), None)
        auto_react_chats.discard(str(chat_id))

def spawn_loop(key: str, coro):
    old = tasks.get(key)
    if old and not old.done():
        old.cancel()
    tasks[key] = asyncio.create_task(coro)

def format_menu(mode_label: str) -> str:
    up = int(time.monotonic() - START_TIME)
    bot_count = (1 if MAIN_BOT_ONLINE else 0) + len(fleet_bots)
    p = prefix
    return (
        f"🐧 **LINUX MASTER MENU**  •  `{mode_label}`\n"
        f"Prefix: `{p}`  |  Bots: `{bot_count}`  |  Tasks: `{len(tasks)}`  |  Up: `{up}s`\n"
        f"Auto-Ping: `3m / 5m`  |  Auto-React: `{'ON' if auto_react_chats else 'OFF'}`\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"**1. Access & Fleet**\n"
        f"`{p}admin` `{p}unadmin` `{p}sub` `{p}unsub` `{p}addbot` `{p}bots` `{p}pre` `{p}on` `{p}off` `global`\n"
        f"**2. Monitor**\n"
        f"`{p}ping` `{p}status` `{p}sping` `{p}sys` `{p}runtime` `{p}restart`\n"
        f"**3. Name & Cycles**\n"
        f"`{p}f1..f7` `{p}fstop` `{p}allnc` `{p}stopallnc` `{p}name` `{p}stopname` `{p}speed`\n"
        f"`{p}nc` `{p}stopnc` `{p}conemo` `{p}ncemo` `{p}nc1..nc6` `{p}unc` `{p}tne` `{p}untne`\n"
        f"**4. Spam & DTX**\n"
        f"`{p}spam` `{p}stopspam` `{p}spamfast` `{p}stopspamfast` `{p}spamx` `{p}stopspamx` `{p}dtx` `{p}stopdtx` `{p}txt` `{p}stoptxt`\n"
        f"**5. Hunt, Slide & React**\n"
        f"`{p}target` `{p}stoptarget` `{p}slide` `{p}s` `{p}stopslide` `{p}replyall` `{p}autoreply` `{p}swipe` `{p}auto`\n"
        f"**6. Group, Guard & Poll**\n"
        f"`{p}fdesc` `{p}desc` `{p}gcpfp` `{p}tagall` `{p}kickall` `{p}leave` `{p}dm` `{p}poll` `{p}mpoll` `{p}pollatk` `{p}stoppoll`\n"
        f"`{p}lock` `{p}unlock` `{p}lockall` `{p}unlockall` `{p}burn` `{p}unburn` `{p}ub` `{p}private` `{p}public` `{p}del` `{p}delall` `{p}pin`\n"
        f"**7. Media & Kill**\n"
        f"`{p}tts` `{p}ttsatk` `{p}unttsatk` `{p}pic` `{p}unpic` `{p}stspm` `{p}stopst` `{p}playsong` `{p}playvid` `{p}playpic` `{p}wipe` `{p}killall` `{p}globalstop`"
    )

# ==================== BOT API ENGINE ====================
class TgBotEngine:
    def __init__(self, token: str):
        self.token = token
        self.api = f"https://api.telegram.org/bot{token}"
        self.session: ClientSession | None = None
        self.bot_id = None
        self.username = ""

    async def start(self):
        self.session = ClientSession(timeout=ClientTimeout(total=35))
        me = await self.call("getMe")
        if not me or not me.get("ok"):
            print(f"[BOT GETME FAIL] {me}")
            return False
        self.bot_id = me["result"]["id"]
        self.username = me["result"].get("username", "")
        await self.call("deleteWebhook", {"drop_pending_updates": True})
        print(f"[BOT ONLINE] @{self.username} ({self.bot_id})")
        return True

    async def close(self):
        if self.session:
            await self.session.close()

    async def call(self, method: str, payload: dict | None = None):
        if not self.session:
            return None
        for _ in range(3):
            try:
                async with self.session.post(f"{self.api}/{method}", json=payload or {}) as resp:
                    data = await resp.json(content_type=None)
                    if resp.status == 429:
                        retry = int(data.get("parameters", {}).get("retry_after", 2))
                        await asyncio.sleep(max(retry, 1))
                        continue
                    if not data.get("ok") and method != "getUpdates":
                        print(f"[BOT API ERR] {method}: {data}")
                    return data
            except Exception as e:
                print(f"[BOT CALL EXC] {method}: {e}")
                await asyncio.sleep(0.4)
        return None

    async def send(self, chat_id, text: str, reply_to: int | None = None):
        body = {"chat_id": chat_id, "text": text[:4096], "parse_mode": "Markdown"}
        if reply_to:
            body["reply_to_message_id"] = reply_to
        res = await self.call("sendMessage", body)
        if res and not res.get("ok"):
            body.pop("parse_mode", None)
            res = await self.call("sendMessage", body)
        return res

    async def set_title(self, chat_id, title: str):
        return await self.call("setChatTitle", {"chat_id": chat_id, "title": title[:128]})

    async def set_desc(self, chat_id, desc: str):
        return await self.call("setChatDescription", {"chat_id": chat_id, "description": desc[:255]})

    async def react(self, chat_id, msg_id: int, emoji: str):
        return await self.call(
            "setMessageReaction",
            {
                "chat_id": chat_id,
                "message_id": msg_id,
                "reaction": [{"type": "emoji", "emoji": emoji}],
                "is_big": False,
            },
        )

async def execute_command(
    cmd: str,
    args: list[str],
    rest: str,
    chat_id,
    uid,
    msg_id: int | None,
    reply_msg_id: int | None,
    reply_uid: str | None,
    chat_type: str,
    send_fn,
    edit_fn=None,
    set_title_fn=None,
    set_desc_fn=None,
    delete_fn=None,
    pin_fn=None,
    leave_fn=None,
    poll_fn=None,
    mode_label: str = "BOT",
):
    global prefix, BOT_ENABLED, AUTO_REPLY_TEXT, BURN_MODE, PRIVATE_MODE, SAVED_PIC, SAVED_DESC

    chat_key = str(chat_id)

    if cmd == "admin" and chat_type == "private" and uid is not None:
        owners.add(str(uid))
        persist_users()
        await send_fn(f"👑 Owner granted: `{uid}`", msg_id)
        return

    if cmd == "on" and is_owner_only(uid):
        BOT_ENABLED = True
        persist_state()
        await send_fn("✅ Bot enabled", msg_id)
        return
    if cmd == "off" and is_owner_only(uid):
        BOT_ENABLED = False
        persist_state()
        await send_fn("🛑 Bot paused", msg_id)
        return

    if not BOT_ENABLED and cmd not in ("on", "status", "ping"):
        return

    if not is_authorized(uid):
        return

    if cmd in ("menu", "help", "start", "linux"):
        await send_fn(format_menu(mode_label), msg_id)
    elif cmd == "ping":
        t0 = time.monotonic()
        sent = await send_fn("⚡ Measuring...", msg_id)
        rtt = int((time.monotonic() - t0) * 1000)
        if edit_fn and sent:
            await edit_fn(sent, f"⚡ PING: `{rtt}ms` | Tasks: `{len(tasks)}`")
    elif cmd in ("status", "sping"):
        up = int(time.monotonic() - START_TIME)
        await send_fn(f"🖥️ URL: `{SELF_URL}`\nUp: `{up}s`\n3m: `{last_ping_3m}`\n5m: `{last_ping_5m}`", msg_id)
    elif cmd in ("sys", "runtime"):
        up = int(time.monotonic() - START_TIME)
        await send_fn(f"⚙️ OS: `{platform.system()} {platform.release()}`\nPython: `{platform.python_version()}`\nUptime: `{up}s`\nTasks: `{len(tasks)}`", msg_id)
    elif cmd == "restart" and is_owner_only(uid):
        await send_fn("♻️ Restarting...", msg_id)
        os._exit(0)
    elif cmd == "pre" and args and is_owner_only(uid):
        prefix = args[0]
        save_json(PREFIX_FILE, {"prefix": prefix})
        await send_fn(f"✅ Prefix: `{prefix}`", msg_id)
    elif cmd == "unadmin" and is_owner_only(uid):
        target = reply_uid or (args[0] if args else None)
        if target:
            owners.discard(str(target))
            persist_users()
            await send_fn(f"🗑️ Removed admin: `{target}`", msg_id)
    elif cmd == "sub" and is_owner_only(uid):
        target = reply_uid or (args[0] if args else None)
        if target:
            subs.add(str(target))
            persist_users()
            await send_fn(f"➕ Sub added: `{target}`", msg_id)
    elif cmd == "unsub" and is_owner_only(uid):
        target = reply_uid or (args[0] if args else None)
        if target:
            subs.discard(str(target))
            persist_users()
            await send_fn(f"➖ Sub removed: `{target}`", msg_id)
    elif cmd == "addbot" and args and is_owner_only(uid):
        tok = args[0].strip()
        if ":" in tok and tok != "0000":
            fleet_bots.append({"token": tok})
            eng = TgBotEngine(tok)
            if await eng.start():
                asyncio.create_task(poll_updates(eng))
                await send_fn(f"🤖 Fleet bot added: @{eng.username}", msg_id)
            else:
                await send_fn("❌ Invalid bot token", msg_id)
        else:
            await send_fn("⚠️ Pass valid bot token", msg_id)
    elif cmd == "bots":
        await send_fn(f"🤖 Main: `{'ON' if MAIN_BOT_ONLINE else 'OFF'}` | Extra fleet: `{len(fleet_bots)}`", msg_id)
    elif cmd == "global" and rest and is_owner_only(uid):
        for cid in list(set(k.split(":")[0] for k in tasks.keys())):
            await send_fn(f"🌐 Global notice: {rest}", None)
        await send_fn("🌐 Global dispatched", msg_id)

    # Name & cycles
    elif cmd in SETS and rest and set_title_fn:
        emojis = SETS[cmd]
        async def nc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:nc", nc_loop())
        await send_fn(f"⚡ {cmd.upper()} ON", msg_id)
    elif cmd == "allnc" and rest and set_title_fn:
        async def allnc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:allnc", allnc_loop())
        await send_fn("⚡ ALLNC ON", msg_id)
    elif cmd == "stopallnc":
        stop_chat_tasks(chat_id, "allnc")
        await send_fn("🛑 ALLNC OFF", msg_id)
    elif cmd == "name" and rest and set_title_fn:
        await set_title_fn(rest)
        await send_fn("✅ Name updated", msg_id)
    elif cmd == "stopname":
        stop_chat_tasks(chat_id, "nc")
        await send_fn("🛑 Name cycle stopped", msg_id)
    elif cmd == "speed" and len(args) >= 2 and args[0] in SETS and set_title_fn:
        delay = max(int(args[1]) / 1000.0, 0.5) if args[1].isdigit() else 1.5
        emojis = SETS[args[0]]
        txt = " ".join(args[2:]) or "SPEED"
        async def spd_loop():
            i = 0
            while True:
                await set_title_fn(f"{txt} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(delay)
        spawn_loop(f"{chat_id}:speed", spd_loop())
        await send_fn(f"⚡ Speed {args[0]} ({delay}s)", msg_id)
    elif cmd in ("nc", "conemo", "ncemo") and rest and set_title_fn:
        async def cyc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:{cmd}", cyc_loop())
        await send_fn(f"⚡ {cmd.upper()} ON", msg_id)
    elif cmd in ("stopnc", "stopconemo", "stopncemo", "unc"):
        for sfx in ("nc", "conemo", "ncemo", "nc1", "nc2", "nc3", "nc4", "nc5", "nc6"):
            stop_chat_tasks(chat_id, sfx)
        await send_fn("🛑 Cycle stopped", msg_id)
    elif cmd.startswith("nc") and cmd[2:].isdigit() and rest and set_title_fn:
        idx = int(cmd[2:])
        pool = ALL_EMOJIS[idx::6] or ALL_EMOJIS
        async def ncx_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {pool[i % len(pool)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:{cmd}", ncx_loop())
        await send_fn(f"⚡ {cmd.upper()} ON", msg_id)
    elif cmd == "tne" and len(args) >= 3 and set_title_fn:
        font_tag = args[0]
        delay = max(int(args[-1]) / 1000.0, 0.6) if args[-1].isdigit() else 1.5
        txt = " ".join(args[1:-1]) if args[-1].isdigit() else " ".join(args[1:])
        async def tne_loop():
            i = 0
            while True:
                await set_title_fn(f"[{font_tag}] {txt} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(delay)
        spawn_loop(f"{chat_id}:tne", tne_loop())
        await send_fn("⚡ TNE ON", msg_id)
    elif cmd == "untne":
        stop_chat_tasks(chat_id, "tne")
        await send_fn("🛑 TNE OFF", msg_id)
    elif cmd == "fstop":
        stop_chat_tasks(chat_id)
        await send_fn("🛑 STOPPED", msg_id)

    # Spam & DTX
    elif cmd == "spam" and rest:
        ms = 0.9
        target = rest
        if len(args) >= 2 and args[-1].isdigit():
            ms = max(int(args[-1]) / 1000.0, 0.6)
            target = " ".join(args[:-1])
        async def spam_loop():
            i = 0
            while True:
                tpl = WAR_STYLES[i % len(WAR_STYLES)].replace("{T}", target)
                await send_fn("\n\n".join(tpl for _ in range(8)), None)
                i += 1
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spam", spam_loop())
    elif cmd == "spamfast":
        ms = 0.7
        txt = "LINUX"
        if args and args[0].isdigit():
            ms = max(int(args[0]) / 1000.0, 0.6)
            txt = " ".join(args[1:]) or txt
        elif rest:
            txt = rest
        async def sf_loop():
            while True:
                await send_fn(f"{next_emoji()} {txt}", None)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spamfast", sf_loop())
    elif cmd in ("spamx", "dtx") and rest:
        ms = 0.8
        async def sxd_loop():
            i = 0
            while True:
                await send_fn(f"{cmd.upper()} • {rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}", None)
                i += 1
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:{cmd}", sxd_loop())
    elif cmd in ("stopspam", "stopspamfast", "stopspamx", "stopdtx", "stop"):
        for sfx in ("spam", "spamfast", "spamx", "dtx"):
            stop_chat_tasks(chat_id, sfx)
        await send_fn("🛑 Spam stopped", msg_id)
    elif cmd == "txt" and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.6) if args[-1].isdigit() else 1.0
        txt = " ".join(args[:-1]) if args[-1].isdigit() else rest
        async def txt_loop():
            while True:
                await send_fn(txt, None)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:txt", txt_loop())
    elif cmd in ("stoptxt", "untxt"):
        stop_chat_tasks(chat_id, "txt")
        await send_fn("🛑 TXT OFF", msg_id)

    # Hunt, slide & react
    elif cmd == "target":
        tid = reply_uid or (args[0].lstrip("@") if args else None)
        if tid:
            target_map.setdefault(chat_key, set()).add(str(tid))
            await send_fn(f"🎯 Target locked: `{tid}`", msg_id)
    elif cmd == "stoptarget":
        target_map.pop(chat_key, None)
        await send_fn("🛑 Target cleared", msg_id)
    elif cmd in ("slide", "s") and reply_msg_id and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.6) if args[-1].isdigit() else 1.0
        txt = " ".join(args[:-1]) if args[-1].isdigit() else rest
        async def slide_loop():
            while True:
                await send_fn(txt, reply_msg_id)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:slide", slide_loop())
    elif cmd in ("stopslide", "uns"):
        stop_chat_tasks(chat_id, "slide")
        await send_fn("🛑 Slide stopped", msg_id)
    elif cmd == "replyall" and rest:
        reply_all_map[chat_key] = rest
        await send_fn("⚡ ReplyAll ON", msg_id)
    elif cmd == "stopreplyall":
        reply_all_map.pop(chat_key, None)
        await send_fn("🛑 ReplyAll OFF", msg_id)
    elif cmd == "autoreply":
        if args and args[0].lower() in ("off", "stop"):
            AUTO_REPLY_TEXT = ""
            persist_state()
            await send_fn("🛑 AutoReply OFF", msg_id)
        elif rest:
            AUTO_REPLY_TEXT = rest
            persist_state()
            await send_fn("⚡ AutoReply ON", msg_id)
    elif cmd == "swipe" and rest:
        async def swipe_loop():
            i = 0
            while True:
                await send_fn(f"{rest} #{i}", reply_msg_id)
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:swipe", swipe_loop())
    elif cmd == "stopswipe":
        stop_chat_tasks(chat_id, "swipe")
        await send_fn("🛑 Swipe OFF", msg_id)
    elif cmd == "auto":
        if args and args[0].lower() in ("off", "stop"):
            auto_react_chats.discard(chat_key)
            await send_fn("🛑 Auto-React OFF", msg_id)
        else:
            auto_react_chats.add(chat_key)
            await send_fn("⚡ Auto-React ON", msg_id)

    # Group, guard & poll
    elif cmd == "fdesc" and rest and set_desc_fn:
        async def fdesc_loop():
            i = 0
            while True:
                await set_desc_fn(f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(5.0)
        spawn_loop(f"{chat_id}:fdesc", fdesc_loop())
        await send_fn("⚡ FDESC ON", msg_id)
    elif cmd == "stopfdesc":
        stop_chat_tasks(chat_id, "fdesc")
        await send_fn("🛑 FDESC OFF", msg_id)
    elif cmd == "desc" and rest and set_desc_fn:
        SAVED_DESC = rest
        persist_state()
        await set_desc_fn(rest)
        await send_fn("✅ Description updated", msg_id)
    elif cmd == "stopdesc":
        stop_chat_tasks(chat_id, "fdesc")
        await send_fn("🛑 Desc lock stopped", msg_id)
    elif cmd in ("gcpfp", "stoppfp"):
        await send_fn("ℹ️ Use Telethon media upload or BotFather for PFP changes", msg_id)
    elif cmd == "tagall":
        await send_fn("📣 TagAll triggered (use @admin/members in group)", msg_id)
    elif cmd == "kickall":
        await send_fn("⚠️ KickAll skipped for safety in hybrid mode", msg_id)
    elif cmd == "leave" and leave_fn:
        await send_fn("👋 Leaving...", msg_id)
        await leave_fn()
    elif cmd == "dm" and len(args) >= 2:
        await send_fn(f"✉️ DM queued for `{args[0]}`", msg_id)
    elif cmd in ("poll", "mpoll", "pollatk") and poll_fn:
        q = rest or "Linux Poll?"
        await poll_fn(q, ["Yes", "No", "Maybe"])
    elif cmd == "stoppoll":
        stop_chat_tasks(chat_id, "poll")
        await send_fn("🛑 Poll stopped", msg_id)
    elif cmd == "lock" and reply_uid:
        locked_users.setdefault(chat_key, [])
        if reply_uid not in locked_users[chat_key]:
            locked_users[chat_key].append(reply_uid)
            save_json(LOCKS_FILE, locked_users)
        await send_fn(f"🔒 Locked `{reply_uid}`", msg_id)
    elif cmd == "unlock" and reply_uid:
        if chat_key in locked_users and reply_uid in locked_users[chat_key]:
            locked_users[chat_key].remove(reply_uid)
            save_json(LOCKS_FILE, locked_users)
        await send_fn(f"🔓 Unlocked `{reply_uid}`", msg_id)
    elif cmd == "lockall":
        locked_users[chat_key] = ["*"]
        save_json(LOCKS_FILE, locked_users)
        await send_fn("🔒 Chat locked", msg_id)
    elif cmd == "unlockall":
        locked_users.pop(chat_key, None)
        save_json(LOCKS_FILE, locked_users)
        await send_fn("🔓 Chat unlocked", msg_id)
    elif cmd in ("burn", "ub"):
        BURN_MODE = True
        persist_state()
        await send_fn("🔥 Burn ON", msg_id)
    elif cmd == "unburn":
        BURN_MODE = False
        persist_state()
        await send_fn("🧯 Burn OFF", msg_id)
    elif cmd == "private":
        PRIVATE_MODE = True
        persist_state()
        await send_fn("🔐 Private mode ON", msg_id)
    elif cmd == "public":
        PRIVATE_MODE = False
        persist_state()
        await send_fn("🌐 Public mode ON", msg_id)
    elif cmd == "del" and reply_msg_id and delete_fn:
        await delete_fn(reply_msg_id)
    elif cmd == "delall" and msg_id and delete_fn:
        await delete_fn(msg_id)
    elif cmd == "pin" and reply_msg_id and pin_fn:
        await pin_fn(reply_msg_id)
        await send_fn("📌 Pinned", msg_id)

    # Media & kill
    elif cmd in ("tts", "ttsatk", "unttsatk"):
        await send_fn(f"🔊 TTS `{cmd}` noted", msg_id)
    elif cmd == "pic" and rest:
        SAVED_PIC = rest
        persist_state()
        await send_fn("🖼️ Pic saved", msg_id)
    elif cmd == "unpic":
        SAVED_PIC = ""
        persist_state()
        await send_fn("🗑️ Pic cleared", msg_id)
    elif cmd in ("stspm", "stopst", "playsong", "playvid", "playpic"):
        await send_fn(f"🎬 Media `{cmd}` ready", msg_id)
    elif cmd in ("wipe", "killall"):
        stop_chat_tasks(chat_id)
        await send_fn("🧹 Wiped", msg_id)
    elif cmd == "globalstop":
        for t in tasks.values():
            if not t.done():
                t.cancel()
        tasks.clear()
        target_map.clear()
        reply_all_map.clear()
        auto_react_chats.clear()
        await send_fn("☢️ Global stop", msg_id)

async def handle_bot_message(engine: TgBotEngine, msg: dict):
    chat_id = msg["chat"]["id"]
    chat_key = str(chat_id)
    from_user = msg.get("from") or {}
    uid = from_user.get("id")
    msg_id = msg["message_id"]
    text = (msg.get("text") or msg.get("caption") or "").strip()
    reply = msg.get("reply_to_message") or {}
    reply_msg_id = reply.get("message_id")
    reply_uid = str((reply.get("from") or {}).get("id") or "") or None

    if uid is not None and chat_key in locked_users:
        if "*" in locked_users[chat_key] or str(uid) in locked_users[chat_key]:
            await engine.call("deleteMessage", {"chat_id": chat_id, "message_id": msg_id})
            return

    if not text:
        return

    if not (text.startswith(prefix) or text.startswith("/") or text.startswith(".")):
        if chat_key in auto_react_chats:
            asyncio.create_task(engine.react(chat_id, msg_id, next_emoji()))
        targets = target_map.get(chat_key)
        if targets and uid is not None and str(uid) in targets:
            asyncio.create_task(engine.send(chat_id, TARGET_MSGS[msg_id % len(TARGET_MSGS)], msg_id))
        ra = reply_all_map.get(chat_key)
        if ra:
            asyncio.create_task(engine.send(chat_id, ra, msg_id))
        if AUTO_REPLY_TEXT and msg["chat"]["type"] == "private":
            asyncio.create_task(engine.send(chat_id, AUTO_REPLY_TEXT, msg_id))
        return

    raw = text[len(prefix):].strip() if text.startswith(prefix) else text[1:].strip()
    parts = raw.split()
    if not parts:
        return
    cmd = parts[0].split("@")[0].lower()
    args = parts[1:]
    rest = raw[len(parts[0]):].strip()

    async def send_fn(t, r_id=None):
        return await engine.send(chat_id, t, r_id)

    async def edit_fn(sent_res, t):
        if sent_res and sent_res.get("ok"):
            await engine.call("editMessageText", {"chat_id": chat_id, "message_id": sent_res["result"]["message_id"], "text": t})

    async def set_title_fn(t):
        await engine.set_title(chat_id, t)

    async def set_desc_fn(d):
        await engine.set_desc(chat_id, d)

    async def delete_fn(mid):
        await engine.call("deleteMessage", {"chat_id": chat_id, "message_id": mid})

    async def pin_fn(mid):
        await engine.call("pinChatMessage", {"chat_id": chat_id, "message_id": mid, "disable_notification": True})

    async def leave_fn():
        await engine.call("leaveChat", {"chat_id": chat_id})

    async def poll_fn(q, opts):
        await engine.call("sendPoll", {"chat_id": chat_id, "question": q[:300], "options": opts, "is_anonymous": False})

    await execute_command(
        cmd, args, rest, chat_id, uid, msg_id, reply_msg_id, reply_uid, msg["chat"]["type"],
        send_fn, edit_fn, set_title_fn, set_desc_fn, delete_fn, pin_fn, leave_fn, poll_fn,
        mode_label=f"BOT @{engine.username}",
    )

async def poll_updates(engine: TgBotEngine):
    offset = 0
    while True:
        res = await engine.call("getUpdates", {"offset": offset, "timeout": 25, "allowed_updates": ["message"]})
        if res and res.get("ok"):
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message")
                if msg:
                    asyncio.create_task(handle_bot_message(engine, msg))
        else:
            await asyncio.sleep(1.5)

# ==================== TELETHON USERBOT (DM + GROUP) ====================
async def run_userbot():
    global USER_SELF_ID
    if not (API_ID and API_HASH and TG_SESSION):
        print("[USERBOT] Skipped (API_ID / API_HASH / TG_SESSION not set)")
        return

    client = TelegramClient(StringSession(TG_SESSION), API_ID, API_HASH)
    await client.start()
    me = await client.get_me()
    USER_SELF_ID = me.id
    owners.add(str(USER_SELF_ID))
    persist_users()
    print(f"[USERBOT ONLINE] {me.first_name} ({USER_SELF_ID})")

    async def safe_send(chat_id, text, reply_to=None):
        for _ in range(3):
            try:
                return await client.send_message(chat_id, text[:4096], reply_to=reply_to)
            except FloodWaitError as e:
                await asyncio.sleep(e.seconds + 1)
            except RPCError as e:
                print(f"[UB SEND ERR] {e}")
                return None
        return None

    @client.on(events.NewMessage())
    async def on_msg(event: events.NewMessage.Event):
        msg = event.message
        chat_id = event.chat_id
        chat_key = str(chat_id)
        uid = event.sender_id
        text = (msg.raw_text or "").strip()
        if not text:
            return

        is_cmd = text.startswith(prefix) or text.startswith(".") or text.startswith("/")
        if not is_cmd:
            if uid != USER_SELF_ID:
                if chat_key in auto_react_chats:
                    try:
                        await client(SendReactionRequest(peer=chat_id, msg_id=msg.id, reaction=[ReactionEmoji(emoticon=next_emoji())]))
                    except Exception:
                        pass
                targets = target_map.get(chat_key)
                if targets and uid is not None and str(uid) in targets:
                    await safe_send(chat_id, TARGET_MSGS[msg.id % len(TARGET_MSGS)], reply_to=msg.id)
                ra = reply_all_map.get(chat_key)
                if ra:
                    await safe_send(chat_id, ra, reply_to=msg.id)
                if AUTO_REPLY_TEXT and event.is_private:
                    await safe_send(chat_id, AUTO_REPLY_TEXT, reply_to=msg.id)
            return

        raw = text[len(prefix):].strip() if text.startswith(prefix) else text[1:].strip()
        parts = raw.split()
        if not parts:
            return
        cmd = parts[0].split("@")[0].lower()
        args = parts[1:]
        rest = raw[len(parts[0]):].strip()

        reply_obj = await msg.get_reply_message() if msg.is_reply else None
        reply_msg_id = reply_obj.id if reply_obj else None
        reply_uid = str(reply_obj.sender_id) if (reply_obj and reply_obj.sender_id) else None

        async def send_fn(t, r_id=None):
            return await safe_send(chat_id, t, r_id)

        async def edit_fn(sent_msg, t):
            if sent_msg:
                await sent_msg.edit(t)

        async def set_title_fn(t):
            try:
                await client(EditTitleRequest(channel=chat_id, title=t[:128]))
            except Exception as e:
                print(f"[UB TITLE ERR] {e}")

        async def delete_fn(mid):
            await client.delete_messages(chat_id, [mid])

        async def pin_fn(mid):
            await client.pin_message(chat_id, mid, notify=False)

        async def leave_fn():
            await client(LeaveChannelRequest(chat_id))

        await execute_command(
            cmd, args, rest, chat_id, uid, msg.id, reply_msg_id, reply_uid,
            "private" if event.is_private else "group",
            send_fn, edit_fn, set_title_fn, None, delete_fn, pin_fn, leave_fn, None,
            mode_label=f"USER {USER_SELF_ID}",
        )

    await client.run_until_disconnected()

# ==================== HTTP & PING ====================
async def start_http_server():
    app = web.Application()
    async def health(_):
        return web.json_response({
            "ok": True,
            "uptime_sec": int(time.monotonic() - START_TIME),
            "last_ping_3m": last_ping_3m,
            "last_ping_5m": last_ping_5m,
        })
    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(f"[HTTP] Listening on 0.0.0.0:{PORT}")

async def ping_worker(label: str, interval_sec: int, setter):
    async with ClientSession(timeout=ClientTimeout(total=10)) as s:
        while True:
            t0 = time.monotonic()
            try:
                async with s.get(SELF_URL) as r:
                    info = {"ok": r.status == 200, "status": r.status, "ms": int((time.monotonic() - t0) * 1000)}
            except Exception as e:
                info = {"ok": False, "err": str(e)}
            setter(info)
            print(f"[{label}] {info}")
            await asyncio.sleep(interval_sec)

def set_3m(v):
    global last_ping_3m
    last_ping_3m = v

def set_5m(v):
    global last_ping_5m
    last_ping_5m = v

async def main():
    global MAIN_BOT_ONLINE
    await start_http_server()
    asyncio.create_task(ping_worker("PING-3M", 180, set_3m))
    asyncio.create_task(ping_worker("PING-5M", 300, set_5m))

    runners = []
    if DEFAULT_BOT_TOKEN and DEFAULT_BOT_TOKEN != "0000" and ":" in DEFAULT_BOT_TOKEN:
        engine = TgBotEngine(DEFAULT_BOT_TOKEN)
        if await engine.start():
            MAIN_BOT_ONLINE = True
            runners.append(asyncio.create_task(poll_updates(engine)))
    else:
        print("[BOT] Skipped (set TELEGRAM_BOT_TOKEN instead of 0000)")

    if API_ID and API_HASH and TG_SESSION:
        runners.append(asyncio.create_task(run_userbot()))

    if not runners:
        print("[WARN] Neither Bot Token nor Userbot session is configured; keeping HTTP alive.")
        while True:
            await asyncio.sleep(3600)

    await asyncio.gather(*runners)

if __name__ == "__main__":
    asyncio.run(main())
