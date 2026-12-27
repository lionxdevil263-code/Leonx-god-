import asyncio
import json
import os
import time
from pathlib import Path
from aiohttp import web, ClientSession, ClientTimeout

# ==================== CONFIG ====================
DEFAULT_BOT_TOKEN = os.getenv(
    "TELEGRAM_BOT_TOKEN",
    "9085733577:AAGA3pNG1vJ6KYrlH7BBppm-UZmVYVrTL",
).strip()
DEFAULT_OWNER_ID = os.getenv("OWNER_ID", "9E6746030040").strip()
PORT = int(os.getenv("PORT", "3000"))
SELF_URL = (
    os.getenv("RAILWAY_STATIC_URL")
    and f"https://{os.getenv('RAILWAY_STATIC_URL')}"
) or (
    os.getenv("RAILWAY_PUBLIC_DOMAIN")
    and f"https://{os.getenv('RAILWAY_PUBLIC_DOMAIN')}"
) or os.getenv("APP_URL") or f"http://127.0.0.1:{PORT}"

BASE_DIR = Path.home() / "linux_tg_py"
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
    "〘{T}〙 ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ßʜᴏꜱᴅᴀ ғᴀᴛ ɢᴀʏᴀ 『💙』",
    "{T}_____/𝑹𝑵𝑫𝑰 𝑲𝑨 𝑩𝑬𝑻𝑨 🇫🇷",
    "{T} TᴇRᴇ BᴀᴀP 𝐃ᴇꪜ अब्बू",
    "{T} तेरा बाप 𝐃ᴇꪜ के अलावा कोई ओर होसकता हे क्या?🎀",
]
TARGET_MSGS = [
    "Chal Tmkb Me Ghuss Ke Nanga Nachh Kruuu 🦈🦈",
    "🔥ꪻꫀ᥅ﺃ ꪑꪖꪖ ꪗꪖꫝꪖ ᥴꪊᦔꪻﺃ ꫝꫀꫀ 💢",
    "🧬Tmkc random 🤢🤢🖕🏻🖕🏻🖕🏻🧬",
]

def load_json(p: Path, default):
    try:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        pass
    return default

def save_json(p: Path, data):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(p)

owners = set(str(x) for x in load_json(USERS_FILE, {"owners": [DEFAULT_OWNER_ID]}).get("owners", []))
if DEFAULT_OWNER_ID:
    owners.add(DEFAULT_OWNER_ID)
save_json(USERS_FILE, {"owners": sorted(owners)})

prefix = load_json(PREFIX_FILE, {"prefix": "."}).get("prefix", ".")
locked_users = load_json(LOCKS_FILE, {})

START_TIME = time.monotonic()
last_ping_3m = None
last_ping_5m = None
auto_react_chats = set()
tasks: dict[str, asyncio.Task] = {}
target_map: dict[str, set[str]] = {}
reply_all_map: dict[str, str] = {}
emoji_cursor = 0

def next_emoji() -> str:
    global emoji_cursor
    em = ALL_EMOJIS[emoji_cursor % len(ALL_EMOJIS)]
    emoji_cursor += 1
    return em

def is_owner(uid) -> bool:
    s = str(uid)
    return s in owners or s.lower() in {o.lower() for o in owners}

class TgEngine:
    def __init__(self, token: str):
        self.token = token
        self.api = f"https://api.telegram.org/bot{token}"
        self.session: ClientSession | None = None
        self.bot_id = None
        self.username = ""

    async def start(self):
        self.session = ClientSession(timeout=ClientTimeout(total=35))
        me = await self.call("getMe")
        if me and me.get("ok"):
            self.bot_id = me["result"]["id"]
            self.username = me["result"].get("username", "")
            print(f"[TG] ONLINE @{self.username} ({self.bot_id})")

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
                    return data
            except Exception:
                await asyncio.sleep(0.4)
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

def stop_chat_tasks(chat_id):
    key_prefix = f"{chat_id}:"
    for k in [k for k in tasks if k.startswith(key_prefix)]:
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

async def menu_text(engine: TgEngine) -> str:
    up = int(time.monotonic() - START_TIME)
    return (
        f"🐧 LINUX MASTER MENU (PYTHON TG)\n"
        f"Prefix: {prefix} | Bot: @{engine.username}\n"
        f"Uptime: {up}s | Active Tasks: {len(tasks)}\n"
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

async def handle_message(engine: TgEngine, msg: dict):
    global prefix
    chat_id = msg["chat"]["id"]
    chat_key = str(chat_id)
    from_user = msg.get("from", {})
    uid = from_user.get("id")
    msg_id = msg["message_id"]
    text = (msg.get("text") or msg.get("caption") or "").strip()
    reply = msg.get("reply_to_message")

    if chat_key in locked_users and str(uid) in locked_users[chat_key]:
        await engine.call("deleteMessage", {"chat_id": chat_id, "message_id": msg_id})
        return

    if not text:
        return

    if not (text.startswith(prefix) or text.startswith("/") or text.startswith(".")):
        if chat_key in auto_react_chats:
            asyncio.create_task(engine.react(chat_id, msg_id, next_emoji()))
        targets = target_map.get(chat_key)
        if targets and str(uid) in targets:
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

    if cmd == "admin" and msg["chat"]["type"] == "private":
        owners.add(str(uid))
        save_json(USERS_FILE, {"owners": sorted(owners)})
        await engine.send(chat_id, f"👑 Owner granted: {uid}")
        return

    if not is_owner(uid):
        return

    if cmd in ("menu", "help", "start", "linux"):
        await engine.send(chat_id, await menu_text(engine))
    elif cmd == "ping":
        t0 = time.monotonic()
        sent = await engine.send(chat_id, "⚡ Measuring...")
        rtt = int((time.monotonic() - t0) * 1000)
        info = f"⚡ PING: {rtt}ms | Tasks: {len(tasks)}"
        if sent and sent.get("ok"):
            await engine.call("editMessageText", {"chat_id": chat_id, "message_id": sent["result"]["message_id"], "text": info})
    elif cmd in ("status", "sping"):
        up = int(time.monotonic() - START_TIME)
        await engine.send(chat_id, f"🖥️ URL: {SELF_URL}\nUptime: {up}s\n3m: {last_ping_3m}\n5m: {last_ping_5m}")
    elif cmd == "pre" and args:
        prefix = args[0]
        save_json(PREFIX_FILE, {"prefix": prefix})
        await engine.send(chat_id, f"✅ Prefix: {prefix}")
    elif cmd == "auto":
        if args and args[0].lower() in ("off", "stop"):
            auto_react_chats.discard(chat_key)
            await engine.send(chat_id, "🛑 AUTO REACT OFF")
        else:
            auto_react_chats.add(chat_key)
            await engine.send(chat_id, "⚡ AUTO REACT ON")
    elif cmd in SETS and rest:
        emojis = SETS[cmd]
        async def nc_loop():
            i = 0
            while True:
                await engine.set_title(chat_id, f"{rest} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(1.2)
        spawn_loop(f"{chat_id}:nc", nc_loop())
        await engine.send(chat_id, f"⚡ {cmd.upper()} ON")
    elif cmd == "allnc" and rest:
        async def allnc_loop():
            i = 0
            while True:
                await engine.set_title(chat_id, f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(1.2)
        spawn_loop(f"{chat_id}:allnc", allnc_loop())
        await engine.send(chat_id, "⚡ ALLNC ON")
    elif cmd == "fstop":
        stop_chat_tasks(chat_id)
        await engine.send(chat_id, "🛑 STOPPED")
    elif cmd == "spam" and rest:
        ms = 0.7
        target = rest
        if len(args) >= 2 and args[-1].isdigit():
            ms = max(int(args[-1]) / 1000.0, 0.25)
            target = " ".join(args[:-1])
        async def spam_loop():
            i = 0
            while True:
                tpl = WAR_STYLES[i % len(WAR_STYLES)].replace("{T}", target)
                body = "\n\n".join(tpl for _ in range(15))
                await engine.send(chat_id, body)
                i += 1
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spam", spam_loop())
    elif cmd == "spamfast":
        ms = 0.4
        txt = "LINUX"
        if args and args[0].isdigit():
            ms = max(int(args[0]) / 1000.0, 0.25)
            txt = " ".join(args[1:]) or txt
        elif rest:
            txt = rest
        async def spamfast_loop():
            while True:
                await asyncio.gather(
                    engine.send(chat_id, f"{next_emoji()} {txt}"),
                    engine.send(chat_id, f"{next_emoji()} {txt}"),
                    return_exceptions=True,
                )
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spamfast", spamfast_loop())
    elif cmd in ("stopspam", "stop"):
        for k in [k for k in tasks if k.startswith(f"{chat_id}:spam")]:
            tasks.pop(k).cancel()
    elif cmd == "txt" and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.25)
        txt = " ".join(args[:-1])
        async def txt_loop():
            while True:
                await engine.send(chat_id, txt)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:txt", txt_loop())
    elif cmd in ("stoptxt", "untxt"):
        t = tasks.pop(f"{chat_id}:txt", None)
        if t: t.cancel()
    elif cmd == "slide" and reply and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.25)
        txt = " ".join(args[:-1])
        ref_id = reply["message_id"]
        async def slide_loop():
            while True:
                await engine.send(chat_id, txt, ref_id)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:slide", slide_loop())
    elif cmd in ("stopslide", "uns"):
        t = tasks.pop(f"{chat_id}:slide", None)
        if t: t.cancel()
    elif cmd == "target" and reply:
        target_map.setdefault(chat_key, set()).add(str(reply["from"]["id"]))
        await engine.send(chat_id, "🎯 Target locked")
    elif cmd == "stoptarget":
        target_map.pop(chat_key, None)
    elif cmd == "replyall" and rest:
        reply_all_map[chat_key] = rest
        await engine.send(chat_id, "⚡ REPLYALL ON")
    elif cmd == "stopreplyall":
        reply_all_map.pop(chat_key, None)
    elif cmd == "lock" and reply:
        locked_users.setdefault(chat_key, [])
        tid = str(reply["from"]["id"])
        if tid not in locked_users[chat_key]:
            locked_users[chat_key].append(tid)
            save_json(LOCKS_FILE, locked_users)
        await engine.send(chat_id, f"🔒 Locked {tid}")
    elif cmd == "unlock" and reply:
        tid = str(reply["from"]["id"])
        if chat_key in locked_users and tid in locked_users[chat_key]:
            locked_users[chat_key].remove(tid)
            save_json(LOCKS_FILE, locked_users)
        await engine.send(chat_id, f"🔓 Unlocked {tid}")
    elif cmd == "del" and reply:
        await engine.call("deleteMessage", {"chat_id": chat_id, "message_id": reply["message_id"]})
    elif cmd in ("wipe", "killall"):
        stop_chat_tasks(chat_id)
        await engine.send(chat_id, "🧹 Wiped")
    elif cmd == "globalstop":
        for t in tasks.values():
            t.cancel()
        tasks.clear()
        target_map.clear()
        reply_all_map.clear()
        auto_react_chats.clear()
        await engine.send(chat_id, "☢️ Global stop")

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

async def poll_updates(engine: TgEngine):
    offset = 0
    while True:
        res = await engine.call("getUpdates", {"offset": offset, "timeout": 25, "allowed_updates": ["message"]})
        if res and res.get("ok"):
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message")
                if msg:
                    asyncio.create_task(handle_message(engine, msg))
        else:
            await asyncio.sleep(1.5)

async def main():
    if not DEFAULT_BOT_TOKEN or ":" not in DEFAULT_BOT_TOKEN:
        raise RuntimeError("Invalid TELEGRAM_BOT_TOKEN")
    await start_http_server()
    asyncio.create_task(ping_worker("PING-3M", 180, set_3m))
    asyncio.create_task(ping_worker("PING-5M", 300, set_5m))
    engine = TgEngine(DEFAULT_BOT_TOKEN)
    await engine.start()
    try:
        await poll_updates(engine)
    finally:
        await engine.close()

if __name__ == "__main__":
    asyncio.run(main())
