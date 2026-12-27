import asyncio
import json
import os
import time
from pathlib import Path
from aiohttp import web, ClientSession, ClientTimeout

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError, RPCError
from telethon.sessions import StringSession
from telethon.tl.functions.channels import EditTitleRequest
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji

# ==================== CONFIG ====================
DEFAULT_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "9085733577:AAGA3pNG1vJ6KYrlH7BBppm-UZmVYVrTL9E").strip()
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
TARGET_MSGS = [
    "🦈🦈",
    "💢",
    "🧬",
]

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

owners = set(str(x) for x in load_json(USERS_FILE, {"owners": []}).get("owners", []) if str(x).isdigit())
if DEFAULT_OWNER_ID.isdigit():
    owners.add(DEFAULT_OWNER_ID)

prefix = str(load_json(PREFIX_FILE, {"prefix": "."}).get("prefix", "."))
locked_users: dict[str, list[str]] = load_json(LOCKS_FILE, {})

START_TIME = time.monotonic()
last_ping_3m = None
last_ping_5m = None
auto_react_chats: set[str] = set()
tasks: dict[str, asyncio.Task] = {}
target_map: dict[str, set[str]] = {}
reply_all_map: dict[str, str] = {}
emoji_cursor = 0
USER_SELF_ID: int | None = None

def next_emoji() -> str:
    global emoji_cursor
    em = ALL_EMOJIS[emoji_cursor % len(ALL_EMOJIS)]
    emoji_cursor += 1
    return em

def is_bot_owner(uid) -> bool:
    if uid is None:
        return False
    s = str(uid)
    if not owners:
        return True  # agar OWNER_ID set nahi hai to block na kare (setup ke liye)
    return s in owners

def is_user_owner(uid: int | None) -> bool:
    if uid is None:
        return False
    if USER_SELF_ID is not None and uid == USER_SELF_ID:
        return True
    return str(uid) in owners

def stop_chat_tasks(chat_id):
    key_prefix = f"{chat_id}:"
    for k in [k for k in list(tasks.keys()) if k.startswith(key_prefix)]:
        t = tasks.pop(k, None)
        if t and not t.done():
            t.cancel()
    target_map.pop(str(chat_id), None)
    reply_all_map.pop(str(chat_id), None)
    auto_react_chats.discard(str(chat_id))

def spawn_loop(key: str, coro):
    old = tasks.get(key)
    if old and not old.done():
        old.cancel()
    tasks[key] = asyncio.create_task(coro)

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
                        print(f"[BOT 429] sleep {retry}s")
                        await asyncio.sleep(max(retry, 1))
                        continue
                    if not data.get("ok") and method != "getUpdates":
                        print(f"[BOT API ERR] {method}: {data}")
                    return data
            except Exception as e:
                print(f"[BOT CALL EXC] {method}: {e}")
                await asyncio.sleep(0.5)
        return None

    async def send(self, chat_id, text: str, reply_to: int | None = None):
        body = {"chat_id": chat_id, "text": text[:4096]}
        if reply_to:
            body["reply_to_message_id"] = reply_to
        return await self.call("sendMessage", body)

    async def set_title(self, chat_id, title: str):
        return await self.call("setChatTitle", {"chat_id": chat_id, "title": title[:128]})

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

def menu_text(label: str) -> str:
    up = int(time.monotonic() - START_TIME)
    return (
        f"🐧 LINUX MASTER MENU ({label})\n"
        f"Prefix: {prefix} | Uptime: {up}s | Tasks: {len(tasks)}\n"
        f"• {prefix}ping / {prefix}status\n"
        f"• {prefix}pre <pfx> | {prefix}admin | {prefix}wipe | {prefix}globalstop\n"
        f"• {prefix}f1..{prefix}f7 <txt> | {prefix}allnc <txt> | {prefix}fstop\n"
        f"• {prefix}spam <txt> [ms] | {prefix}spamfast [ms] <txt> | {prefix}stopspam\n"
        f"• {prefix}txt <txt> <ms> | {prefix}stoptxt\n"
        f"• {prefix}slide <txt> <ms> (reply) | {prefix}stopslide\n"
        f"• {prefix}target (reply) | {prefix}stoptarget\n"
        f"• {prefix}replyall <txt> | {prefix}stopreplyall\n"
        f"• {prefix}auto | {prefix}auto off\n"
        f"• {prefix}lock / {prefix}unlock (reply) | {prefix}del (reply)"
    )

async def handle_bot_message(engine: TgBotEngine, msg: dict):
    global prefix
    chat_id = msg["chat"]["id"]
    chat_key = str(chat_id)
    from_user = msg.get("from") or {}
    uid = from_user.get("id")
    msg_id = msg["message_id"]
    text = (msg.get("text") or msg.get("caption") or "").strip()
    reply = msg.get("reply_to_message")

    if uid is not None and chat_key in locked_users and str(uid) in locked_users[chat_key]:
        await engine.call("deleteMessage", {"chat_id": chat_id, "message_id": msg_id})
        return

    if not text:
        return

    if not (text.startswith(prefix) or text.startswith("/") or text.startswith(".")):
        if chat_key in auto_react_chats:
            asyncio.create_task(engine.react(chat_id, msg_id, next_emoji()))
        targets = target_map.get(chat_key)
        if targets and uid is not None and str(uid) in targets:
            pick = TARGET_MSGS[msg_id % len(TARGET_MSGS)]
            asyncio.create_task(engine.send(chat_id, pick, msg_id))
        ra = reply_all_map.get(chat_key)
        if ra:
            asyncio.create_task(engine.send(chat_id, ra, msg_id))
        return

    raw = text[len(prefix):].strip() if text.startswith(prefix) else text[1:].strip()
    parts = raw.split()
    if not parts:
        return
    cmd = parts[0].split("@")[0].lower()
    args = parts[1:]
    rest = raw[len(parts[0]):].strip()

    if cmd == "admin" and msg["chat"]["type"] == "private" and uid is not None:
        owners.add(str(uid))
        save_json(USERS_FILE, {"owners": sorted(owners)})
        await engine.send(chat_id, f"👑 Owner granted: {uid}", msg_id)
        return

    if not is_bot_owner(uid):
        return

    if cmd in ("menu", "help", "start", "linux"):
        await engine.send(chat_id, menu_text(f"BOT @{engine.username}"), msg_id)
    elif cmd == "ping":
        t0 = time.monotonic()
        sent = await engine.send(chat_id, "⚡ Measuring...", msg_id)
        rtt = int((time.monotonic() - t0) * 1000)
        if sent and sent.get("ok"):
            await engine.call("editMessageText", {
                "chat_id": chat_id,
                "message_id": sent["result"]["message_id"],
                "text": f"⚡ PING: {rtt}ms | Tasks: {len(tasks)}",
            })
    elif cmd in ("status", "sping"):
        up = int(time.monotonic() - START_TIME)
        await engine.send(chat_id, f"🖥️ URL: {SELF_URL}\nUptime: {up}s\n3m: {last_ping_3m}\n5m: {last_ping_5m}", msg_id)
    elif cmd == "pre" and args:
        prefix = args[0]
        save_json(PREFIX_FILE, {"prefix": prefix})
        await engine.send(chat_id, f"✅ Prefix: {prefix}", msg_id)
    elif cmd == "auto":
        if args and args[0].lower() in ("off", "stop"):
            auto_react_chats.discard(chat_key)
            await engine.send(chat_id, "🛑 AUTO REACT OFF", msg_id)
        else:
            auto_react_chats.add(chat_key)
            await engine.send(chat_id, "⚡ AUTO REACT ON", msg_id)
    elif cmd in SETS and rest:
        emojis = SETS[cmd]
        async def nc_loop():
            i = 0
            while True:
                await engine.set_title(chat_id, f"{rest} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:nc", nc_loop())
        await engine.send(chat_id, f"⚡ {cmd.upper()} ON", msg_id)
    elif cmd == "allnc" and rest:
        async def allnc_loop():
            i = 0
            while True:
                await engine.set_title(chat_id, f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:allnc", allnc_loop())
        await engine.send(chat_id, "⚡ ALLNC ON", msg_id)
    elif cmd == "fstop":
        stop_chat_tasks(chat_id)
        await engine.send(chat_id, "🛑 STOPPED", msg_id)
    elif cmd == "spam" and rest:
        ms = 0.9
        target = rest
        if len(args) >= 2 and args[-1].isdigit():
            ms = max(int(args[-1]) / 1000.0, 0.5)
            target = " ".join(args[:-1])
        async def spam_loop():
            i = 0
            while True:
                tpl = WAR_STYLES[i % len(WAR_STYLES)].replace("{T}", target)
                body = "\n\n".join(tpl for _ in range(10))
                await engine.send(chat_id, body)
                i += 1
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spam", spam_loop())
    elif cmd == "spamfast":
        ms = 0.6
        txt = "LINUX"
        if args and args[0].isdigit():
            ms = max(int(args[0]) / 1000.0, 0.5)
            txt = " ".join(args[1:]) or txt
        elif rest:
            txt = rest
        async def spamfast_loop():
            while True:
                await engine.send(chat_id, f"{next_emoji()} {txt}")
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spamfast", spamfast_loop())
    elif cmd in ("stopspam", "stop"):
        for k in [k for k in list(tasks.keys()) if k.startswith(f"{chat_id}:spam")]:
            t = tasks.pop(k, None)
            if t and not t.done():
                t.cancel()
        await engine.send(chat_id, "🛑 SPAM STOPPED", msg_id)
    elif cmd == "txt" and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.5)
        txt = " ".join(args[:-1])
        async def txt_loop():
            while True:
                await engine.send(chat_id, txt)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:txt", txt_loop())
    elif cmd in ("stoptxt", "untxt"):
        t = tasks.pop(f"{chat_id}:txt", None)
        if t and not t.done():
            t.cancel()
        await engine.send(chat_id, "🛑 TXT STOPPED", msg_id)
    elif cmd == "slide" and reply and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.5)
        txt = " ".join(args[:-1])
        ref_id = reply["message_id"]
        async def slide_loop():
            while True:
                await engine.send(chat_id, txt, ref_id)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:slide", slide_loop())
    elif cmd in ("stopslide", "uns"):
        t = tasks.pop(f"{chat_id}:slide", None)
        if t and not t.done():
            t.cancel()
        await engine.send(chat_id, "🛑 SLIDE STOPPED", msg_id)
    elif cmd == "target" and reply and reply.get("from"):
        target_map.setdefault(chat_key, set()).add(str(reply["from"]["id"]))
        await engine.send(chat_id, "🎯 Target locked", msg_id)
    elif cmd == "stoptarget":
        target_map.pop(chat_key, None)
        await engine.send(chat_id, "🛑 TARGET OFF", msg_id)
    elif cmd == "replyall" and rest:
        reply_all_map[chat_key] = rest
        await engine.send(chat_id, "⚡ REPLYALL ON", msg_id)
    elif cmd == "stopreplyall":
        reply_all_map.pop(chat_key, None)
        await engine.send(chat_id, "🛑 REPLYALL OFF", msg_id)
    elif cmd == "lock" and reply and reply.get("from"):
        locked_users.setdefault(chat_key, [])
        tid = str(reply["from"]["id"])
        if tid not in locked_users[chat_key]:
            locked_users[chat_key].append(tid)
            save_json(LOCKS_FILE, locked_users)
        await engine.send(chat_id, f"🔒 Locked {tid}", msg_id)
    elif cmd == "unlock" and reply and reply.get("from"):
        tid = str(reply["from"]["id"])
        if chat_key in locked_users and tid in locked_users[chat_key]:
            locked_users[chat_key].remove(tid)
            save_json(LOCKS_FILE, locked_users)
        await engine.send(chat_id, f"🔓 Unlocked {tid}", msg_id)
    elif cmd == "del" and reply:
        await engine.call("deleteMessage", {"chat_id": chat_id, "message_id": reply["message_id"]})
    elif cmd in ("wipe", "killall"):
        stop_chat_tasks(chat_id)
        await engine.send(chat_id, "🧹 Wiped", msg_id)
    elif cmd == "globalstop":
        for t in tasks.values():
            if not t.done():
                t.cancel()
        tasks.clear()
        target_map.clear()
        reply_all_map.clear()
        auto_react_chats.clear()
        await engine.send(chat_id, "☢️ Global stop", msg_id)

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
    global prefix, USER_SELF_ID
    if not (API_ID and API_HASH and TG_SESSION):
        print("[USERBOT] Skipped (API_ID / API_HASH / TG_SESSION not set)")
        return

    client = TelegramClient(StringSession(TG_SESSION), API_ID, API_HASH)
    await client.start()
    me = await client.get_me()
    USER_SELF_ID = me.id
    owners.add(str(USER_SELF_ID))
    save_json(USERS_FILE, {"owners": sorted(owners)})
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
        global prefix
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
            return

        if not is_user_owner(uid):
            return

        raw = text[len(prefix):].strip() if text.startswith(prefix) else text[1:].strip()
        parts = raw.split()
        if not parts:
            return
        cmd = parts[0].split("@")[0].lower()
        args = parts[1:]
        rest = raw[len(parts[0]):].strip()

        if cmd in ("menu", "help", "start", "linux"):
            await safe_send(chat_id, menu_text(f"USERBOT {USER_SELF_ID}"), reply_to=msg.id)
        elif cmd == "ping":
            t0 = time.monotonic()
            sent = await safe_send(chat_id, "⚡ Measuring...", reply_to=msg.id)
            if sent:
                await sent.edit(f"⚡ PING: {int((time.monotonic() - t0)*1000)}ms | Tasks: {len(tasks)}")
        elif cmd == "pre" and args:
            prefix = args[0]
            save_json(PREFIX_FILE, {"prefix": prefix})
            await safe_send(chat_id, f"✅ Prefix: {prefix}", reply_to=msg.id)
        elif cmd in SETS and rest:
            emojis = SETS[cmd]
            async def ub_nc():
                i = 0
                while True:
                    try:
                        await client(EditTitleRequest(channel=chat_id, title=f"{rest} {emojis[i % len(emojis)]}"[:128]))
                    except Exception as e:
                        print(f"[UB TITLE ERR] {e}")
                    i += 1
                    await asyncio.sleep(1.5)
            spawn_loop(f"{chat_id}:nc", ub_nc())
            await safe_send(chat_id, f"⚡ {cmd.upper()} ON", reply_to=msg.id)
        elif cmd == "fstop":
            stop_chat_tasks(chat_id)
            await safe_send(chat_id, "🛑 STOPPED", reply_to=msg.id)
        elif cmd == "globalstop":
            for t in tasks.values():
                if not t.done():
                    t.cancel()
            tasks.clear()
            target_map.clear()
            reply_all_map.clear()
            auto_react_chats.clear()
            await safe_send(chat_id, "☢️ Global stop", reply_to=msg.id)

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
    await start_http_server()
    asyncio.create_task(ping_worker("PING-3M", 180, set_3m))
    asyncio.create_task(ping_worker("PING-5M", 300, set_5m))

    runners = []
    if DEFAULT_BOT_TOKEN and DEFAULT_BOT_TOKEN != "0000" and ":" in DEFAULT_BOT_TOKEN:
        engine = TgBotEngine(DEFAULT_BOT_TOKEN)
        if await engine.start():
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
