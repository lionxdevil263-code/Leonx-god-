import asyncio
import json
import os
import re
import shutil
import tempfile
import time
from pathlib import Path
from aiohttp import web, ClientSession, ClientTimeout, FormData

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError, RPCError
from telethon.sessions import StringSession
from telethon.tl.functions.channels import EditTitleRequest, InviteToChannelRequest, LeaveChannelRequest
from telethon.tl.functions.messages import AddChatUserRequest, ImportChatInviteRequest, SendReactionRequest
from telethon.tl.types import ReactionEmoji

# ==================== CONFIG ====================
DEFAULT_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "9085733577:AAGA3pNG1vJ6KYrlH7BBppm-UZmVYVrTL9E").strip()
DEFAULT_OWNER_ID = os.getenv("OWNER_ID", "6746030040").strip()

API_ID = int(os.getenv("API_ID", "34640941").strip() or "")
API_HASH = os.getenv("API_HASH", "8271ede093e2d7ec0d021872448da126").strip()
TG_SESSION = os.getenv("TG_SESSION", "1BVtsOIwBu2Pk5OpVkcpdlarBmsEN53i4iId8CZVbwOOU9R3MhT2W27UjM3P661k2O5tzeJ0G9GxPfLssQ_v0nGGGT0J_ptuXeNVUD-MMY3zKfS9usQcLaZVq5OK-6mVvWOCdjrgY5ExRzmvITnHa1r4yS_EQUyzRu9RZWt36V7rJrNLsA0ruax328GJveePbGZb22BQ5MRTw-pD7FdJELPyFIlHiKBiLRIueQFoGudE5m3ZfiGU2HXrAW7QvTOLEl1rohQUS05tCucF1web2_f43Y-dpplN1FpQL2u6RbraqF3bk_G3ixI1EDZJII7v0MNed0u6eROFQtG6BxuT16G7SeMcyo84=").strip()

PORT = int(os.getenv("PORT", "3000"))
RENDER_EXTERNAL_URL = (os.getenv("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
RAILWAY_DOMAIN = (os.getenv("RAILWAY_PUBLIC_DOMAIN") or "").strip().rstrip("/")
APP_URL = (os.getenv("APP_URL") or "").strip().rstrip("/")
SELF_URL = (
    RENDER_EXTERNAL_URL
    or (f"https://{RAILWAY_DOMAIN}" if RAILWAY_DOMAIN else "")
    or APP_URL
    or f"http://127.0.0.1:{PORT}"
).rstrip("/")

BASE_DIR = Path.home() / "linux_tg_hybrid"
DATA_DIR = BASE_DIR / "data"
MEDIA_DIR = BASE_DIR / "media_cache"
DATA_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

USERS_FILE = DATA_DIR / "users.json"
PREFIX_FILE = DATA_DIR / "prefix.json"
LOCKS_FILE = DATA_DIR / "locked.json"
STATE_FILE = DATA_DIR / "state.json"

USER_EXTRA_EMOJIS = [
    "😀", "😃", "😄", "😁", "😆", "😅", "😂", "🤣", "🥲", "🥹", "😊", "😇", "🙂", "🙃", "😉", "😌", "😍", "🥰", "😘",
    "🤩", "🥳", "😎", "🥸", "🤯", "🥶", "🥵", "😱", "🔥", "⚡", "💥", "🐉", "👑", "🖤", "💜", "💙", "💚", "💛", "🧡", "❤️",
]

EXTRA_EMOJIS_RAW = (
    "😀 😃 😄 😁 😆 😅 😂 🤣 🥲 🥹 😊 😇 🙂 🙃 😉 😌 😍 🥰 😘 😗 😙 😚 😋 😛 😝 😜 🤪 🤨 🧐 🤓 😎 🥸 🤩 🥳 😏 😒 😞 😔 😟 😕 🙁 ☹️ 😣 😖 😫 😩 🥺 😢 😭 😤 😠 😡 🤬 🤯 😳 🥵 🥶 😱 😨 😰 😥 😓 🤗 🤔 🤭 🫢 🫣 🤫 🤥 😶 😐 😑 😬 🙄 😯 😦 😧 😮 😲 🥱 😴 🤤 😪 😵 🤐 🥴 🤢 🤮 🤧 😷 🤒 🤕 🤑 🤠 😈 👿 👹 👺 💀 ☠️ 👻 👽 👾 🤖 💩 😺 😸 😹 😻 😼 😽 🙀 😿 😾 🫨 🫩 🫠 🫡 🫤 🫥 😶‍🌫️ 😮‍💨 😵‍💫 🙂‍↔️ 🙂‍↕️ "
    "👋 🤚 🖐 ✋ 🖖 👌 🤌 🤏 ✌️ 🤞 🤟 🤘 🤙 👈 👉 👆 👇 👍 👎 ✊ 👊 🤛 🤜 👏 🙌 🫶 👐 🤦 💁 🙋 🙇 🤷 💆 💇 🚶 🏃 💃 🕺 👯 🧖 🧗 🏇 ⛷ 🏂 🏌️ 🏄 🚣 🏊 🚴 🚵 🤸 🤼 🤽 🤾 🤹 💅 🤳 💪 🦵 🦶 👂 🦻 👃 🧠 🫀 🫁 🦷 🦴 👀 👁 👅 👄 💋 🩸 🤝 🫱🏻‍🫲🏼 🫱🏼‍🫲🏽 🫱🏽‍🫲🏾 🫱🏾‍🫲🏿 🫶🏻 🫶🏼 🫶🏽 🫶🏾 🫶🏿 🫂 🏻 🏼 🏽 🏾 🏿 "
    "👶 👧 🧒 👦 👩 🧑 👨 👵 🧓 👴 👮 🕵️ 💂 🥷 👷 🤴 👸 👳 👲 🧕 🤵 👰 🤰 🫃 🫄 🤱 👼 🎅 🤶 🦸 🦹 🧙 🧚 🧛 🧜 🧝 🧞 🧟 🧌 🧑‍💻 👩‍💻 👨‍💻 🧑‍🔬 👩‍🔬 👨‍🔬 🧑‍🎨 👩‍🎨 👨‍🎨 🧑‍🚀 👩‍🚀 👨‍🚀 🧑‍🚒 👩‍🚒 👨‍🚒 🙋‍♂️ 🙋‍♀️ 🤷‍♂️ 🤷‍♀️ 🤦‍♂️ 🤦‍♀️ 🤦🏿‍♂️ 🤦🏿‍♀️ 🙅‍♂️ 🙅‍♀️ 🙆‍♂️ 🙆‍♀️ 💁‍♂️ 💁‍♀️ 🙇‍♂️ 🙇‍♀️ 🙎‍♂️ 🙎‍♀️ 🙍‍♂️ 🙍‍♀️ 🧖‍♂️ 🧖‍♀️ 🧗‍♂️ 🧗‍♀️ 🏋️‍♂️ 🏋️‍♀️ 🚴‍♂️ 🚴‍♀️ 🚵‍♂️ 🚵‍♀️ 🏃‍♂️ 🏃‍♀️ 🚶‍♂️ 🚶‍♀️ 👨‍👩‍👧 👨‍👩‍👧‍👦 👨‍👩‍👦‍👦 👨‍👩‍👧‍👧 👨‍👨‍👦 👨‍👨‍👧 👨‍👨‍👧‍👦 👨‍👨‍👦‍👦 👨‍👨‍👧‍👧 👩‍👩‍👦 👩‍👩‍👧 👩‍👩‍👧‍👦 👩‍👩‍👦‍👦 👩‍👩‍👧‍👧 👩‍❤️‍👨 👨‍❤️‍👨 👩‍❤️‍👩 👩‍❤️‍💋‍👨 👨‍❤️‍💋‍👨 👩‍❤️‍💋‍👩 "
    "🐶 🐱 🐭 🐹 🐰 🦊 🐻 🐼 🐨 🐯 🦁 🐮 🐷 🐽 🐸 🐵 🙈 🙉 🙊 🐒 🐔 🐧 🐦 🐤 🐣 🐥 🦆 🦅 🦉 🦇 🐺 🐗 🐴 🦄 🐝 🐛 🦋 🐌 🐞 🐜 🪲 🪳 🦟 🪰 🪱 🐢 🐍 🦎 🦖 🦕 🐙 🦑 🦐 🦞 🦀 🐡 🐠 🐟 🐬 🐳 🐋 🦈 🐊 🐅 🐆 🦓 🦍 🦧 🦣 🐘 🦛 🦏 🐪 🐫 🦒 🦘 🦬 🐃 🐂 🐄 🐎 🐖 🐏 🐑 🦙 🐐 🦌 🐕 🐩 🦮 🐈 🐓 🦃 🦚 🦜 🦢 🦩 🕊 🐇 🦝 🦨 🦡 🦫 🦦 🦥 🐁 🐀 🦔 🐾 🐉 🐲 🐈‍⬛ 🐕‍🦺 🐻‍❄️ 🐦‍🔥 🪿 🪽 🪼 🪻 🪸 🪷 🪴 🪳 🪲 🪱 🪰 🪮 🪏 🫎 🫍 🫆 🌵 🎄 🌲 🌳 🌴 🌱 🌿 ☘️ 🍀 🎍 🪴 🎋 🍃 🍂 🍁 🪺 🪹 🍄 🐚 🪨 "
    "🍏 🍎 🍐 🍊 🍋 🍌 🍉 🍇 🍓 🫐 🍈 🍒 🍑 🥭 🍍 🥥 🥝 🍅 🍆 🥑 🥦 🥬 🥒 🌶 🫑 🌽 🥕 🫒 🧄 🧅 🥔 🍠 🥐 🥯 🍞 🥖 🥨 🧀 🥚 🍳 🧈 🥞 🧇 🥓 🥩 🍗 🍖 🌭 🍔 🍟 🍕 🫓 🥪 🥙 🧆 🌮 🌯 🫔 🥗 🥘 🫕 🥫 🍝 🍜 🍲 🍛 🍣 🍱 🥟 🦪 🍤 🍙 🍚 🍘 🍥 🥠 🥮 🍢 🍡 🍧 🍨 🍦 🥧 🧁 🍰 🎂 🍮 🍭 🍬 🍫 🍿 🍩 🍪 🌰 🥜 🫘 🫛 🫚 🫜 🫝 🫞 🫟 🫙 🫗 ☕ 🫖 🍵 🧃 🥤 🧋 🍶 🍺 🍻 🥂 🍷 🥃 🍸 🍹 🧉 🍾 🧊 🥄 🍴 🍽 🥣 🥡 🥢 🧂 🍋‍🟩 🍄‍🟫 "
    "🌍 🌎 🌐 🗺 🧭 🏔 ⛰ 🌋 🗻 🏕 🏖 🏜 🏝 🏞 🏟 🏛 🏗 🧱 🪵 🛖 🏘 🏚 🏠 🏡 🏢 🏣 🏤 🏥 🏦 🏨 🏩 🏪 🏫 🏬 🏭 🏯 🏰 💒 🗼 🗽 ⛪ 🕌 🛕 🕍 ⛩ 🕋 ⛲ ⛺ 🌁 🌃 🏙 🌄 🌅 🌆 🌇 🌉 ♨️ 🎠 🛝 🎡 🎢 💈 🎪 🚂 🚃 🚄 🚅 🚆 🚇 🚈 🚉 🚊 🚝 🚞 🚋 🚌 🚍 🚐 🚑 🚒 🚓 🚔 🚕 🚖 🚗 🚘 🚙 🛻 🚚 🚛 🚜 🏎 🏍 🛵 🦽 🦼 🛺 🚲 🛴 🛹 🛼 🚏 ⛽ 🛢 🚨 🚥 🚦 🛑 🚧 ⚓ 🛟 ⛵ 🛶 🚤 🛳 ⛴ 🛥 🚢 ✈️ 🛩 🛫 🛬 🪂 💺 🚁 🚟 🚠 🚡 🚀 🛸 🛎 🧳 ⌛ ⏳ ⌚ ⏰ ⏱ ⏲ 🕰 🕛 🕐 🕑 🕒 🕓 🕔 🕕 🕖 🕗 🕘 🕙 🕚 🌑 🌒 🌓 🌔 🌕 🌖 🌗 🌘 🌙 🌚 🌛 🌜 🌡 ☀️ 🌝 🌞 🪐 ⭐ 🌟 🌠 🌌 ☁️ ⛅ ⛈ 🌤 🌥 🌦 🌧 🌨 🌩 🌪 🌫 🌬 🌀 🌈 🌂 ☂️ ☔ ⛱ ⚡ ❄️ ☃️ ⛄ ☄️ 🔥 💧 🫧 "
    "⚽ 🏀 🏈 ⚾ 🥎 🎾 🏐 🏉 🥏 🎱 🪀 🏓 🏸 🏒 🏑 🥍 🏏 🪃 🥅 ⛳ 🪁 🏹 🎣 🤿 🥊 🥋 🎽 🛷 ⛸ 🥌 🎿 🏋️ 🤼 🤸 ⛹️ 🤺 🤾 🧘 🏊 🤽 🚣 🧗 🚵 🚴 🏆 🥇 🥈 🥉 🏅 🎖 🏵 🎗 🎫 🎟 🎭 🩰 🎨 🎬 🎤 🎧 🎼 🎹 🥁 🪘 🎷 🎺 🎸 🪕 🎻 🎲 🧩 ♟ 🎯 🎮 🎰 🎳 🪩 🪭 🪇 🪈 🪉 "
    "📱 📲 💻 ⌨️ 🖥 🖨 🖱 🖲 🕹 🗜 💽 💾 💿 📀 📼 📷 📸 📹 🎥 📽 🎞 📞 ☎️ 📟 📠 📺 📻 🎙 🎚 🎛 📡 🔋 🪫 🔌 💡 🔦 🕯 🪔 🧯 💸 💵 💴 💶 💷 🪙 💰 💳 🧾 💎 ⚖️ 🪜 🔧 🔨 ⚒ 🛠 ⛏ 🪓 🪚 🔩 ⚙️ 🪤 🧲 🔫 💣 🧨 🔪 🗡 ⚔️ 🛡 🚬 ⚰️ 🪦 ⚱️ 🏺 🔮 📿 🧿 🪬 🪪 ⚗️ 🔭 🔬 🕳 🩹 🩺 🩻 🩼 💊 💉 🧬 🦠 🧫 🧪 🧹 🪠 🧺 🧻 🚽 🚰 🚿 🛁 🛀 🧼 🪥 🪒 🧽 🪣 🧴 🔑 🗝 🚪 🪑 🛋 🛏 🛌 🧸 🪆 🖼 🪞 🪟 🛍 🛒 🎁 🎈 🎏 🎀 🪄 🪅 🎉 🎊 🧧 ✉️ 📩 📨 📧 💌 📥 📤 📦 🏷 🪧 📪 📫 📬 📭 📮 📯 📜 📃 📄 📑 📊 📈 📉 🗒 🗓 📆 📅 🗑 📇 🔒 🔓 🔏 🔐 🔍 🔎 📋 📌 📍 📎 🖇 ✂️ 🗂 🗃 🗄 🗳 🗞 📰 📓 📒 📕 📗 📘 📙 📚 📖 🔗 ⛓️ ⛓️‍💥 🖊 🖋 ✒️ 📝 🖍 🖌 📐 📏 "
    "🧡 ❤️ 💛 💚 💙 💜 🖤 🤍 🤎 🩷 🩵 🩶 💔 ❤️‍🔥 ❤️‍🩹 ❣️ 💕 💞 💓 💗 💖 💘 💝 💟 ☮️ ✝️ ☪️ 🕉 ☸️ ✡️ 🔯 🕎 ☯️ ☦️ 🛐 ⛎ ♈ ♉ ♊ ♋ ♌ ♍ ♎ ♏ ♐ ♑ ♒ ♓ 🆔 ⚛️ 🉑 ☢️ ☣️ 📴 📳 🈶 🈚 🈸 🈺 🈷️ ✴️ 🆚 💮 🉐 ㊙️ ㊗️ 🈴 🈵 🈹 🈲 🅰️ 🅱️ 🆎 🅾️ 🆑 🆘 ❌ ⭕ 🛑 ⛔ 📛 🚫 💯 💢 ♨️ 🚷 🚯 🚳 🚱 🔞 📵 🚭 ❗ ❕ ❓ ❔ ‼️ ⁉️ 🔱 ⚜️ 〽️ ⚠️ 🚸 🔰 ♻️ 🈯 💹 ❇️ ✳️ ✔️ ☑️ ✖️ ➕ ➖ ➗ ♾️ 💱 💲 ©️ ®️ ™️ #️⃣ *️⃣ 0️⃣ 1️⃣ 2️⃣ 3️⃣ 4️⃣ 5️⃣ 6️⃣ 7️⃣ 8️⃣ 9️⃣ 🔟 🔠 🔡 🔢 🔣 🔤 ⏩ ⏪ ⏫ ⏬ ◀️ ▶️ 🔼 🔽 ➡️ ⬅️ ⬆️ ⬇️ ↗️ ↘️ ↙️ ↖️ ↕️ ↔️ ↪️ ↩️ ⤴️ ⤵️ 🔄 🔃 🔀 🔁 🔂 🔙 🔚 🔛 🔜 🔝 ⏯️ ⏭️ ⏮️ ⏹️ ⏺️ ⏏️ 🎦 🔆 🔅 📶 🛜 ⚕️ 🚮 🟥 🟧 🟨 🟩 🟦 🟪 🟫 ⬛ ⬜ ◼️ ◻️ ▪︎ ▫︎ ◾ ◽ 🔶 🔷 🔸 🔹 🔺 🔻 💠 🔘 🔳 🔲 ♠️ ♥️ ♦️ ♣️ 🃏 🀄 🎴 🔈 🔇 📢 📣 🔔 🔕 🎵 🎶 "
    "🏳️ 🏴 🏴‍☠️ 🏁 🚩 🏳️‍🌈 🏳️‍⚧️ 🇺🇳 🇦🇨 🇦🇩 🇦🇪 🇦🇫 🇦🇬 🇦🇮 🇦🇱 🇦🇲 🇦🇴 🇦🇶 🇦🇷 🇦🇸 🇦🇹 🇦🇺 🇦🇼 🇦🇽 🇦🇿 🇧🇦 🇧🇧 🇧🇩 🇧🇪 🇧🇫 🇧🇬 🇧🇭 🇧🇮 🇧🇯 🇧🇱 🇧🇲 🇧🇳 🇧🇴 🇧🇶 🇧🇷 🇧🇸 🇧🇹 🇧🇻 🇧🇼 🇧🇾 🇧🇿 🇨🇦 🇨🇨 🇨🇩 🇨🇫 🇨🇬 🇨🇭 🇨🇮 🇨🇰 🇨🇱 🇨🇲 🇨🇳 🇨🇴 🇨🇵 🇨🇷 🇨🇺 🇨🇻 🇨🇼 🇨🇽 🇨🇾 🇨🇿 🇩🇪 🇩🇬 🇩🇯 🇩🇰 🇩🇲 🇩🇴 🇩🇿 🇪🇦 🇪🇨 🇪🇪 🇪🇬 🇪🇭 🇪🇷 🇪🇸 🇪🇹 🇪🇺 🇫🇮 🇫🇯 🇫🇰 🇫🇲 🇫🇴 🇫🇷 🇬🇦 🇬🇧 🇬🇩 🇬🇪 🇬🇫 🇬🇬 🇬🇭 🇬🇮 🇬🇱 🇬🇲 🇬🇳 🇬🇵 🇬🇶 🇬🇷 🇬🇸 🇬🇹 🇬🇺 🇬🇼 🇬🇾 🇭🇰 🇭🇲 🇭🇳 🇭🇷 🇭🇹 🇭🇺 🇮🇨 🇮🇩 🇮🇪 🇮🇱 🇮🇲 🇮🇳 🇮🇴 🇮🇶 🇮🇷 🇮🇸 🇮🇹 🇯🇪 🇯🇲 🇯🇴 🇯🇵 🇰🇪 🇰🇬 🇰🇭 🇰🇮 🇰🇲 🇰🇳 🇰🇵 🇰🇷 🇰🇼 🇰🇾 🇰🇿 🇱🇦 🇱🇧 🇱🇨 🇱🇮 🇱🇰 🇱🇷 🇱🇸 🇱🇹 🇱🇺 🇱🇻 🇱🇾 🇲🇦 🇲🇨 🇲🇩 🇲🇪 🇲🇫 🇲🇬 🇲🇭 🇲🇰 🇲🇱 🇲🇲 🇲🇳 🇲🇴 🇲🇵 🇲🇶 🇲🇷 🇲🇸 🇲🇹 🇲🇺 🇲🇻 🇲🇼 🇲🇽 🇲🇾 🇲🇿 🇳🇦 🇳🇨 🇳🇪 🇳🇫 🇳🇬 🇳🇮 🇳🇱 🇳🇴 🇳🇵 🇳🇷 🇳🇺 🇳🇿 🇴🇲 🇵🇦 🇵🇪 🇵🇫 🇵🇬 🇵🇭 🇵🇰 🇵🇱 🇵🇲 🇵🇳 🇵🇷 🇵🇸 🇵🇹 🇵🇼 🇵🇾 🇶🇦 🇷🇪 🇷🇴 🇷🇸 🇷🇺 🇷🇼 🇸🇦 🇸🇧 🇸🇨 🇸🇩 🇸🇪 🇸🇬 🇸🇭 🇸🇮 🇸🇯 🇸🇰 🇸🇱 🇸🇲 🇸🇳 🇸🇴 🇸🇷 🇸🇸 🇸🇹 🇸🇻 🇸🇽 🇸🇾 🇸🇿 🇹🇦 🇹🇨 🇹🇩 🇹🇫 🇹🇬 🇹🇭 🇹🇯 🇹🇰 🇹🇱 🇹🇲 🇹🇳 🇹🇴 🇹🇷 🇹🇹 🇹🇻 🇹🇼 🇹🇿 🇺🇦 🇺🇬 🇺🇲 🇺🇳 🇺🇸 🇺🇾 🇺🇿 🇻🇦 🇻🇨 🇻🇪 🇻🇬 🇻🇮 🇻🇳 🇻🇺 🇼🇫 🇼🇸 🇽🇰 🇾🇪 🇾🇹 🇿🇦 🇿🇲 🇿🇼"
)

NC_EXTRA_SETS = {
    "nc64": ["🌉", "♨️", "🎠", "🎡", "🎢", "💈", "🎪", "🚂", "🚃", "🚄", "🚅", "🚆"],
    "nc65": ["🚇", "🚈", "🚉", "🚊", "🚝", "🚞", "🚋", "🚌", "🚍", "🚎", "🚐", "🚑"],
    "nc66": ["🚒", "🚓", "🚔", "🚕", "🚖", "🚗", "🚘", "🚙", "🛻", "🚚", "🚛", "🚜"],
    "nc67": ["🏎️", "🏍️", "🛵", "🛺", "🚲", "🛴", "🚏", "🛣️", "🛤️", "🛢️", "⛽", "🚨"],
    "nc68": ["🚥", "🚦", "🛑", "🚧", "⚓", "⛵", "🛶", "🚤", "🛳️", "⛴️", "🛥️", "🚢"],
    "nc69": ["✈️", "🛩️", "🛫", "🛬", "🪂", "💺", "🚁", "🚟", "🚠", "🚡", "🛰️", "🚀"],
    "nc70": ["🛸", "🪐", "🌠", "🌌", "⛱️", "🧨", "🎆", "🎇", "🎑", "✨", "🎈", "🎉"],
    "nc71": ["🎊", "🎋", "🎍", "🎎", "🎏", "🎐", "🎀", "🎁", "🤿", "🪀", "🪁", "🧿"],
    "nc72": ["🎫", "🎟️", "🎖️", "🏆", "🏅", "🥇", "🥈", "🥉", "⚽", "⚾", "🥎", "🏀"],
    "nc73": ["🏐", "🏈", "🏉", "🎾", "🥏", "🎳", "🏏", "🏑", "🏒", "🥍", "🏓", "🏸"],
    "nc74": ["🥊", "🥋", "🥅", "⛳", "⛸️", "🎣", "🤿", "🎽", "🎿", "🛷", "🥌", "🎯"],
    "nc75": ["🪀", "🪃", "🥏", "🎱", "🔮", "🧿", "🪄", "🎮", "🎰", "🎲", "🧩", "🧸"],
    "nc76": ["🪅", "🪆", "♠️", "♥️", "♦️", "♣️", "♟️", "🃏", "🀄", "🎴", "🎭", "🖼️"],
    "nc77": ["🎨", "🧵", "🪡", "🧶", "🪢", "👓", "🕶️", "🥽", "🥼", "🦺", "👔", "👕"],
    "nc78": ["👖", "🧣", "🧤", "🧥", "🧦", "👗", "👘", "🥻", "🩱", "🩲", "🩳", "👙"],
    "nc79": ["👚", "👛", "👜", "👝", "🎒", "🩴", "👞", "👟", "🥾", "🥿", "👠", "👡"],
    "nc80": ["🩰", "👢", "👑", "👒", "🎩", "🎓", "🧢", "🪖", "⛑️", "💄", "💍", "💼"],
    "nc81": ["📱", "📲", "☎️", "📞", "📟", "📠", "🔋", "🔌", "💻", "🖥️", "🖨️", "⌨️"],
    "nc82": ["🖱️", "🖲️", "💽", "💾", "💿", "📀", "🧮", "🎥", "📽️", "🎬", "📺", "📷"],
    "nc83": ["📸", "📹", "📼", "🔍", "🔎", "🕯️", "💡", "🔦", "🏮", "🪔", "📔", "📕"],
    "nc84": ["📖", "🗂️", "📂", "📅", "📆", "🗒️", "📊", "📈", "📉", "🗃️", "🗄️", "🗑️"],
    "nc85": ["🔒", "🔓", "🔏", "🔐", "🔑", "🗝️", "🔨", "🪓", "⛏️", "⚒️", "🛠️", "🗡️"],
    "nc86": ["⚔️", "🔫", "🏹", "🛡️", "🔧", "🔩", "⚙️", "🗜️", "⚖️", "🦯", "🔗", "⛓️"],
    "nc87": ["🧰", "🧲", "⚗️", "🧪", "🧫", "🧬", "🔬", "🔭", "📡", "💉", "🩸", "💊"],
    "nc88": ["🩹", "🩺", "🚪", "🛏️", "🛋️", "🪑", "🚽", "🚿", "🛁", "🧴", "🧷", "🧹"],
    "nc89": ["🧺", "🧻", "🪣", "🧼", "🪥", "🧽", "🧯", "🛒", "🚬", "⚰️", "🪦", "⚱️"],
    "nc90": ["🏧", "🚮", "🚰", "♿", "🚹", "🚺", "🚻", "🚼", "🚾", "🛂", "🛃", "🛄"],
    "nc91": ["🛅", "⚠️", "🚸", "⛔", "🚫", "🚳", "🚭", "🚯", "🚱", "🚷", "📵", "🔞"],
    "nc92": ["☢️", "☣️", "⬆️", "↗️", "➡️", "↘️", "⬇️", "↙️", "⬅️", "↖️", "↕️", "↔️"],
    "nc93": ["↩️", "↪️", "⤴️", "⤵️", "🔃", "🔄", "🔙", "🔚", "🔛", "🔜", "🔝", "🛐"],
    "nc94": ["⚛️", "🕉️", "✡️", "☸️", "☪️", "✝️", "☦️", "☮️", "🕎", "🔯", "♈", "♉"],
    "nc95": ["♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓", "⛎", "🔀"],
    "nc96": ["🔁", "🔂", "▶️", "⏩", "⏭️", "⏯️", "◀️", "⏪", "⏮️", "🔼", "⏫", "🔽"],
    "nc97": ["⏬", "⏸️", "⏹️", "⏺️", "⏏️", "🎦", "🔅", "🔆", "📶", "📳", "📴", "♀️"],
    "nc98": ["♂️", "⚧️", "✖️", "➕", "➖", "➗", "♾️", "‼️", "⁉️", "❓", "❔", "❕"],
    "nc99": ["❗", "〰️", "💱", "💲", "⚕️", "♻️", "⚜️", "🔱", "📛", "🔰", "⭕", "🟠"],
    "nc100": ["🟡", "🟢", "🔵", "🟣", "🟤", "⚫", "⚪", "🟥", "🟧", "🟨", "🟩", "🟦"],
}

_EXTRA_POOL = list(dict.fromkeys([e.strip() for e in EXTRA_EMOJIS_RAW.split() if e.strip()] + USER_EXTRA_EMOJIS))

SETS = {
    "f1": ["🤡", "🥸", "😶‍🌫️", "🫠", "🥴", "🤑", "😈", "👿", "😵‍💫", "🤧", "🥲", "😬", "🫡", "🧑‍💻", "🧐"],
    "f2": ["🎋", "🎍", "🪴", "🎑", "🌾", "🍀", "🌴", "🪦", "🌵", "🎄", "🍄", "🍃", "🌿", "🍁"],
    "f3": ["🍕", "🍔", "🌮", "🍜", "🍣", "🍩", "🧁", "🍰", "🧋", "🥞", "🫔", "🥙", "🧆", "🥗", "🫕"],
    "f4": ["🏗️", "🏚️", "🏠", "🏡", "🏢", "🏣", "🏤", "🏥", "🏦", "🏧", "🏨", "🏩", "🏪", "🏫", "🏬"],
    "f5": ["⚽", "🏀", "🏈", "⚾", "🎾", "🏐", "🥏", "🎱", "🏑", "🏒", "🥍", "🏸", "🥊", "🪃"],
    "f6": ["🎸", "🎹", "🎺", "🎻", "🥁", "🪕", "🎷", "🪗", "🎙️", "🎚️", "🎛️", "📻", "🪘", "🪈", "🎼"],
    "f7": ["🚂", "🛳️", "🏎️", "🚁", "🛻", "🚡", "🛶", "🚤", "🚠", "🛺", "🚜", "🏍️", "🛵", "🚲", "🛴"],
    "nc1": list(dict.fromkeys(["😀", "😃", "😄", "😁", "😆", "😅", "😂", "🤣", "😊", "😇", "🙂", "🙃", *_EXTRA_POOL])),
    **NC_EXTRA_SETS,
}
ALL_EMOJIS = list(dict.fromkeys([e for arr in SETS.values() for e in arr] + _EXTRA_POOL))

FONT_MAPS = {
    "double": str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
        "𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ𝕒𝕓𝕔𝕕𝕖𝕗𝕘𝕙𝕚𝕛𝕜𝕝𝕞𝕟𝕠𝕡𝕢𝕣𝕤𝕥𝕦𝕧𝕨𝕩𝕪𝕫𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡",
    ),
    "mono": str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
        "𝙰𝙱𝙲𝙳𝙴𝙵𝙶𝙷𝙸𝙹𝙺𝙻𝙼𝙽𝙾𝙿𝚀𝚁𝚂𝚃𝚄𝚅𝚆𝚇𝚈𝚉𝚊𝚋𝚌𝚍𝚎𝚏𝚐𝚑𝚒𝚓𝚔𝚕𝚖𝚗𝚘𝚙𝚚𝚛𝚜𝚝𝚞𝚟𝚠𝚡𝚢𝚣𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿",
    ),
    "script": str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
        "𝒜𝐵𝒞𝒟𝐸𝐹𝒢𝐻𝐼𝒥𝒦𝐿𝑀𝒩𝒪𝒫𝒬𝑅𝒮𝒯𝒰𝒱𝒲𝒳𝒴𝒵𝒶𝒷𝒸𝒹𝑒𝒻𝑔𝒽𝒾𝒿𝓀𝓁𝓂𝓃𝑜𝓅𝓆𝓇𝓈𝓉𝓊𝓋𝓌𝓍𝓎𝓏",
    ),
    "square": str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
        "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ０１２３４５６７８９",
    ),
    "dark": str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
        "𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘁𝘂𝘃𝘄𝘅𝘆𝘇𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵",
    ),
    "style": str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
        "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ",
    ),
}

def apply_font(text: str, font_name: str) -> str:
    key = (font_name or "").lower().strip()
    table = FONT_MAPS.get(key)
    return text.translate(table) if table else text

def format_font_check(pfx: str, sample: str = "LIONX") -> str:
    return (
        f"🎨 𝐀𝐕𝐀𝐈𝐋𝐀𝐁𝐋𝐄 𝐅𝐎𝐍𝐓𝐒 (Name Change Check)\n"
        f"• double → {apply_font(sample, 'double')}\n"
        f"• mono   → {apply_font(sample, 'mono')}\n"
        f"• script → {apply_font(sample, 'script')}\n"
        f"• square → {apply_font(sample, 'square')}\n"
        f"• dark   → {apply_font(sample, 'dark')}\n"
        f"• style  → {apply_font(sample, 'style')}\n\n"
        f"Usage: {pfx}tne <font> nc1 <text> <ms>\n"
        f"Example: {pfx}tne mono nc1 {sample} 1500"
    )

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
state_data = load_json(
    STATE_FILE,
    {"enabled": True, "auto_reply": "", "burn": False, "private": False, "pic": "", "desc": ""},
)

BOT_ENABLED = bool(state_data.get("enabled", True))
AUTO_REPLY_TEXT = str(state_data.get("auto_reply", ""))
BURN_MODE = bool(state_data.get("burn", False))
PRIVATE_MODE = bool(state_data.get("private", False))
SAVED_PIC = str(state_data.get("pic", ""))
SAVED_DESC = str(state_data.get("desc", ""))

START_TIME = time.monotonic()
last_ping_2m = None
last_ping_3m = None
last_ping_5m = None
auto_react_chats: set[str] = set()
tasks: dict[str, asyncio.Task] = {}
target_map: dict[str, set[str]] = {}
reply_all_map: dict[str, str] = {}
fleet_bots: list[dict] = []
emoji_cursor = 0
USER_SELF_ID: int | None = None
USER_CLIENT: TelegramClient | None = None
MAIN_BOT_ONLINE = False
MAIN_BOT_USERNAME = ""

def progress_bar(done: int, total: int, width: int = 10) -> str:
    if total <= 0:
        return f"[{'█' * width}] 100%"
    ratio = max(0.0, min(1.0, done / total))
    filled = int(round(ratio * width))
    return f"[{'█' * filled}{'░' * (width - filled)}] {int(ratio * 100)}%"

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

def paired_bots_list() -> list[str]:
    names = []
    if MAIN_BOT_ONLINE and MAIN_BOT_USERNAME:
        names.append(f"@{MAIN_BOT_USERNAME} (MAIN)")
    for b in fleet_bots:
        uname = b.get("username") or str(b.get("id") or "BOT")
        names.append(f"@{uname}" if not str(uname).startswith("@") else str(uname))
    return names

def format_menu(mode_label: str = "HYBRID") -> str:
    up = int(time.monotonic() - START_TIME)
    bots = paired_bots_list()
    bot_count = len(bots)
    p = prefix
    react_state = "All-NC Cycle" if auto_react_chats else "Idle"
    return (
        f"🐧 ⚡ 𝐋𝐈𝐍𝐔𝐗 𝐌𝐀𝐒𝐓𝐄𝐑 𝐌𝐄𝐍𝐔 ⚡ 🐧\n"
        f"┣━ 🎛️ Prefix: {p}   🤖 Bots: {bot_count}   ⚙️ Tasks: {len(tasks)}\n"
        f"┗━ 📡 Ping: 2m/3m/5m  🎭 React: {react_state} ({mode_label} • {up}s)\n"
        f"• {prefix}pre <pfx> | {prefix}admin | {prefix}ownerid <id> (reply) | {prefix}owners | {prefix}delowner <id> | {prefix}wipe | {prefix}globalstop\n"
        f"════════════════════════════════════\n\n"
        f"👑 𝟎𝟏. 𝐀𝐂𝐂𝐄𝐒𝐒 & 𝐅𝐋𝐄𝐄𝐓\n"
        f"▫️ @  ▫️ {p}admin  ▫️ {p}unadmin  ▫️ {p}sub  ▫️ {p}unsub\n"
        f"▫️ {p}addbot <tok>  ▫️ {p}bots  ▫️ {p}invitegc <gc|link> @u1 @u2...\n"
        f"▫️ {p}pre <pfx>  ▫️ {p}on  ▫️ {p}off  ▫️ global <cmd>\n\n"
        f"📊 𝟎𝟐. 𝐌𝐎𝐍𝐈𝐓𝐎𝐑 & 𝐒𝐘𝐒𝐓𝐄𝐌\n"
        f"▫️ {p}ping  ▫️ {p}status  ▫️ {p}sping  ▫️ {p}sys\n"
        f"▫️ {p}runtime  ▫️ {p}restart\n\n"
        f"🏷️ 𝟎𝟑. 𝐍𝐀𝐌𝐄 𝐀𝐑𝐒𝐄𝐍𝐀𝐋, 𝐅𝐎𝐍𝐓𝐒 & 𝐂𝐘𝐂𝐋𝐄𝐒\n"
        f"▫️ {p}fonts / {p}fontcheck [txt]  ▫️ {p}nc1 <txt>  ▫️ {p}nc64..{p}nc100 <txt>  ▫️ {p}unc\n"
        f"▫️ {p}f1..{p}f7 <txt>  ▫️ {p}fstop  ▫️ {p}allnc <txt>  ▫️ {p}stopallnc\n"
        f"▫️ {p}name <txt>  ▫️ {p}stopname  ▫️ {p}speed <f1-f7> <ms>\n"
        f"▫️ {p}nc <txt>  ▫️ {p}stopnc  ▫️ {p}conemo <txt>  ▫️ {p}ncemo <txt>\n"
        f"▫️ {p}tne <font> nc1 <txt> <ms>  ▫️ {p}untne\n\n"
        f"💣 𝟎𝟒. 𝐒𝐏𝐀𝐌 & 𝐃𝐓𝐗\n"
        f"▫️ {p}spam <txt|target> [ms]  ▫️ {p}stopspam\n"
        f"▫️ {p}spamfast [ms] <txt>  ▫️ {p}stopspamfast\n"
        f"▫️ {p}spamx @user  ▫️ {p}stopspamx\n"
        f"▫️ {p}dtx <txt> [ms]  ▫️ {p}stopdtx\n"
        f"▫️ {p}txt <txt> <ms>  ▫️ {p}stoptxt\n\n"
        f"🎯 𝟎𝟓. 𝐇𝐔𝐍𝐓, 𝐒𝐋𝐈𝐃𝐄 & 𝐀𝐔𝐓𝐎-𝐑𝐄𝐀𝐂𝐓\n"
        f"▫️ {p}target @user  ▫️ {p}stoptarget\n"
        f"▫️ {p}slide <txt> <ms>  ▫️ {p}s <txt> <ms>  ▫️ {p}stopslide\n"
        f"▫️ {p}replyall <txt>  ▫️ {p}stopreplyall\n"
        f"▫️ {p}autoreply <txt>  ▫️ {p}swipe <txt>  ▫️ {p}stopswipe\n"
        f"▫️ {p}auto  ▫️ {p}auto off\n\n"
        f"🛡️ 𝟎𝟔. 𝐆𝐑𝐎𝐔𝐏, 𝐆𝐔𝐀𝐑𝐃 & 𝐏𝐎𝐋𝐋\n"
        f"▫️ {p}fdesc  ▫️ {p}stopfdesc  ▫️ {p}desc  ▫️ {p}stopdesc\n"
        f"▫️ {p}gcpfp  ▫️ {p}stoppfp  ▫️ {p}tagall  ▫️ {p}kickall  ▫️ {p}leave\n"
        f"▫️ {p}dm <num> <txt>  ▫️ {p}poll  ▫️ {p}mpoll  ▫️ {p}pollatk  ▫️ {p}stoppoll\n"
        f"▫️ {p}lock  ▫️ {p}unlock  ▫️ {p}lockall  ▫️ {p}unlockall\n"
        f"▫️ {p}burn  ▫️ {p}unburn  ▫️ {p}ub  ▫️ {p}private  ▫️ {p}public\n"
        f"▫️ {p}del  ▫️ {p}delall  ▫️ {p}pin\n\n"
        f"🎬 𝟎𝟕. 𝐌𝐄𝐃𝐈𝐀 & 𝐊𝐈𝐋𝐋\n"
        f"▫️ {p}tts  ▫️ {p}ttsatk  ▫️ {p}unttsatk\n"
        f"▫️ {p}pic  ▫️ {p}unpic  ▫️ {p}stspm  ▫️ {p}stopst\n"
        f"▫️ {p}playsong <name>\n"
        f"▫️ {p}wipe  ▫️ {p}killall  ▫️ {p}globalstop"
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
        self.session = ClientSession(timeout=ClientTimeout(total=90))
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
        body = {"chat_id": chat_id, "text": text[:4096]}
        if reply_to:
            body["reply_to_message_id"] = reply_to
        return await self.call("sendMessage", body)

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
        await send_fn(f"👑 Owner granted: {uid} {progress_bar(1, 1)}", msg_id)
        return

    if cmd == "on" and is_owner_only(uid):
        BOT_ENABLED = True
        persist_state()
        await send_fn(f"✅ Bot enabled {progress_bar(1, 1)}", msg_id)
        return
    if cmd == "off" and is_owner_only(uid):
        BOT_ENABLED = False
        persist_state()
        await send_fn(f"🛑 Bot paused {progress_bar(1, 1)}", msg_id)
        return

    if not BOT_ENABLED and cmd not in ("on", "status", "ping"):
        return
    if not is_authorized(uid):
        return

    if cmd in ("menu", "help", "start", "linux"):
        await send_fn(format_menu(mode_label), msg_id)
    elif cmd in ("fonts", "fontlist", "fontcheck", "font"):
        await send_fn(format_font_check(prefix, rest or "LIONX"), msg_id)
    elif cmd in ("@", "fleet"):
        bots = paired_bots_list()
        body = "\n".join(f"• {b}" for b in bots) if bots else "• Koi bot paired nahi hai"
        await send_fn(f"🤖 𝐏𝐀𝐈𝐑𝐄𝐃 𝐁𝐎𝐓𝐒 ({len(bots)}) {progress_bar(1, 1)}\n{body}", msg_id)
    elif cmd == "ping":
        t0 = time.monotonic()
        sent = await send_fn(f"⚡ Measuring {progress_bar(1, 2)}...", msg_id)
        rtt = int((time.monotonic() - t0) * 1000)
        if edit_fn and sent:
            await edit_fn(sent, f"⚡ PING: {rtt}ms | Tasks: {len(tasks)} {progress_bar(2, 2)}")
                elif cmd == "ownerid":
        target_id = None
        if args and args[0].isdigit():
            target_id = args[0]
        elif reply and reply.get("from") and reply["from"].get("id") is not None:
            target_id = str(reply["from"]["id"])
        if not target_id:
            await engine.send(chat_id, f"⚠️ Usage: {prefix}ownerid <user_id> (ya reply karke)", msg_id)
            return
        owners.add(target_id)
        save_json(USERS_FILE, {"owners": sorted(owners)})
        await engine.send(chat_id, f"🔗 Owner paired: {target_id}\nTotal owners: {len(owners)}", msg_id)
    elif cmd == "owners":
        owner_list = ", ".join(sorted(owners)) if owners else "none"
        await engine.send(chat_id, f"👑 Paired Owners ({len(owners)}): {owner_list}", msg_id)
    elif cmd == "delowner":
        target_id = None
        if args and args[0].isdigit():
            target_id = args[0]
        elif reply and reply.get("from") and reply["from"].get("id") is not None:
            target_id = str(reply["from"]["id"])
        if not target_id:
            await engine.send(chat_id, f"⚠️ Usage: {prefix}delowner <user_id> (ya reply karke)", msg_id)
            return
        if target_id == DEFAULT_OWNER_ID:
            await engine.send(chat_id, f"⚠️ Primary OWNER_ID ({DEFAULT_OWNER_ID}) remove nahi ho sakta.", msg_id)
            return
        owners.discard(target_id)
        save_json(USERS_FILE, {"owners": sorted(owners)})
        await engine.send(chat_id, f"🗑️ Owner removed: {target_id}", msg_id)
        elif cmd == "ownerid":
            target_id = None
            if args and args[0].isdigit():
                target_id = args[0]
            elif msg.is_reply:
                rep = await msg.get_reply_message()
                if rep and rep.sender_id is not None:
                    target_id = str(rep.sender_id)
            if not target_id:
                await safe_send(chat_id, f"⚠️ Usage: {prefix}ownerid <user_id> (ya reply karke)", reply_to=msg.id)
                return
            owners.add(target_id)
            save_json(USERS_FILE, {"owners": sorted(owners)})
            await safe_send(chat_id, f"🔗 Owner paired: {target_id}\nTotal owners: {len(owners)}", reply_to=msg.id)
        elif cmd == "owners":
            owner_list = ", ".join(sorted(owners)) if owners else "none"
            await safe_send(chat_id, f"👑 Paired Owners ({len(owners)}): {owner_list}", reply_to=msg.id)
        elif cmd == "delowner":
            target_id = None
            if args and args[0].isdigit():
                target_id = args[0]
            elif msg.is_reply:
                rep = await msg.get_reply_message()
                if rep and rep.sender_id is not None:
                    target_id = str(rep.sender_id)
            if not target_id:
                await safe_send(chat_id, f"⚠️ Usage: {prefix}delowner <user_id> (ya reply karke)", reply_to=msg.id)
                return
            if target_id == DEFAULT_OWNER_ID:
                await safe_send(chat_id, f"⚠️ Primary OWNER_ID ({DEFAULT_OWNER_ID}) remove nahi ho sakta.", reply_to=msg.id)
                return
            owners.discard(target_id)
            save_json(USERS_FILE, {"owners": sorted(owners)})
            await safe_send(chat_id, f"🗑️ Owner removed: {target_id}", reply_to=msg.id)

    elif cmd in ("status", "sping"):
        up = int(time.monotonic() - START_TIME)
        await send_fn(
            f"🖥️ URL: {SELF_URL}\nUp: {up}s\n2m: {last_ping_2m}\n3m: {last_ping_3m}\n5m: {last_ping_5m}",
            msg_id,
        )
    elif cmd == "pre" and args and is_owner_only(uid):
        prefix = args[0]
        save_json(PREFIX_FILE, {"prefix": prefix})
        await send_fn(f"✅ Prefix: {prefix} {progress_bar(1, 1)}", msg_id)
    elif cmd in SETS and rest and set_title_fn:
        emojis = SETS[cmd]
        async def nc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:{cmd}", nc_loop())
        await send_fn(f"⚡ {cmd.upper()} ON ({len(emojis)} emojis) {progress_bar(1, 1)}", msg_id)
    elif cmd == "allnc" and rest and set_title_fn:
        async def allnc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:allnc", allnc_loop())
        await send_fn(f"⚡ ALLNC ON ({len(ALL_EMOJIS)} emojis) {progress_bar(1, 1)}", msg_id)
    elif cmd in ("stopnc", "unc", "fstop"):
        stop_chat_tasks(chat_id)
        await send_fn(f"🛑 STOPPED {progress_bar(1, 1)}", msg_id)
    elif cmd == "tne" and len(args) >= 3 and set_title_fn:
        font_tag = args[0].lower()
        if font_tag not in FONT_MAPS:
            await send_fn(format_font_check(prefix, " ".join(args[1:]) or "LIONX"), msg_id)
            return
        delay = max(int(args[-1]) / 1000.0, 0.6) if args[-1].isdigit() else 1.5
        txt = " ".join(args[1:-1]) if args[-1].isdigit() else " ".join(args[1:])
        styled_txt = apply_font(txt, font_tag)
        pool = SETS["nc1"] or ALL_EMOJIS
        async def tne_loop():
            i = 0
            while True:
                await set_title_fn(f"{styled_txt} {pool[i % len(pool)]}")
                i += 1
                await asyncio.sleep(delay)
        spawn_loop(f"{chat_id}:tne", tne_loop())
        await send_fn(f"⚡ TNE ({font_tag}) ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "auto":
        if args and args[0].lower() in ("off", "stop"):
            auto_react_chats.discard(chat_key)
            await send_fn(f"🛑 Auto-React OFF {progress_bar(1, 1)}", msg_id)
        else:
            auto_react_chats.add(chat_key)
            await send_fn(f"⚡ Auto-React ON ({len(ALL_EMOJIS)} emojis) {progress_bar(1, 1)}", msg_id)
    elif cmd == "globalstop":
        total = max(len(tasks), 1)
        for t in tasks.values():
            if not t.done():
                t.cancel()
        tasks.clear()
        target_map.clear()
        reply_all_map.clear()
        auto_react_chats.clear()
        await send_fn(f"☢️ Global stop {progress_bar(total, total)}", msg_id)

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

    if not text:
        return

    if not (text.startswith(prefix) or text.startswith("/") or text.startswith(".")):
        if chat_key in auto_react_chats:
            asyncio.create_task(engine.react(chat_id, msg_id, next_emoji()))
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

    await execute_command(
        cmd, args, rest, chat_id, uid, msg_id, reply_msg_id, reply_uid, msg["chat"]["type"],
        send_fn, edit_fn, set_title_fn, set_desc_fn, None, None, None, None,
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

# ==================== HTTP & RENDER AUTO-PING ====================
async def start_http_server():
    app = web.Application()
    async def health(_):
        return web.json_response({
            "ok": True,
            "url": SELF_URL,
            "uptime_sec": int(time.monotonic() - START_TIME),
            "last_ping_2m": last_ping_2m,
            "last_ping_3m": last_ping_3m,
            "last_ping_5m": last_ping_5m,
        })
    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(f"[HTTP] Listening on 0.0.0.0:{PORT} | Ping URL: {SELF_URL}")

async def ping_worker(label: str, interval_sec: int, setter):
    target_url = f"{SELF_URL}/health"
    async with ClientSession(timeout=ClientTimeout(total=12)) as s:
        while True:
            t0 = time.monotonic()
            try:
                async with s.get(target_url) as r:
                    info = {"ok": r.status == 200, "status": r.status, "ms": int((time.monotonic() - t0) * 1000)}
            except Exception as e:
                info = {"ok": False, "err": str(e)}
            setter(info)
            print(f"[{label}] {info}")
            await asyncio.sleep(interval_sec)

def set_2m(v):
    global last_ping_2m
    last_ping_2m = v

def set_3m(v):
    global last_ping_3m
    last_ping_3m = v

def set_5m(v):
    global last_ping_5m
    last_ping_5m = v

async def main():
    global MAIN_BOT_ONLINE, MAIN_BOT_USERNAME
    await start_http_server()
    asyncio.create_task(ping_worker("RENDER-PING-2M", 120, set_2m))
    asyncio.create_task(ping_worker("PING-3M", 180, set_3m))
    asyncio.create_task(ping_worker("PING-5M", 300, set_5m))

    runners = []
    if DEFAULT_BOT_TOKEN and DEFAULT_BOT_TOKEN != "0000" and ":" in DEFAULT_BOT_TOKEN:
        engine = TgBotEngine(DEFAULT_BOT_TOKEN)
        if await engine.start():
            MAIN_BOT_ONLINE = True
            MAIN_BOT_USERNAME = engine.username
            runners.append(asyncio.create_task(poll_updates(engine)))
    else:
        print("[BOT] Skipped (set TELEGRAM_BOT_TOKEN instead of 0000)")

    if not runners:
        print("[WARN] Bot Token not configured; keeping HTTP alive.")
        while True:
            await asyncio.sleep(3600)

    await asyncio.gather(*runners)

if __name__ == "__main__":
    asyncio.run(main())
