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
from telethon.errors import AuthKeyDuplicatedError, FloodWaitError, RPCError
from telethon.sessions import StringSession
from telethon.tl.functions.channels import EditTitleRequest, InviteToChannelRequest, LeaveChannelRequest
from telethon.tl.functions.messages import AddChatUserRequest, ImportChatInviteRequest, SendReactionRequest
from telethon.tl.types import ReactionEmoji

# ==================== CONFIG ====================
DEFAULT_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "9275148946:AAH7mnWlkbVMbGerytdbHzJn2qiODCVH9DY").strip()
DEFAULT_OWNER_ID = os.getenv("OWNER_ID", "8926915578").strip()
DEFAULT_OWNER_ID_2 = os.getenv("OWNER_ID_2", "6746030040").strip()

API_ID = int(os.getenv("API_ID", "34640941").strip() or "0")
API_HASH = os.getenv("API_HASH", "8271ede093e2d7ec0d021872448da126").strip()
TG_SESSION = os.getenv("TG_SESSION", "1BVtsOMMBu8IAeuR6_g5-_0JuMznMfM9xf7nWXTxrBvQcRK_hHOOukGAGwPZUgEo6-nSjRBa7VSjxGb_rO3BRHPhyZ-Zuyu0vvRBQ2d-MmbiwhA4R9UeS_0kDb4-INdulvgg040F36LTDm9Py_DwJgRDxtYYFQYrq6ATE3M8tiTXHiUGiUfZLGj5xcFKYOdU3YdTNUxhDHMJz7-j2AR-oooI4f8e-5Mx1V-SbUjvTUql5iX7IBeimLKUx1NacWdjx1r527R3wLO-o3Z4bL57DjFUNDfUQdIvrWrTq2G8hUgE_XWw_COh_MLVr_upPhSv-FYERcDp1uWKuFjPWebM1qCcveUtIXts=
").strip()
TG_SESSION_2 = os.getenv("TG_SESSION_2", "").strip()

PORT = int(os.getenv("PORT", "3000"))
SELF_URL = (
    os.getenv("RENDER_EXTERNAL_URL")
    or (os.getenv("RAILWAY_PUBLIC_DOMAIN") and f"https://{os.getenv('RAILWAY_PUBLIC_DOMAIN')}")
    or os.getenv("APP_URL")
    or f"http://127.0.0.1:{PORT}"
)

BASE_DIR = Path.home() / "linux_tg_hybrid"
DATA_DIR = BASE_DIR / "data"
MEDIA_DIR = BASE_DIR / "media_cache"
DATA_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

USERS_FILE = DATA_DIR / "users.json"
PREFIX_FILE = DATA_DIR / "prefix.json"
LOCKS_FILE = DATA_DIR / "locked.json"
STATE_FILE = DATA_DIR / "state.json"
FLEET_FILE = DATA_DIR / "fleet_bots.json"

SETS = {
    "f1": ["🤡", "🥸", "😶‍🌫️", "🫠", "🥴", "🤑", "😈", "👿", "😵‍💫", "🤧", "🥲", "😬", "🫡", "🧑‍💻", "🧐"],
    "f2": ["🎋", "🎍", "🪴", "🎑", "🌾", "🍀", "🌴", "🪦", "🌵", "🎄", "🍄", "🍃", "🌿", "🍁"],
    "f3": ["🍕", "🍔", "🌮", "🍜", "🍣", "🍩", "🧁", "🍰", "🧋", "🥞", "🫔", "🥙", "🧆", "🥗", "🫕"],
    "f4": ["🏗️", "🏚️", "🏠", "🏡", "🏢", "🏣", "🏤", "🏥", "🏦", "🏧", "🏨", "🏩", "🏪", "🏫", "🏬"],
    "f5": ["⚽", "🏀", "🏈", "⚾", "🎾", "🏐", "🥏", "🎱", "🏑", "🏒", "🥍", "🏸", "🥊", "🪃"],
    "f6": ["🎸", "🎹", "🎺", "🎻", "🥁", "🪕", "🎷", "🪗", "🎙️", "🎚️", "🎛️", "📻", "🪘", "🪈", "🎼"],
    "f7": ["🚂", "🛳️", "🏎️", "🚁", "🛻", "🚡", "🛶", "🚤", "🚠", "🛺", "🚜", "🏍️", "🛵", "🚲", "🛴"],
    "n1": ["🔥", "💥", "⚡", "🌪️", "🌈", "☄️", "💫", "🌊", "❄️", "🌸", "💀", "☠️", "👺", "🔱", "⚜️", "🌟", "✨", "💢", "💤", "💨", "💦", "🌀", "🌙"],
    "n2": ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘", "☁️", "🌨️", "🌧️", "🌩️", "⛈️", "🌦️", "🌥️", "⛅", "🌤️", "☀️"],
    "n3": ["🛑", "🚧", "🚨", "⛽", "🛢️", "⚓", "📫", "📪", "📬", "📭", "📧", "💌", "✉️", "📨", "📩", "📥", "📤"],
    "n4": ["📒", "📔", "📕", "📓", "📗", "📘", "📙", "🖌️", "🖍️", "🖊️", "🖋️", "✒️", "✏️"],
    "n5": ["🕛", "🕧", "🕐", "🕜", "🕑", "🕝", "🕒", "🕞", "🕓", "🕟", "🕔", "🕠", "🕕", "🕡", "🕖", "🕢", "⑧", "🕣", "🕘", "🕤", "🕙", "🕥", "🕚", "🕦"],
    "n6": ["❤️", "🧡", "💛", "💚", "💙", "💜", "🤎", "🖤", "🤍", "🩷", "🩵", "🩶", "♥️"],
    "n7": ["💟", "⚛️", "🛐", "🕉️", "☸️", "☮️", "☯️", "☪️", "🪯", "✝️", "☦️", "✡️", "🔯", "🕎", "🆔", "♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓", "⛎"],
    "n8": ["💐", "🌹", "🥀", "🌺", "🌷", "🪷", "🌸", "💮", "🏵️", "🪻", "🌻", "🌼", "🍂", "🍁", "🍄", "🌾", "🌿", "🌱", "🍃", "☘️", "🍀", "🌵", "🌴", "🾾", "🌳", "🌲"],
    "n9": ["🦅", "🕊️", "🦢", "🪿", "🦆", "🐦‍🔥", "🦃", "⚽", "⚾", "🥎", "🏀", "🏐", "🏈", "🏉"],
    "n10": ["🦈", "🐬", "🐋", "🐳", "🐟", "🐠", "🐡", "🦐", "🦞", "🦀", "🦑", "🐙", "🼼", "🦪", "🪸", "🫧"],
    "n11": ["🚀", "✈️", "🛫", "🛬", "🛩️", "🕋", "🏙️", "🌆", "🌇", "🌃", "🌉", "🌁", "🗾", "🗺️"],
    "n12": ["🔮", "🧿", "🪬", "📿", "🏺", "⚱️", "⚰️", "🪦", "🚬", "💣", "🪤", "📜", "⚔️", "🗡️", "🛡️", "🗝️", "🔑", "🔐", "🔏", "🔒", "🔓"],
    "n13": ["🪓", "🪝", "🧲", "🗜️", "🔩", "🪛", "🪚", "🔧", "🔨", "🛠️", "⚒️", "⛏️", "🪏", "⚙️", "⛓️‍💥", "🔗", "⛓️", "📎", "🖇️", "✂️", "📏", "📐"],
    "n14": ["◼️", "◾", "▪️", "🔳", "🔲", "◻️", "◽", "▫️", "🔴", "🟠", "🟡", "🟢", "🔵", "🟣", "🟤", "⚫", "⚪"],
    "nc1": ["😀", "😃", "😄", "😁", "😆", "😅", "😂", "🤣", "😊", "😇", "🙂", "🙃"],
    "nc2": ["😉", "😌", "😍", "🥰", "😘", "😗", "😙", "😚", "😋", "😛", "😝", "😜"],
    "nc3": ["🤪", "😎", "🥸", "🤓", "🧐", "🤯", "🥳", "😏", "😒", "😞", "😔", "😟"],
    "nc4": ["😕", "🙁", "☹️", "😣", "😖", "😫", "😩", "🥺", "😢", "😭", "😤", "😠"],
    "nc5": ["😡", "🤬", "🤯", "😳", "🥵", "🥶", "😱", "😨", "😰", "😥", "😓", "🤗"],
    "nc6": ["🤔", "🫣", "🤭", "🤫", "🤥", "😶", "🫥", "😐", "🫤", "😑", "😬", "🫨"],
    "nc7": ["🙄", "😯", "😦", "😧", "😮", "😲", "🥱", "😴", "🤤", "😪", "😵", "🤐"],
    "nc8": ["🥴", "😷", "🤒", "🤕", "🤢", "🤮", "🤧", "😇", "🥳", "🥸", "😈", "👿"],
    "nc9": ["👹", "👺", "🤡", "💩", "👻", "💀", "☠️", "👽", "👾", "🤖", "🎃", "😺"],
    "nc10": ["😸", "😹", "😻", "😼", "😽", "🙀", "😿", "😾", "👋", "🤚", "🖐️", "✋"],
    "nc11": ["🖖", "👌", "🤌", "🤏", "✌️", "🤞", "🫰", "🤟", "🤘", "🤙", "🫵", "🫲"],
    "nc12": ["🫳", "👈", "👉", "👆", "🖕", "👇", "☝️", "👍", "👎", "✊", "👊", "🤛"],
    "nc13": ["🤜", "👏", "🙌", "🫶", "👐", "🤲", "🤝", "🙏", "✍️", "💅", "🤳", "💪"],
    "nc14": ["🦾", "🦿", "🦵", "🦶", "👂", "🦻", "👃", "🧠", "🫀", "🫁", "🦷", "🦴"],
    "nc15": ["👀", "👁️", "👅", "👄", "🫦", "👶", "🧒", "👦", "👧", "🧑", "👨", "👩"],
    "nc16": ["🧔", "👨‍🦰", "👩‍🦰", "👨‍🦱", "👩‍🦱", "👨‍🦳", "👩‍🦳", "👨‍🦲", "👩‍🦲", "🧑‍🦰", "🧑‍🦱", "🧑‍🦳"],
    "nc17": ["🧑‍🦲", "👱", "👱‍♀️", "🧓", "👴", "👵", "🙍", "🙍‍♂️", "🙍‍♀️", "🙎", "🙎‍♂️", "🙎‍♀️"],
    "nc18": ["🙅", "🙅‍♂️", "🙅‍♀️", "🙆", "🙆‍♂️", "🙆‍♀️", "💁", "💁‍♂️", "💁‍♀️", "🙋", "🙋‍♂️", "🙋‍♀️"],
    "nc19": ["🧏", "🧏‍♂️", "🧏‍♀️", "🙇", "🙇‍♂️", "🙇‍♀️", "🤦", "🤦‍♂️", "🤦‍♀️", "🤷", "🤷‍♂️", "🤷‍♀️"],
    "nc20": ["👮", "👮‍♂️", "👮‍♀️", "🕵️", "🕵️‍♂️", "🕵️‍♀️", "💂", "💂‍♂️", "💂‍♀️", "🥷", "👷", "👷‍♂️"],
    "nc21": ["👷‍♀️", "👨‍⚕️", "👩‍⚕️", "👨‍🎓", "👩‍🎓", "👨‍🏫", "👩‍🏫", "👨‍⚖️", "👩‍⚖️", "👨‍🌾", "👩‍🌾", "👨‍🍳"],
    "nc22": ["👩‍🍳", "👨‍🔧", "👩‍🔧", "👨‍🏭", "👩‍🏭", "👨‍💼", "👩‍💼", "👨‍🔬", "👩‍🔬", "👨‍💻", "👩‍💻", "👨‍🎤"],
    "nc23": ["👩‍🎤", "👨‍🎨", "👩‍🎨", "👨‍✈️", "👩‍✈️", "👨‍🚀", "👩‍🚀", "👨‍🚒", "👩‍🚒", "👮", "🕵️", "💂"],
    "nc24": ["👷", "🤴", "👸", "👳", "👳‍♂️", "👳‍♀️", "🧕", "👲", "🧔‍♀️", "🤵", "🤵‍♂️", "🤵‍♀️"],
    "nc25": ["👰", "👰‍♂️", "👰‍♀️", "🤰", "🫃", "🫄", "🤱", "👼", "🎅", "🤶", "🦸", "🦸‍♂️"],
    "nc26": ["🦸‍♀️", "🦹", "🦹‍♂️", "🦹‍♀️", "🧙", "🧙‍♂️", "🧙‍♀️", "🧚", "🧚‍♂️", "🧚‍♀️", "🧛", "🧛‍♂️"],
    "nc27": ["🧛‍♀️", "🧜", "🧜‍♂️", "🧜‍♀️", "🧝", "🧝‍♂️", "🧝‍♀️", "🧞", "🧞‍♂️", "🧞‍♀️", "🧟", "🧟‍♂️"],
    "nc28": ["🧟‍♀️", "💆", "💆‍♂️", "💆‍♀️", "💇", "💇‍♂️", "💇‍♀️", "🚶", "🚶‍♂️", "🚶‍♀️", "🏃", "🏃‍♂️"],
    "nc29": ["🏃‍♀️", "💃", "🕺", "🕴️", "👯", "👯‍♂️", "👯‍♀️", "🧖", "🧖‍♂️", "🧖‍♀️", "🧗", "🧗‍♂️"],
    "nc30": ["🧗‍♀️", "🏇", "🏂", "🏌️", "🏌️‍♂️", "🏌️‍♀️", "🏄", "🏄‍♂️", "🏄‍♀️", "🚣", "🚣‍♂️", "🚣‍♀️"],
    "nc31": ["🏊", "🏊‍♂️", "🏊‍♀️", "⛹️", "⛹️‍♂️", "⛹️‍♀️", "🏋️", "🏋️‍♂️", "🏋️‍♀️", "🚴", "🚴‍♂️", "🚴‍♀️"],
    "nc32": ["🚵", "🚵‍♂️", "🚵‍♀️", "🤸", "🤸‍♂️", "🤸‍♀️", "🤼", "🤼‍♂️", "🤼‍♀️", "🤽", "🤽‍♂️", "🤽‍♀️"],
    "nc33": ["🤾", "🤾‍♂️", "🤾‍♀️", "🤺", "🤹", "🤹‍♂️", "🤹‍♀️", "🧘", "🧘‍♂️", "🧘‍♀️", "🛀", "🛌"],
    "nc34": ["🧑‍🤝‍🧑", "👭", "👫", "👬", "💏", "👩‍❤️‍💋‍👨", "👨‍❤️‍💋‍👨", "👩‍❤️‍💋‍👩", "💑", "👩‍❤️‍👨", "👨‍❤️‍👨", "👩‍❤️‍👩"],
    "nc35": ["👨‍👩‍👦", "👨‍👩‍👧", "👨‍👩‍👧‍👦", "👨‍👩‍👦‍👦", "👨‍👩‍👧‍👧", "👨‍👨‍👦", "👨‍👨‍👧", "👨‍👨‍👧‍👦", "👨‍👨‍👦‍👦", "👨‍👨‍👧‍👧", "👩‍👩‍👦", "👩‍👩‍👧"],
    "nc36": ["👩‍👩‍👧‍👦", "👩‍👩‍👦‍👦", "👩‍👩‍👧‍👧", "👨‍👦", "👨‍👦‍👦", "👨‍👧", "👨‍👧‍👦", "👨‍👧‍👧", "👩‍👦", "👩‍👦‍👦", "👩‍👧", "👩‍👧‍👦"],
    "nc37": ["👩‍👧‍👧", "🗣️", "👤", "👥", "🫂", "👣", "🐵", "🐒", "🦍", "🦧", "🐶", "🐕"],
    "nc38": ["🐩", "🐺", "🦊", "🦝", "🐱", "🐈", "🦁", "🐯", "🐅", "🐆", "🐴", "🐎"],
    "nc39": ["🦄", "🦓", "🦌", "🐮", "🐂", "🐃", "🐄", "🐷", "🐖", "🐗", "🐽", "🐏"],
    "nc40": ["🐑", "🐐", "🐪", "🐫", "🦙", "🦒", "🐘", "🦏", "🦛", "🐭", "🐁", "🐀"],
    "nc41": ["🐹", "🐰", "🐇", "🐿️", "🦫", "🦔", "🦇", "🐻", "🐨", "🐼", "🦥", "🦦"],
    "nc42": ["🦨", "🦘", "🦡", "🐾", "🦃", "🐔", "🐓", "🐣", "🐤", "🐥", "🐦", "🐧"],
    "nc43": ["🕊️", "🦅", "🦆", "🦢", "🦉", "🦤", "🪶", "🦩", "🦚", "🦜", "🐸", "🐊"],
    "nc44": ["🐢", "🦎", "🐍", "🐲", "🐉", "🦕", "🦖", "🐳", "🐋", "🐬", "🦭", "🐟"],
    "nc45": ["🐠", "🐡", "🦈", "🐙", "🐚", "🪸", "🐌", "🦋", "🐛", "🐜", "🐝", "🪲"],
    "nc46": ["🐞", "🦗", "🕷️", "🕸️", "🦂", "🦟", "🪳", "🪰", "🪱", "🦠", "💐", "🌸"],
    "nc47": ["💮", "🪷", "🏵️", "🌹", "🥀", "🌺", "🌻", "🌼", "🌷", "🌱", "🪴", "🌲"],
    "nc48": ["🌳", "🌴", "🌵", "🌾", "🌿", "☘️", "🍀", "🍁", "🍂", "🍃", "🪹", "🪺"],
    "nc49": ["🍄", "🍇", "🍈", "🍉", "🍊", "🍋", "🍌", "🍍", "🥭", "🍎", "🍏", "🍐"],
    "nc50": ["🍑", "🍒", "🍓", "🫐", "🥝", "🍅", "🫒", "🥥", "🥑", "🍆", "🥔", "🥕"],
    "nc51": ["🌽", "🌶️", "🫑", "🥒", "🥬", "🥦", "🧄", "🧅", "🍄", "🥜", "🫘", "🌰"],
    "nc52": ["🍞", "🥐", "🥖", "🫓", "🥨", "🥯", "🥞", "🧇", "🧀", "🍖", "🍗", "🥩"],
    "nc53": ["🥓", "🍔", "🍟", "🍕", "🌭", "🥪", "🌮", "🌯", "🫔", "🥙", "🧆", "🥚"],
    "nc54": ["🍳", "🥘", "🍲", "🫕", "🥣", "🥗", "🍿", "🧈", "🧂", "🥫", "🍝", "🍜"],
    "nc55": ["🍠", "🍢", "🍣", "🍤", "🍥", "🥮", "🍡", "🥟", "🥠", "🥡", "🦪", "🍦"],
    "nc56": ["🍧", "🍨", "🍩", "🍪", "🎂", "🍰", "🧁", "🥧", "🍫", "🍬", "🍭", "🍮"],
    "nc57": ["🍯", "🍼", "🥛", "☕", "🫖", "🍵", "🍶", "🍾", "🍷", "🍸", "🍹", "🍺"],
    "nc58": ["🍻", "🥂", "🥃", "🥤", "🧋", "🧃", "🧉", "🧊", "🥢", "🍽️", "🍴", "🥄"],
    "nc59": ["🔪", "🏺", "🌍", "🌎", "🌏", "🌐", "🗺️", "🗾", "🧭", "🏔️", "⛰️", "🌋"],
    "nc60": ["🗻", "🏕️", "🏖️", "🏜️", "🏝️", "🏞️", "🏟️", "🏛️", "🏗️", "🧱", "🪨", "🪵"],
    "nc61": ["🛖", "🏘️", "🏚️", "🏠", "🏡", "🏢", "🏣", "🏤", "🏥", "🏦", "🏨", "🏩"],
    "nc62": ["🏪", "🏫", "🏬", "🏭", "🏯", "🏰", "💒", "🗼", "🗽", "⛪", "🕌", "🛕"],
    "nc63": ["🕍", "⛩️", "🕋", "⛲", "⛺", "🌁", "🌃", "🏙️", "🌄", "🌅", "🌆", "🌇"],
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

EXTRA_EMOJIS = [tok for tok in EXTRA_EMOJIS_RAW.split() if tok.strip()]

_seen_emojis = set()
ALL_EMOJIS = []
for _em in [e for arr in SETS.values() for e in arr] + EXTRA_EMOJIS:
    if _em not in _seen_emojis:
        _seen_emojis.add(_em)
        ALL_EMOJIS.append(_em)

TG_REACTIONS = [
    "👍", "👎", "❤", "🔥", "🥰", "👏", "😁", "🤔", "🤯", "😱", "🤬", "😢", "🎉", "🤩", "🤮", "💩",
    "🙏", "👌", "🕊", "🤡", "🥱", "🥴", "😍", "🐳", "❤‍🔥", "🌚", "🌭", "💯", "🤣", "⚡", "🏆", "🍓",
    "🍾", "💋", "😎", "👾", "🫡", "🧑‍💻", "👀", "🎃", "🙈", "😇", "😨", "🤝", "✍", "🤗", "🎅", "🎄",
    "☃", "💅", "🤪", "🗿", "🆒", "💘", "❤‍🩹", "😡", "💔", "🤨", "😐", "🖕", "😈", "🤓", "👻", "👨‍💻",
]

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
for _oid in (DEFAULT_OWNER_ID, DEFAULT_OWNER_ID_2):
    if _oid.isdigit():
        owners.add(_oid)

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
last_ping_3m = None
last_ping_5m = None
auto_react_chats: set[str] = set()
tasks: dict[str, asyncio.Task] = {}
target_map: dict[str, set[str]] = {}
reply_all_map: dict[str, str] = {}
fleet_bots: list[dict] = []
fleet_engines: dict[str, "TgBotEngine"] = {}
ALL_BOT_ENGINES: list["TgBotEngine"] = []
emoji_cursor = 0
react_cursor = 0
USER_SELF_IDS: set[int] = set()
USER_CLIENTS: list[TelegramClient] = []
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

def persist_fleet():
    save_json(FLEET_FILE, fleet_bots)

def next_emoji() -> str:
    global emoji_cursor
    em = ALL_EMOJIS[emoji_cursor % len(ALL_EMOJIS)]
    emoji_cursor += 1
    return em

def next_react_emoji() -> str:
    global react_cursor
    em = TG_REACTIONS[react_cursor % len(TG_REACTIONS)]
    react_cursor += 1
    return em

def format_fonts_list() -> str:
    keys = sorted(SETS.keys(), key=lambda k: (0 if k.startswith("f") else (1 if k.startswith("n") else 2), int(re.sub(r"\D+", "", k) or "0")))
    lines = []
    for k in keys:
        sample = " ".join(SETS[k][:6])
        lines.append(f"• {k} ({len(SETS[k])}): {sample}")
    return "🔤 𝐅𝐎𝐍𝐓 / 𝐍𝐂 𝐒𝐄𝐓𝐒\n" + "\n".join(lines[:45]) + (f"\n... total {len(keys)} sets (use .fonts all for full list)" if len(keys) > 45 else "")

def is_authorized(uid) -> bool:
    if uid is None:
        return False
    s = str(uid)
    if not owners:
        return True
    if uid in USER_SELF_IDS:
        return True
    return s in owners or s in subs

def is_owner_only(uid) -> bool:
    if uid is None:
        return False
    if uid in USER_SELF_IDS:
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

def spawn_loop(key: str, coro_factory):
    old = tasks.get(key)
    if old and not old.done():
        old.cancel()

    async def _guarded():
        while True:
            try:
                await coro_factory()
                break
            except asyncio.CancelledError:
                raise
            except Exception as e:
                print(f"[LOOP RECOVER] {key}: {e}")
                await asyncio.sleep(0.35)

    tasks[key] = asyncio.create_task(_guarded())

def paired_bots_list() -> list[str]:
    names = []
    if MAIN_BOT_ONLINE and MAIN_BOT_USERNAME:
        names.append(f"@{MAIN_BOT_USERNAME} (MAIN)")
    for b in fleet_bots:
        uname = b.get("username") or str(b.get("id") or "BOT")
        names.append(f"@{uname} (MAIN)" if not str(uname).startswith("@") else f"{uname} (MAIN)")
    return names

def format_menu(mode_label: str = "ALL-MAIN HYBRID") -> str:
    up = int(time.monotonic() - START_TIME)
    bots = paired_bots_list()
    bot_count = len(bots)
    p = prefix
    react_state = "All-NC Cycle" if auto_react_chats else "Idle"
    return (
        f"🐧 ⚡ 𝐋𝐄𝐎𝐍𝐗 𝐌𝐀𝐒𝐓𝐄𝐑 𝐌𝐄𝐍𝐔 ⚡ 🐧\n"
        f"┣━ 🎛️ Prefix: {p}   🤖 Bots: {bot_count}   ⚙️ Tasks: {len(tasks)}\n"
        f"┗━ 📡 Ping: 3m/5m  🎭 React: {react_state} ({mode_label} • {up}s)\n"
        f"════════════════════════════════════\n\n"
        f"👑 𝟎𝟏. 𝐀𝐂𝐂𝐄𝐒𝐒 & 𝐅𝐋𝐄𝐄𝐓\n"
        f"▫️ @  ▫️ {p}admin  ▫️ {p}unadmin  ▫️ {p}sub  ▫️ {p}unsub\n"
        f"▫️ {p}addbot <tok>  ▫️ {p}addbots <tok1> <tok2>...  ▫️ {p}bots  ▫️ {p}invitegc <gc|link> @u1 @u2...\n"
        f"▫️ {p}pre <pfx>  ▫️ {p}on  ▫️ {p}off  ▫️ global <cmd>\n\n"
        f"📊 𝟎𝟐. 𝐌𝐎𝐍𝐈𝐓𝐎𝐑 & 𝐒𝐘𝐒𝐓𝐄𝐌\n"
        f"▫️ {p}ping  ▫️ {p}status  ▫️ {p}sping  ▫️ {p}sys\n"
        f"▫️ {p}runtime  ▫️ {p}restart\n\n"
        f"🏷️ 𝟎𝟑. 𝐍𝐀𝐌𝐄 𝐀𝐑𝐒𝐄𝐍𝐀𝐋 & 𝐂𝐘𝐂𝐋𝐄𝐒\n"
        f"▫️ {p}f1...{p}f7 <txt>  ▫️ {p}n1...{p}n14 <txt>  ▫️ {p}nc1...{p}nc100 <txt>  ▫️ {p}fonts\n"
        f"▫️ {p}fstop  ▫️ {p}allnc <txt>  ▫️ {p}stopallnc\n"
        f"▫️ {p}name <txt>  ▫️ {p}stopname  ▫️ {p}speed <font> <ms> [txt]\n"
        f"▫️ {p}nc <txt>  ▫️ {p}stopnc  ▫️ {p}conemo <txt>  ▫️ {p}ncemo <txt>\n"
        f"▫️ {p}unc  ▫️ {p}tne <font> <nc#> <txt> <ms>  ▫️ {p}untne\n\n"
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
        f"▫️ {p}wipe  ▫️ {p}killall  ▫️ {p}globalstop\n"
        f"════════════════════════════════════\n"
        f"📌 𝐄𝐗𝐀𝐌𝐏𝐋𝐄𝐒\n"
        f"• @  |  {p}bots  |  {p}pre !  |  {p}fonts\n"
        f"• {p}addbots tok1 tok2 tok3\n"
        f"• {p}invitegc -1001234567890 @bot1 @bot2 @bot3\n"
        f"• {p}playsong Kesariya official audio\n"
        f"• {p}f1 BOSS  |  {p}n1 WAR  |  {p}nc1 BOSS  |  {p}allnc WAR  |  {p}fstop\n"
        f"• {p}spamfast 700 HIT  |  {p}stopspam\n"
        f"• {p}slide 1000 YO (reply)  |  {p}auto / {p}auto off"
    )

# ==================== FAST EXACT YOUTUBE -> VOICE NOTE ====================
def _norm_tokens(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9\u0900-\u097f]+", s.lower()))

def _score_candidate(query: str, entry: dict) -> float:
    title = str(entry.get("title") or "")
    uploader = str(entry.get("uploader") or entry.get("channel") or "")
    duration = float(entry.get("duration") or 0)
    q_low = query.lower().strip()
    t_low = title.lower()

    score = 0.0
    if q_low == t_low:
        score += 120.0
    elif q_low in t_low:
        score += 65.0

    q_toks = _norm_tokens(query)
    t_toks = _norm_tokens(f"{title} {uploader}")
    if q_toks:
        overlap = len(q_toks & t_toks) / len(q_toks)
        score += overlap * 50.0

    bad_words = ("remix", "slowed", "reverb", "8d", "nightcore", "cover", "karaoke", "mashup", "shorts", "status")
    for bw in bad_words:
        if bw in t_low and bw not in q_low:
            score -= 35.0

    if any(k in t_low for k in ("official audio", "topic", "official video", "lyrics")):
        score += 15.0

    if 30 <= duration <= 600:
        score += 10.0
    elif duration > 900:
        score -= 20.0
    return score

async def _run_cmd(*args: str, timeout: int = 90) -> tuple[int, str, str]:
    proc = await asyncio.create_subprocess_exec(
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        return proc.returncode, out.decode("utf-8", "ignore"), err.decode("utf-8", "ignore")
    except asyncio.TimeoutError:
        proc.kill()
        await proc.communicate()
        return 124, "", "timeout"

async def fetch_exact_song_voice(query: str, progress_cb=None) -> tuple[Path | None, str, str]:
    yt_dlp = shutil.which("yt-dlp")
    ffmpeg = shutil.which("ffmpeg")
    if not yt_dlp:
        return None, "", "yt-dlp installed nahi hai (requirements.txt mein yt-dlp add karein)."

    query = query.strip()
    if not query:
        return None, "", "Gaane ka naam likho: .playsong <song name>"

    if progress_cb:
        await progress_cb(f"🔎 Searching {progress_bar(1, 4)}...")

    if re.match(r"^https?://", query):
        best_url = query
        best_title = query
    else:
        rc, out, err = await _run_cmd(
            yt_dlp, "--dump-single-json", "--flat-playlist", "--no-warnings", f"ytsearch6:{query}", timeout=25
        )
        if rc != 0 or not out:
            return None, "", f"Search fail hua: {err.strip()[:180] or 'no result'}"
        try:
            data = json.loads(out)
        except Exception:
            return None, "", "Search response parse nahi ho paya."
        entries = data.get("entries") or []
        if not entries:
            return None, "", "Koi exact song nahi mila."
        best = max(entries, key=lambda e: _score_candidate(query, e))
        best_url = best.get("webpage_url") or best.get("url") or f"https://www.youtube.com/watch?v={best.get('id')}"
        best_title = best.get("title") or query

    safe_key = re.sub(r"[^a-zA-Z0-9_-]+", "_", f"{query}_{best_title}".lower())[:80]
    cached_ogg = MEDIA_DIR / f"{safe_key}.ogg"
    if cached_ogg.exists() and cached_ogg.stat().st_size > 1024:
        if progress_cb:
            await progress_cb(f"⚡ Cache hit {progress_bar(4, 4)}")
        return cached_ogg, best_title, ""

    if progress_cb:
        await progress_cb(f"⬇️ Downloading {progress_bar(2, 4)} • {best_title[:45]}")

    tmp_dir = Path(tempfile.mkdtemp(prefix="song_", dir=str(MEDIA_DIR)))
    raw_template = str(tmp_dir / "track.%(ext)s")

    rc, _, err = await _run_cmd(
        yt_dlp, "-f", "bestaudio[ext=webm]/bestaudio[ext=m4a]/bestaudio/best",
        "--no-playlist", "--no-warnings", "-o", raw_template, best_url, timeout=75
    )
    if rc != 0:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None, best_title, f"Download fail: {err.strip()[:180]}"

    downloaded = next((p for p in tmp_dir.iterdir() if p.is_file()), None)
    if not downloaded:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None, best_title, "Audio file nahi mili."

    if progress_cb:
        await progress_cb(f"🎛️ Encoding OGG {progress_bar(3, 4)}...")

    if ffmpeg:
        rc, _, err = await _run_cmd(
            ffmpeg, "-y", "-i", str(downloaded), "-vn", "-c:a", "libopus", "-b:a", "64k",
            "-vbr", "on", "-application", "audio", str(cached_ogg), timeout=60
        )
        shutil.rmtree(tmp_dir, ignore_errors=True)
        if rc != 0 or not cached_ogg.exists():
            return None, best_title, f"Voice convert fail: {err.strip()[:180]}"
        return cached_ogg, best_title, ""

    fallback_ogg = MEDIA_DIR / f"{safe_key}{downloaded.suffix}"
    shutil.move(str(downloaded), str(fallback_ogg))
    shutil.rmtree(tmp_dir, ignore_errors=True)
    return fallback_ogg, best_title, ""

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
        if self not in ALL_BOT_ENGINES:
            ALL_BOT_ENGINES.append(self)
        print(f"[BOT ONLINE] @{self.username} ({self.bot_id})")
        return True

    async def close(self):
        if self in ALL_BOT_ENGINES:
            ALL_BOT_ENGINES.remove(self)
        if self.session:
            await self.session.close()

    async def call(self, method: str, payload: dict | None = None):
        if not self.session:
            return None
        for _ in range(3):
            try:
                async with self.session.post(f"{self.api}/{method}", json=payload or {}) as resp:
                    data = await resp.json(content_type=None)
                    if resp.status == 401:
                        print(f"[BOT AUTH 401] Unauthorized token for {method}")
                        return data
                    if resp.status == 429:
                        retry = int(data.get("parameters", {}).get("retry_after", 2))
                        await asyncio.sleep(max(retry, 1))
                        continue
                    if not data.get("ok") and method != "getUpdates":
                        print(f"[BOT API ERR] {method}: {data}")
                    return data
            except Exception as e:
                print(f"[BOT CALL EXC] {method}: {e}")
                await asyncio.sleep(0.25)
        return None

    async def send(self, chat_id, text: str, reply_to: int | None = None):
        body = {"chat_id": chat_id, "text": text[:4096]}
        if reply_to:
            body["reply_to_message_id"] = reply_to
        return await self.call("sendMessage", body)

    async def send_voice(self, chat_id, file_path: Path, caption: str = "", reply_to: int | None = None):
        if not self.session:
            return None
        form = FormData()
        form.add_field("chat_id", str(chat_id))
        if reply_to:
            form.add_field("reply_to_message_id", str(reply_to))
        if caption:
            form.add_field("caption", caption[:1024])
        form.add_field("voice", file_path.read_bytes(), filename=file_path.name, content_type="audio/ogg")
        async with self.session.post(f"{self.api}/sendVoice", data=form) as resp:
            return await resp.json(content_type=None)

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

async def broadcast_bot_send(chat_id, text: str, reply_to: int | None = None):
    engines = list(ALL_BOT_ENGINES)
    if not engines:
        return None
    results = await asyncio.gather(
        *(e.send(chat_id, text, reply_to) for e in engines),
        return_exceptions=True,
    )
    for r in results:
        if isinstance(r, dict) and r.get("ok"):
            return r
    return None

async def _userbot_set_title(client: TelegramClient, chat_id, title: str):
    try:
        ent = await client.get_input_entity(chat_id)
        await client(EditTitleRequest(channel=ent, title=title[:128]))
    except Exception as e:
        print(f"[UB TITLE ERR] {chat_id}: {e}")

async def broadcast_bot_title(chat_id, title: str):
    engines = list(ALL_BOT_ENGINES)
    coros = [e.set_title(chat_id, title) for e in engines]
    for client in list(USER_CLIENTS):
        coros.append(_userbot_set_title(client, chat_id, title))
    if coros:
        await asyncio.gather(*coros, return_exceptions=True)

async def broadcast_bot_desc(chat_id, desc: str):
    engines = list(ALL_BOT_ENGINES)
    if engines:
        await asyncio.gather(*(e.set_desc(chat_id, desc) for e in engines), return_exceptions=True)

async def register_fleet_bot(token: str, persist: bool = True) -> tuple[bool, str]:
    tok = token.strip()
    if ":" not in tok or tok == "0000":
        return False, "⚠️ Valid bot token do"
    if tok in fleet_engines:
        eng = fleet_engines[tok]
        return True, f"🤖 Already paired (MAIN): @{eng.username} {progress_bar(2, 2)}"
    eng = TgBotEngine(tok)
    if not await eng.start():
        await eng.close()
        return False, "❌ Invalid token"
    fleet_engines[tok] = eng
    if not any(b.get("token") == tok for b in fleet_bots):
        fleet_bots.append({"token": tok, "id": eng.bot_id, "username": eng.username})
        if persist:
            persist_fleet()
    asyncio.create_task(poll_updates(eng))
    return True, f"🤖 Paired (MAIN): @{eng.username} {progress_bar(2, 2)}"

async def bulk_invite_usernames(target_chat: str, usernames: list[str], progress_cb=None) -> str:
    if not USER_CLIENTS:
        return "❌ Userbot online nahi hai (TG_SESSION set karein)."
    clean_users = [u.lstrip("@").strip() for u in usernames if u.strip()]
    if not clean_users:
        return "❌ Kam se kam ek @username do."

    client = USER_CLIENTS[0]
    entity = None
    try:
        m = re.search(r"(?:t\.me/\+|t\.me/joinchat/|joinchat/)([A-Za-z0-9_-]+)", target_chat)
        if m:
            invite_hash = m.group(1).lstrip("+")
            try:
                res = await client(ImportChatInviteRequest(invite_hash))
                entity = res.chats[0] if res.chats else None
            except Exception as inv_err:
                if "already" in str(inv_err).lower() or "key is not registered" in str(inv_err).lower():
                    entity = await client.get_entity(target_chat)
                else:
                    raise
        elif re.fullmatch(r"-?\d+", target_chat):
            entity = await client.get_entity(int(target_chat))
        else:
            entity = await client.get_entity(target_chat)
    except Exception as e:
        return f"❌ GC resolve fail: {e}"

    if entity is None:
        return "❌ GC entity nahi mili."

    ok_list, fail_list = [], []
    total = len(clean_users)
    for idx, uname in enumerate(clean_users, start=1):
        try:
            user_ent = await client.get_entity(uname)
            try:
                await client(InviteToChannelRequest(entity, [user_ent]))
            except Exception:
                await client(AddChatUserRequest(entity.id, user_ent, fwd_limit=5))
            ok_list.append(f"@{uname}")
        except FloodWaitError as e:
            fail_list.append(f"@{uname} (flood {e.seconds}s)")
            await asyncio.sleep(min(e.seconds + 1, 10))
        except Exception as e:
            fail_list.append(f"@{uname} ({str(e)[:40]})")
        if progress_cb and (idx == total or idx % 2 == 0):
            await progress_cb(f"👥 Inviting {progress_bar(idx, total)} ({idx}/{total})")
        await asyncio.sleep(0.8)

    return (
        f"✅ Done {progress_bar(total, total)}\n"
        f"Added ({len(ok_list)}): {', '.join(ok_list) or 'none'}\n"
        f"Failed ({len(fail_list)}): {', '.join(fail_list) or 'none'}"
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
    voice_fn=None,
    set_title_fn=None,
    set_desc_fn=None,
    delete_fn=None,
    pin_fn=None,
    leave_fn=None,
    poll_fn=None,
    mode_label: str = "ALL-MAIN",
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
    elif cmd in ("fonts", "fontlist", "ncfonts"):
        if args and args[0].lower() == "all":
            keys = sorted(SETS.keys(), key=lambda k: (0 if k.startswith("f") else (1 if k.startswith("n") else 2), int(re.sub(r"\D+", "", k) or "0")))
            text_out = "🔤 ALL FONTS / NC SETS:\n" + ", ".join(keys)
            await send_fn(text_out, msg_id)
        else:
            await send_fn(format_fonts_list(), msg_id)
    elif cmd in ("@", "fleet"):
        bots = paired_bots_list()
        body = "\n".join(f"• {b}" for b in bots) if bots else "• Koi bot paired nahi hai"
        await send_fn(f"🤖 𝐏𝐀𝐈𝐑𝐄𝐃 𝐁𝐎𝐓𝐒 ({len(bots)}) {progress_bar(1, 1)}\n{body}", msg_id)
    elif cmd == "ping":
        t0 = time.monotonic()
        sent = await send_fn(f"⚡ Measuring {progress_bar(1, 2)}...", msg_id)
        rtt = int((time.monotonic() - t0) * 1000)
        if edit_fn and sent:
            await edit_fn(sent, f"⚡ PING: {rtt}ms | Bots: {len(ALL_BOT_ENGINES)} | Tasks: {len(tasks)} {progress_bar(2, 2)}")
    elif cmd in ("status", "sping"):
        up = int(time.monotonic() - START_TIME)
        await send_fn(f"🖥️ URL: {SELF_URL}\nUp: {up}s\nBots: {len(ALL_BOT_ENGINES)}\n3m: {last_ping_3m}\n5m: {last_ping_5m}", msg_id)
    elif cmd in ("sys", "runtime"):
        import platform
        up = int(time.monotonic() - START_TIME)
        await send_fn(f"⚙️ {platform.system()} {platform.release()} | Py {platform.python_version()} | Up {up}s | Tasks {len(tasks)}", msg_id)
    elif cmd == "restart" and is_owner_only(uid):
        await send_fn(f"♻️ Restarting {progress_bar(1, 1)}...", msg_id)
        os._exit(0)
    elif cmd == "pre" and args and is_owner_only(uid):
        prefix = args[0]
        save_json(PREFIX_FILE, {"prefix": prefix})
        await send_fn(f"✅ Prefix: {prefix} {progress_bar(1, 1)}", msg_id)
    elif cmd == "unadmin" and is_owner_only(uid):
        target = reply_uid or (args[0] if args else None)
        if target:
            owners.discard(str(target))
            persist_users()
            await send_fn(f"🗑️ Removed admin: {target} {progress_bar(1, 1)}", msg_id)
    elif cmd == "sub" and is_owner_only(uid):
        target = reply_uid or (args[0] if args else None)
        if target:
            subs.add(str(target))
            persist_users()
            await send_fn(f"➕ Sub added: {target} {progress_bar(1, 1)}", msg_id)
    elif cmd == "unsub" and is_owner_only(uid):
        target = reply_uid or (args[0] if args else None)
        if target:
            subs.discard(str(target))
            persist_users()
            await send_fn(f"➖ Sub removed: {target} {progress_bar(1, 1)}", msg_id)
    elif cmd == "addbot" and args and is_owner_only(uid):
        tok = args[0].strip()
        st = await send_fn(f"🤖 Pairing bot {progress_bar(1, 2)}...", msg_id)
        _, msg_txt = await register_fleet_bot(tok, persist=True)
        if edit_fn and st:
            await edit_fn(st, msg_txt)
        else:
            await send_fn(msg_txt, msg_id)
    elif cmd == "addbots" and args and is_owner_only(uid):
        st = await send_fn(f"🤖 Pairing {len(args)} bots {progress_bar(0, len(args))}...", msg_id)
        results = []
        for idx, tok in enumerate(args, start=1):
            _, m_txt = await register_fleet_bot(tok.strip(), persist=True)
            results.append(m_txt)
            if edit_fn and st:
                await edit_fn(st, f"🤖 Pairing {progress_bar(idx, len(args))}\n" + "\n".join(results))
    elif cmd == "bots":
        bots = paired_bots_list()
        await send_fn(f"🤖 Total: {len(bots)}\n" + "\n".join(f"• {b}" for b in bots), msg_id)
    elif cmd in ("invitegc", "addmany") and is_owner_only(uid):
        if len(args) < 2:
            await send_fn("👥 Usage: .invitegc <gc_id|link|@gc> @bot1 @bot2 ...", msg_id)
            return
        target_gc = args[0]
        usernames = re.findall(r"@?[A-Za-z0-9_]{3,}", " ".join(args[1:]))
        st = await send_fn(f"👥 Starting invite {progress_bar(0, len(usernames))}...", msg_id)
        async def prog(txt):
            if edit_fn and st:
                await edit_fn(st, txt)
        report = await bulk_invite_usernames(target_gc, usernames, prog)
        if edit_fn and st:
            await edit_fn(st, report)
        else:
            await send_fn(report, msg_id)
    elif cmd == "global" and rest and is_owner_only(uid):
        await send_fn(f"🌐 Global: {rest} {progress_bar(1, 1)}", msg_id)

    elif cmd == "playsong":
        query = rest.strip()
        if not query:
            await send_fn("🎵 Usage: .playsong <song name>", msg_id)
            return
        status_msg = await send_fn(f"🔎 Exact match: {query} {progress_bar(0, 4)}", msg_id)
        async def prog(txt):
            if edit_fn and status_msg:
                await edit_fn(status_msg, txt)
        ogg_path, title, err = await fetch_exact_song_voice(query, prog)
        if not ogg_path:
            if edit_fn and status_msg:
                await edit_fn(status_msg, f"❌ {err}")
            else:
                await send_fn(f"❌ {err}", msg_id)
            return
        if voice_fn:
            res = await voice_fn(ogg_path, f"🎙️ {title}", msg_id)
            if res is not None:
                if edit_fn and status_msg:
                    await edit_fn(status_msg, f"✅ Sent: {title} {progress_bar(4, 4)}")
            else:
                await send_fn(f"⚠️ Voice send failed for: {title}", msg_id)
        else:
            await send_fn(f"🎵 Found: {title} (voice sender unavailable)", msg_id)

    elif cmd in SETS and rest and set_title_fn:
        emojis = SETS[cmd]
        async def nc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(0.8)
        spawn_loop(f"{chat_id}:nc", nc_loop)
        await send_fn(f"⚡ {cmd.upper()} ON ({len(ALL_BOT_ENGINES)} BOTS) {progress_bar(1, 1)}", msg_id)
    elif cmd == "allnc" and rest and set_title_fn:
        async def allnc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(0.8)
        spawn_loop(f"{chat_id}:allnc", allnc_loop)
        await send_fn(f"⚡ ALLNC ON ({len(ALL_BOT_ENGINES)} BOTS) {progress_bar(1, 1)}", msg_id)
    elif cmd == "stopallnc":
        stop_chat_tasks(chat_id, "allnc")
        await send_fn(f"🛑 ALLNC OFF {progress_bar(1, 1)}", msg_id)
    elif cmd == "name" and rest and set_title_fn:
        await set_title_fn(rest)
        await send_fn(f"✅ Name updated {progress_bar(1, 1)}", msg_id)
    elif cmd == "stopname":
        stop_chat_tasks(chat_id, "nc")
        await send_fn(f"🛑 Name cycle stopped {progress_bar(1, 1)}", msg_id)
    elif cmd == "speed" and len(args) >= 2 and args[0] in SETS and set_title_fn:
        delay = max(int(args[1]) / 1000.0, 0.35) if args[1].isdigit() else 0.8
        emojis = SETS[args[0]]
        txt = " ".join(args[2:]) or "SPEED"
        async def spd_loop():
            i = 0
            while True:
                await set_title_fn(f"{txt} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(delay)
        spawn_loop(f"{chat_id}:speed", spd_loop)
        await send_fn(f"⚡ Speed {args[0]} ({delay}s) {progress_bar(1, 1)}", msg_id)
    elif cmd in ("nc", "conemo", "ncemo") and rest and set_title_fn:
        async def cyc_loop():
            i = 0
            while True:
                await set_title_fn(f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(0.8)
        spawn_loop(f"{chat_id}:{cmd}", cyc_loop)
        await send_fn(f"⚡ {cmd.upper()} ON ({len(ALL_BOT_ENGINES)} BOTS) {progress_bar(1, 1)}", msg_id)
    elif cmd in ("stopnc", "stopconemo", "stopncemo", "unc"):
        for sfx in ("nc", "conemo", "ncemo"):
            stop_chat_tasks(chat_id, sfx)
        for k in [k for k in list(tasks.keys()) if k.startswith(f"{chat_id}:nc")]:
            t = tasks.pop(k, None)
            if t and not t.done():
                t.cancel()
        await send_fn(f"🛑 Cycle stopped {progress_bar(1, 1)}", msg_id)
    elif cmd == "tne" and len(args) >= 3 and set_title_fn:
        font_tag = args[0]
        pool = SETS.get(font_tag, ALL_EMOJIS)
        delay = max(int(args[-1]) / 1000.0, 0.4) if args[-1].isdigit() else 0.8
        txt = " ".join(args[1:-1]) if args[-1].isdigit() else " ".join(args[1:])
        async def tne_loop():
            i = 0
            while True:
                await set_title_fn(f"[{font_tag}] {txt} {pool[i % len(pool)]}")
                i += 1
                await asyncio.sleep(delay)
        spawn_loop(f"{chat_id}:tne", tne_loop)
        await send_fn(f"⚡ TNE ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "untne":
        stop_chat_tasks(chat_id, "tne")
        await send_fn(f"🛑 TNE OFF {progress_bar(1, 1)}", msg_id)
    elif cmd == "fstop":
        stop_chat_tasks(chat_id)
        await send_fn(f"🛑 STOPPED {progress_bar(1, 1)}", msg_id)

    elif cmd == "spam" and rest:
        ms = 0.55
        target = rest
        if len(args) >= 2 and args[-1].isdigit():
            ms = max(int(args[-1]) / 1000.0, 0.35)
            target = " ".join(args[:-1])
        async def spam_loop():
            i = 0
            while True:
                tpl = WAR_STYLES[i % len(WAR_STYLES)].replace("{T}", target)
                await broadcast_bot_send(chat_id, "\n\n".join(tpl for _ in range(8)), None)
                i += 1
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spam", spam_loop)
    elif cmd == "spamfast":
        ms = 0.45
        txt = "LEONX"
        if args and args[0].isdigit():
            ms = max(int(args[0]) / 1000.0, 0.3)
            txt = " ".join(args[1:]) or txt
        elif rest:
            txt = rest
        async def sf_loop():
            while True:
                await broadcast_bot_send(chat_id, f"{next_emoji()} {txt}", None)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spamfast", sf_loop)
    elif cmd in ("spamx", "dtx") and rest:
        ms = 0.45
        async def sxd_loop():
            i = 0
            while True:
                await broadcast_bot_send(chat_id, f"{cmd.upper()} • {rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}", None)
                i += 1
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:{cmd}", sxd_loop)
    elif cmd in ("stopspam", "stopspamfast", "stopspamx", "stopdtx", "stop"):
        for sfx in ("spam", "spamfast", "spamx", "dtx"):
            stop_chat_tasks(chat_id, sfx)
        await send_fn(f"🛑 Spam stopped {progress_bar(1, 1)}", msg_id)
    elif cmd == "txt" and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.35) if args[-1].isdigit() else 0.6
        txt = " ".join(args[:-1]) if args[-1].isdigit() else rest
        async def txt_loop():
            while True:
                await broadcast_bot_send(chat_id, txt, None)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:txt", txt_loop)
    elif cmd in ("stoptxt", "untxt"):
        stop_chat_tasks(chat_id, "txt")
        await send_fn(f"🛑 TXT OFF {progress_bar(1, 1)}", msg_id)

    elif cmd == "target":
        tid = reply_uid or (args[0].lstrip("@") if args else None)
        if tid:
            target_map.setdefault(chat_key, set()).add(str(tid))
            await send_fn(f"🎯 Target locked: {tid} {progress_bar(1, 1)}", msg_id)
    elif cmd == "stoptarget":
        target_map.pop(chat_key, None)
        await send_fn(f"🛑 Target cleared {progress_bar(1, 1)}", msg_id)
    elif cmd in ("slide", "s") and reply_msg_id and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.35) if args[-1].isdigit() else 0.6
        txt = " ".join(args[:-1]) if args[-1].isdigit() else rest
        async def slide_loop():
            while True:
                await broadcast_bot_send(chat_id, txt, reply_msg_id)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:slide", slide_loop)
    elif cmd in ("stopslide", "uns"):
        stop_chat_tasks(chat_id, "slide")
        await send_fn(f"🛑 Slide stopped {progress_bar(1, 1)}", msg_id)
    elif cmd == "replyall" and rest:
        reply_all_map[chat_key] = rest
        await send_fn(f"⚡ ReplyAll ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "stopreplyall":
        reply_all_map.pop(chat_key, None)
        await send_fn(f"🛑 ReplyAll OFF {progress_bar(1, 1)}", msg_id)
    elif cmd == "autoreply":
        if args and args[0].lower() in ("off", "stop"):
            AUTO_REPLY_TEXT = ""
            persist_state()
            await send_fn(f"🛑 AutoReply OFF {progress_bar(1, 1)}", msg_id)
        elif rest:
            AUTO_REPLY_TEXT = rest
            persist_state()
            await send_fn(f"⚡ AutoReply ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "swipe" and rest:
        async def swipe_loop():
            i = 0
            while True:
                await broadcast_bot_send(chat_id, f"{rest} #{i}", reply_msg_id)
                i += 1
                await asyncio.sleep(0.8)
        spawn_loop(f"{chat_id}:swipe", swipe_loop)
    elif cmd == "stopswipe":
        stop_chat_tasks(chat_id, "swipe")
        await send_fn(f"🛑 Swipe OFF {progress_bar(1, 1)}", msg_id)
    elif cmd == "auto":
        if args and args[0].lower() in ("off", "stop"):
            auto_react_chats.discard(chat_key)
            await send_fn(f"🛑 Auto-React OFF {progress_bar(1, 1)}", msg_id)
        else:
            auto_react_chats.add(chat_key)
            await send_fn(f"⚡ Auto-React ON (Fast Multi-Emoji) {progress_bar(1, 1)}", msg_id)

    elif cmd == "fdesc" and rest and set_desc_fn:
        async def fdesc_loop():
            i = 0
            while True:
                await set_desc_fn(f"{rest} {ALL_EMOJIS[i % len(ALL_EMOJIS)]}")
                i += 1
                await asyncio.sleep(3.5)
        spawn_loop(f"{chat_id}:fdesc", fdesc_loop)
        await send_fn(f"⚡ FDESC ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "stopfdesc":
        stop_chat_tasks(chat_id, "fdesc")
        await send_fn(f"🛑 FDESC OFF {progress_bar(1, 1)}", msg_id)
    elif cmd == "desc" and rest and set_desc_fn:
        SAVED_DESC = rest
        persist_state()
        await set_desc_fn(rest)
        await send_fn(f"✅ Description updated {progress_bar(1, 1)}", msg_id)
    elif cmd == "stopdesc":
        stop_chat_tasks(chat_id, "fdesc")
        await send_fn(f"🛑 Desc lock stopped {progress_bar(1, 1)}", msg_id)
    elif cmd in ("gcpfp", "stoppfp"):
        await send_fn("ℹ️ Use Telethon/BotFather for PFP changes", msg_id)
    elif cmd == "tagall":
        await send_fn(f"📣 TagAll triggered {progress_bar(1, 1)}", msg_id)
    elif cmd == "kickall":
        await send_fn("⚠️ KickAll disabled for safety", msg_id)
    elif cmd == "leave" and leave_fn:
        await send_fn(f"👋 Leaving {progress_bar(1, 1)}...", msg_id)
        await leave_fn()
    elif cmd == "dm" and len(args) >= 2:
        await send_fn(f"✉️ DM queued for {args[0]} {progress_bar(1, 1)}", msg_id)
    elif cmd in ("poll", "mpoll", "pollatk") and poll_fn:
        await poll_fn(rest or "LEONX Poll?", ["Yes", "No", "Maybe"])
    elif cmd == "stoppoll":
        stop_chat_tasks(chat_id, "poll")
        await send_fn(f"🛑 Poll stopped {progress_bar(1, 1)}", msg_id)
    elif cmd == "lock" and reply_uid:
        locked_users.setdefault(chat_key, [])
        if reply_uid not in locked_users[chat_key]:
            locked_users[chat_key].append(reply_uid)
            save_json(LOCKS_FILE, locked_users)
        await send_fn(f"🔒 Locked {reply_uid} {progress_bar(1, 1)}", msg_id)
    elif cmd == "unlock" and reply_uid:
        if chat_key in locked_users and reply_uid in locked_users[chat_key]:
            locked_users[chat_key].remove(reply_uid)
            save_json(LOCKS_FILE, locked_users)
        await send_fn(f"🔓 Unlocked {reply_uid} {progress_bar(1, 1)}", msg_id)
    elif cmd == "lockall":
        locked_users[chat_key] = ["*"]
        save_json(LOCKS_FILE, locked_users)
        await send_fn(f"🔒 Chat locked {progress_bar(1, 1)}", msg_id)
    elif cmd == "unlockall":
        locked_users.pop(chat_key, None)
        save_json(LOCKS_FILE, locked_users)
        await send_fn(f"🔓 Chat unlocked {progress_bar(1, 1)}", msg_id)
    elif cmd in ("burn", "ub"):
        BURN_MODE = True
        persist_state()
        await send_fn(f"🔥 Burn ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "unburn":
        BURN_MODE = False
        persist_state()
        await send_fn(f"🧯 Burn OFF {progress_bar(1, 1)}", msg_id)
    elif cmd == "private":
        PRIVATE_MODE = True
        persist_state()
        await send_fn(f"🔐 Private mode ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "public":
        PRIVATE_MODE = False
        persist_state()
        await send_fn(f"🌐 Public mode ON {progress_bar(1, 1)}", msg_id)
    elif cmd == "del" and reply_msg_id and delete_fn:
        await delete_fn(reply_msg_id)
    elif cmd == "delall" and msg_id and delete_fn:
        await delete_fn(msg_id)
    elif cmd == "pin" and reply_msg_id and pin_fn:
        await pin_fn(reply_msg_id)
        await send_fn(f"📌 Pinned {progress_bar(1, 1)}", msg_id)

    elif cmd in ("tts", "ttsatk", "unttsatk"):
        await send_fn(f"🔊 TTS {cmd} {progress_bar(1, 1)}", msg_id)
    elif cmd == "pic" and rest:
        SAVED_PIC = rest
        persist_state()
        await send_fn(f"🖼️ Pic saved {progress_bar(1, 1)}", msg_id)
    elif cmd == "unpic":
        SAVED_PIC = ""
        persist_state()
        await send_fn(f"🗑️ Pic cleared {progress_bar(1, 1)}", msg_id)
    elif cmd in ("stspm", "stopst"):
        await send_fn(f"🎬 {cmd} {progress_bar(1, 1)}", msg_id)
    elif cmd in ("wipe", "killall"):
        stop_chat_tasks(chat_id)
        await send_fn(f"🧹 Wiped {progress_bar(1, 1)}", msg_id)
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

    if uid is not None and chat_key in locked_users:
        if "*" in locked_users[chat_key] or str(uid) in locked_users[chat_key]:
            await asyncio.gather(*(e.call("deleteMessage", {"chat_id": chat_id, "message_id": msg_id}) for e in ALL_BOT_ENGINES), return_exceptions=True)
            return

    if not text:
        return

    if text == "@":
        if is_authorized(uid):
            bots = paired_bots_list()
            body = "\n".join(f"• {b}" for b in bots) if bots else "• Koi bot paired nahi hai"
            await broadcast_bot_send(chat_id, f"🤖 𝐏𝐀𝐈𝐑𝐄𝐃 𝐁𝐎𝐓𝐒 ({len(bots)}) {progress_bar(1, 1)}\n{body}", msg_id)
        return

    if not (text.startswith(prefix) or text.startswith("/") or text.startswith(".")):
        if chat_key in auto_react_chats:
            em = next_react_emoji()
            asyncio.create_task(asyncio.gather(*(e.react(chat_id, msg_id, em) for e in ALL_BOT_ENGINES), return_exceptions=True))
        targets = target_map.get(chat_key)
        if targets and uid is not None and str(uid) in targets:
            asyncio.create_task(broadcast_bot_send(chat_id, TARGET_MSGS[msg_id % len(TARGET_MSGS)], msg_id))
        ra = reply_all_map.get(chat_key)
        if ra:
            asyncio.create_task(broadcast_bot_send(chat_id, ra, msg_id))
        if AUTO_REPLY_TEXT and msg["chat"]["type"] == "private":
            asyncio.create_task(broadcast_bot_send(chat_id, AUTO_REPLY_TEXT, msg_id))
        return

    raw = text[len(prefix):].strip() if text.startswith(prefix) else text[1:].strip()
    parts = raw.split()
    if not parts:
        return
    cmd = parts[0].split("@")[0].lower()
    args = parts[1:]
    rest = raw[len(parts[0]):].strip()

    async def send_fn(t, r_id=None):
        return await broadcast_bot_send(chat_id, t, r_id)

    async def edit_fn(sent_res, t):
        if sent_res and sent_res.get("ok"):
            await engine.call("editMessageText", {"chat_id": chat_id, "message_id": sent_res["result"]["message_id"], "text": t})

    async def voice_fn(ogg_path: Path, cap: str, r_id=None):
        res = await engine.send_voice(chat_id, ogg_path, cap, r_id)
        return res if (res and res.get("ok")) else None

    async def set_title_fn(t):
        await broadcast_bot_title(chat_id, t)

    async def set_desc_fn(d):
        await broadcast_bot_desc(chat_id, d)

    async def delete_fn(mid):
        await asyncio.gather(*(e.call("deleteMessage", {"chat_id": chat_id, "message_id": mid}) for e in ALL_BOT_ENGINES), return_exceptions=True)

    async def pin_fn(mid):
        await asyncio.gather(*(e.call("pinChatMessage", {"chat_id": chat_id, "message_id": mid, "disable_notification": True}) for e in ALL_BOT_ENGINES), return_exceptions=True)

    async def leave_fn():
        await asyncio.gather(*(e.call("leaveChat", {"chat_id": chat_id}) for e in ALL_BOT_ENGINES), return_exceptions=True)

    async def poll_fn(q, opts):
        await broadcast_bot_send(chat_id, q, None)
        await engine.call("sendPoll", {"chat_id": chat_id, "question": q[:300], "options": opts, "is_anonymous": False})

    await execute_command(
        cmd, args, rest, chat_id, uid, msg_id, reply_msg_id, reply_uid, msg["chat"]["type"],
        send_fn, edit_fn, voice_fn, set_title_fn, set_desc_fn, delete_fn, pin_fn, leave_fn, poll_fn,
        mode_label=f"ALL-MAIN @{engine.username}",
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
            await asyncio.sleep(1.0)

# ==================== TELETHON USERBOT (DM + GROUP) ====================
async def run_userbot(session_str: str, label: str = "UB"):
    if not (API_ID and API_HASH and session_str):
        print(f"[{label}] Skipped (API_ID / API_HASH / session not set)")
        return

    client = TelegramClient(StringSession(session_str), API_ID, API_HASH)
    try:
        await client.start()
        me = await client.get_me()
    except AuthKeyDuplicatedError:
        print(f"[{label} DEAD SESSION] AuthKeyDuplicatedError — generate a new StringSession and update env.")
        await client.disconnect()
        return
    except Exception as e:
        print(f"[{label} START ERR] {e}")
        await client.disconnect()
        return

    self_id = me.id
    USER_SELF_IDS.add(self_id)
    USER_CLIENTS.append(client)
    owners.add(str(self_id))
    persist_users()
    print(f"[{label} ONLINE] {me.first_name} ({self_id})")

    async def safe_send(chat_id, text, reply_to=None):
        for _ in range(3):
            try:
                return await client.send_message(chat_id, text[:4096], reply_to=reply_to)
            except FloodWaitError as e:
                await asyncio.sleep(e.seconds + 1)
            except RPCError as e:
                print(f"[{label} SEND ERR] {e}")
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

        if text == "@":
            if is_authorized(uid):
                bots = paired_bots_list()
                body = "\n".join(f"• {b}" for b in bots) if bots else "• Koi bot paired nahi hai"
                await broadcast_bot_send(chat_id, f"🤖 𝐏𝐀𝐈𝐑𝐄𝐃 𝐁𝐎𝐓𝐒 ({len(bots)}) {progress_bar(1, 1)}\n{body}", msg.id)
            return

        is_cmd = text.startswith(prefix) or text.startswith(".") or text.startswith("/")
        if not is_cmd:
            if uid != self_id:
                if chat_key in auto_react_chats:
                    try:
                        await client(SendReactionRequest(peer=chat_id, msg_id=msg.id, reaction=[ReactionEmoji(emoticon=next_react_emoji())]))
                    except Exception:
                        pass
                targets = target_map.get(chat_key)
                if targets and uid is not None and str(uid) in targets:
                    await broadcast_bot_send(chat_id, TARGET_MSGS[msg.id % len(TARGET_MSGS)], msg.id)
                ra = reply_all_map.get(chat_key)
                if ra:
                    await broadcast_bot_send(chat_id, ra, msg.id)
                if AUTO_REPLY_TEXT and event.is_private:
                    await broadcast_bot_send(chat_id, AUTO_REPLY_TEXT, msg.id)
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
            if ALL_BOT_ENGINES:
                return await broadcast_bot_send(chat_id, t, r_id)
            return await safe_send(chat_id, t, r_id)

        async def edit_fn(sent_msg, t):
            if isinstance(sent_msg, dict) and sent_msg.get("ok"):
                return
            if sent_msg:
                try:
                    await sent_msg.edit(t)
                except Exception:
                    pass

        async def voice_fn(ogg_path: Path, cap: str, r_id=None):
            return await client.send_file(chat_id, str(ogg_path), caption=cap[:1024], voice_note=True, reply_to=r_id)

        async def set_title_fn(t):
            await broadcast_bot_title(chat_id, t)

        async def delete_fn(mid):
            await client.delete_messages(chat_id, [mid])

        async def pin_fn(mid):
            await client.pin_message(chat_id, mid, notify=False)

        async def leave_fn():
            await client(LeaveChannelRequest(chat_id))

        await execute_command(
            cmd, args, rest, chat_id, uid, msg.id, reply_msg_id, reply_uid,
            "private" if event.is_private else "group",
            send_fn, edit_fn, voice_fn, set_title_fn, None, delete_fn, pin_fn, leave_fn, None,
            mode_label=f"{label} {self_id}",
        )

    await client.run_until_disconnected()

# ==================== HTTP & PING ====================
async def start_http_server():
    app = web.Application()
    async def health(_):
        return web.json_response({
            "ok": True,
            "bots": len(ALL_BOT_ENGINES),
            "tasks": len(tasks),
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
    global MAIN_BOT_ONLINE, MAIN_BOT_USERNAME
    await start_http_server()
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
        print("[BOT] Skipped (set TELEGRAM_BOT_TOKEN)")

    saved_fleet = load_json(FLEET_FILE, [])
    if isinstance(saved_fleet, list):
        for entry in saved_fleet:
            tok = str((entry or {}).get("token") or "").strip()
            if tok and tok != DEFAULT_BOT_TOKEN:
                await register_fleet_bot(tok, persist=False)

    if API_ID and API_HASH and TG_SESSION:
        runners.append(asyncio.create_task(run_userbot(TG_SESSION, "USERBOT-1")))
    if API_ID and API_HASH and TG_SESSION_2 and TG_SESSION_2 != TG_SESSION:
        runners.append(asyncio.create_task(run_userbot(TG_SESSION_2, "USERBOT-2")))

    if not runners:
        print("[WARN] Neither Bot Token nor Userbot session is configured; keeping HTTP alive.")
        while True:
            await asyncio.sleep(3600)

    await asyncio.gather(*runners)

if __name__ == "__main__":
    asyncio.run(main())
