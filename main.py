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
from telethon.tl.functions.messages import (
    AddChatUserRequest,
    EditChatTitleRequest,
    ImportChatInviteRequest,
    SendReactionRequest,
)
from telethon.tl.types import ReactionEmoji

# ==================== CONFIG ====================
DEFAULT_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8945057428:AAHVY-U2HaDLjGf3Cj07QHq4g2N46YUV4_E").strip()
DEFAULT_OWNER_ID = os.getenv("OWNER_ID", "8926915578").strip()
DEFAULT_OWNER_ID_2 = os.getenv("OWNER_ID_2", "6746030040").strip()

API_ID = int(os.getenv("API_ID", "34640941").strip() or "0")
API_HASH = os.getenv("API_HASH", "8271ede093e2d7ec0d021872448da126").strip()
TG_SESSION = os.getenv("TG_SESSION", "1BVtsOIwBu1sn0tOlz5HJq2OB7AaleaI4SJxK4BznGe5bcb3rhk-cz32dcZ8I61O4CDvkbdVaPJMbYx3acfVjf3OBiVjwVk8MyLzvx44opN5z1B1h32RNO7dn2v9ooib_ZFboPJAF-z5WhlVdlc3MduojJvdRaUSB1pjlG04K5VMI21YX-69ASS7fuhj2Fa9jqO_FKJoRcDgJPdM4PZQeNvE_SW8KNGM_WwDQw94aK1tbUt3yqOmlKX7A_Az1s08Op_UpucbE-iMS0En5TpfLLQDSnyBHO-kPqQq5kkUFWsNJM5iRSPQpcQiG5qBAGw_2h8nhpKrVXBoW2nXgXAfxr6aw7HNkcAA=").strip()
TG_SESSION_2 = os.getenv("TG_SESSION_2", "1BVtsOMIBu32cnshUEDm2X8fvYc--6MnXpMJd0ZyO1cV5ch1ivoKKyMZbgTxB6B9msUSkoDvy_G3drpIc4Zg6TYor92qI-LI834WkEcgu9ZhKYbQ2e3vNcp3H37wN5BgI15_qXmefzse9qwY2VXyvIBMclxHq7GsYcfTe7unpX5UXPHmGT7nmM4ebn095nJ-R4W8yeZHqjqv1HdnrGFQ6Gj_eirP0fiMIYKDkJnWDCuL-bRD9FNFmTSOhTI7naH7xCUOEGM2sEjardxVoiLq1HkJiuU25E6jZ_SToEfWOSX2Wgy3f-b8r0D5b00CyvSQ9Nfllcp4KRVZPpXtVSDdXN9pyhu44NW8=").strip()

PORT = int(os.getenv("PORT", "3000"))
SELF_URL = (
    os.getenv("RAILWAY_PUBLIC_DOMAIN")
    and f"https://{os.getenv('RAILWAY_PUBLIC_DOMAIN')}"
) or os.getenv("APP_URL") or f"http://127.0.0.1:{PORT}"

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
    "n5": ["🕛", "🕧", "🕐", "🕜", "🕑", "🕝", "🕒", "🕞", "🕓", "🕟", "🕔", "🕠", "🕕", "🕡", "🕖", "🕢", "🕣", "🕘", "🕤", "🕙", "🕥", "🕚", "🕦"],
    "n6": ["❤️", "🧡", "💛", "💚", "💙", "💜", "🤎", "🖤", "🤍", "🩷", "🩵", "🩶", "♥️"],
    "n7": ["💟", "⚛️", "🛐", "🕉️", "☸️", "☮️", "☯️", "☪️", "🪯", "✝️", "☦️", "✡️", "🔯", "🕎", "🆔", "♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓", "⛎"],
    "n8": ["💐", "🌹", "🥀", "🌺", "🌷", "🪷", "🌸", "💮", "🏵️", "🪻", "🌻", "🌼", "🍂", "🍁", "🍄", "🌾", "🌿", "🌱", "🍃", "☘️", "🍀", "🌵", "🌴", "🪾", "🌳", "🌲"],
    "n9": ["🦅", "🕊️", "🦢", "🪿", "🦆", "🐦‍🔥", "🦃", "⚽", "⚾", "🥎", "🏀", "🏐", "🏈", "🏉"],
    "n10": ["🦈", "🐬", "🐋", "🐳", "🐟", "🐠", "🐡", "🦐", "🦞", "🦀", "🦑", "🐙", "🪼", "🦪", "🪸", "🫧"],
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
    "😀 😃 😄 😁 😆 😅 😂 🤣 🥲 🥹 😊 😇 🙂 🙃 😉 😌 😍 🥰 😘 🔥 ⚡ 💥 🐉 👑 🖤 💜 💙 💚 💛 🧡 ❤️ "
    "💀 ☠️ 👻 👽 👾 🤖 🤡 😈 👿 💣 🧨 ⚔️ 🛡️ 🚀 🌟 ✨ 💫 🌊 ❄️ 🌸 🍀 🎯 🏆 💎 🔮 🧿"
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
emoji_cursor = 0
react_cursor = 0
USER_SELF_IDS: set[int] = set()
USER_CLIENTS: list[tuple[str, TelegramClient]] = []
MAIN_ENGINE: "TgBotEngine | None" = None
MAIN_BOT_ONLINE = False
MAIN_BOT_USERNAME = ""
_recent_cmd_keys: dict[str, float] = {}

def is_duplicate_command(dedup_key: str, window_sec: float = 2.5) -> bool:
    now = time.monotonic()
    for k in [k for k, ts in _recent_cmd_keys.items() if now - ts > 15.0]:
        _recent_cmd_keys.pop(k, None)
    prev = _recent_cmd_keys.get(dedup_key)
    if prev is not None and (now - prev) < window_sec:
        return True
    _recent_cmd_keys[dedup_key] = now
    return False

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
    lines = [f"• {k} ({len(SETS[k])}): {' '.join(SETS[k][:6])}" for k in keys]
    return "🔤 𝐅𝐎𝐍𝐓 / 𝐍𝐂 𝐒𝐄𝐓𝐒\n" + "\n".join(lines[:45])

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
    for label, _ in USER_CLIENTS:
        names.append(f"{label} (UB)")
    return names

def format_menu(mode_label: str = "ALL-FLEET") -> str:
    up = int(time.monotonic() - START_TIME)
    bots = paired_bots_list()
    p = prefix
    return (
        f"🐧 ⚡ 𝐋𝐈𝐍𝐔𝐗 𝐌𝐀𝐒𝐓𝐄𝐑 𝐌𝐄𝐍𝐔 ⚡ 🐧\n"
        f"┣━ 🎛️ Prefix: {p}   🤖 Senders: {len(bots)}   ⚙️ Tasks: {len(tasks)}\n"
        f"┗━ 📡 Mode: {mode_label} • {up}s\n"
        f"════════════════════════════════════\n"
        f"▫️ {p}addbot <tok>  ▫️ {p}addbots <t1> <t2>...  ▫️ {p}fleetall  ▫️ @\n"
        f"▫️ {p}f1..{p}f7 <txt>  ▫️ {p}n1..{p}n14 <txt>  ▫️ {p}nc1..{p}nc100 <txt>  ▫️ {p}allnc <txt>\n"
        f"▫️ {p}speed <font> <ms> [txt]  ▫️ {p}tne <font> <nc#> <txt> <ms>  ▫️ {p}fstop\n"
        f"▫️ {p}spam <txt> [ms]  ▫️ {p}spamfast [ms] <txt>  ▫️ {p}spamx <txt>  ▫️ {p}dtx <txt>\n"
        f"▫️ {p}txt <txt> <ms>  ▫️ {p}slide <txt> <ms>  ▫️ {p}stopspam  ▫️ {p}globalstop\n"
        f"▫️ {p}playsong <name>  ▫️ {p}invitegc <gc|link> @u1 @u2..."
    )

# ==================== FAST EXACT YOUTUBE -> VOICE NOTE ====================
def _norm_tokens(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9\u0900-\u097f]+", s.lower()))

def _score_candidate(query: str, entry: dict) -> float:
    title = str(entry.get("title") or "")
    duration = float(entry.get("duration") or 0)
    q_low = query.lower().strip()
    t_low = title.lower()
    score = 120.0 if q_low == t_low else (65.0 if q_low in t_low else 0.0)
    q_toks = _norm_tokens(query)
    t_toks = _norm_tokens(title)
    if q_toks:
        score += (len(q_toks & t_toks) / len(q_toks)) * 50.0
    if 30 <= duration <= 600:
        score += 10.0
    return score

async def _run_cmd(*args: str, timeout: int = 90) -> tuple[int, str, str]:
    proc = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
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
        return None, "", "yt-dlp installed nahi hai."
    query = query.strip()
    if not query:
        return None, "", "Gaane ka naam likho."
    if progress_cb:
        await progress_cb(f"🔎 Searching {progress_bar(1, 4)}...")
    rc, out, err = await _run_cmd(yt_dlp, "--dump-single-json", "--flat-playlist", "--no-warnings", f"ytsearch6:{query}", timeout=25)
    if rc != 0 or not out:
        return None, "", f"Search fail: {err.strip()[:160]}"
    entries = (json.loads(out).get("entries") or [])
    if not entries:
        return None, "", "Song nahi mila."
    best = max(entries, key=lambda e: _score_candidate(query, e))
    best_url = best.get("webpage_url") or best.get("url") or f"https://www.youtube.com/watch?v={best.get('id')}"
    best_title = best.get("title") or query
    safe_key = re.sub(r"[^a-zA-Z0-9_-]+", "_", f"{query}_{best_title}".lower())[:80]
    cached_ogg = MEDIA_DIR / f"{safe_key}.ogg"
    if cached_ogg.exists() and cached_ogg.stat().st_size > 1024:
        return cached_ogg, best_title, ""
    tmp_dir = Path(tempfile.mkdtemp(prefix="song_", dir=str(MEDIA_DIR)))
    rc, _, err = await _run_cmd(yt_dlp, "-f", "bestaudio/best", "--no-playlist", "--no-warnings", "-o", str(tmp_dir / "track.%(ext)s"), best_url, timeout=75)
    downloaded = next((p for p in tmp_dir.iterdir() if p.is_file()), None) if rc == 0 else None
    if not downloaded:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None, best_title, "Download fail."
    if ffmpeg:
        rc, _, err = await _run_cmd(ffmpeg, "-y", "-i", str(downloaded), "-vn", "-c:a", "libopus", "-b:a", "64k", str(cached_ogg), timeout=60)
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return (cached_ogg, best_title, "") if (rc == 0 and cached_ogg.exists()) else (None, best_title, "Encode fail.")
    shutil.rmtree(tmp_dir, ignore_errors=True)
    return None, best_title, "ffmpeg nahi mila."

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
                    return data
            except Exception:
                await asyncio.sleep(0.3)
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

    async def set_title(self, chat_id, title: str) -> bool:
        res = await self.call("setChatTitle", {"chat_id": chat_id, "title": title[:128]})
        return bool(res and res.get("ok"))

    async def set_desc(self, chat_id, desc: str) -> bool:
        res = await self.call("setChatDescription", {"chat_id": chat_id, "description": desc[:255]})
        return bool(res and res.get("ok"))

    async def react(self, chat_id, msg_id: int, emoji: str):
        return await self.call(
            "setMessageReaction",
            {"chat_id": chat_id, "message_id": msg_id, "reaction": [{"type": "emoji", "emoji": emoji}], "is_big": False},
        )

def all_bot_engines() -> list[TgBotEngine]:
    engines = []
    if MAIN_ENGINE and MAIN_BOT_ONLINE:
        engines.append(MAIN_ENGINE)
    for eng in fleet_engines.values():
        if eng not in engines:
            engines.append(eng)
    return engines

async def broadcast_send(chat_id, text: str, reply_to: int | None = None):
    coros = []
    for eng in all_bot_engines():
        coros.append(eng.send(chat_id, text, reply_to))
    for label, client in USER_CLIENTS:
        async def _ub_send(c=client, lbl=label):
            try:
                await c.send_message(chat_id, text[:4096], reply_to=reply_to)
            except FloodWaitError as e:
                await asyncio.sleep(min(e.seconds + 1, 5))
            except Exception as e:
                print(f"[{lbl} BROADCAST ERR] {e}")
        coros.append(_ub_send())
    if coros:
        await asyncio.gather(*coros, return_exceptions=True)

async def broadcast_title(chat_id, title: str) -> tuple[int, int]:
    """Tries setChatTitle on ALL bots (admin or non-admin) + EditTitleRequest on ALL userbots."""
    ok_count = 0
    total = 0
    tasks_list = []

    for eng in all_bot_engines():
        total += 1
        tasks_list.append(("bot", eng.username or "bot", eng.set_title(chat_id, title)))

    for label, client in USER_CLIENTS:
        total += 1
        async def _ub_title(c=client, lbl=label):
            try:
                ent = await c.get_entity(chat_id)
                if getattr(ent, "megagroup", False) or getattr(ent, "broadcast", False) or hasattr(ent, "channels"):
                    await c(EditTitleRequest(channel=ent, title=title[:128]))
                else:
                    await c(EditChatTitleRequest(chat_id=getattr(ent, "id", chat_id), title=title[:128]))
                return True
            except Exception:
                return False
        tasks_list.append(("ub", label, _ub_title()))

    results = await asyncio.gather(*(t[2] for t in tasks_list), return_exceptions=True)
    for r in results:
        if r is True:
            ok_count += 1
    return ok_count, total

async def broadcast_desc(chat_id, desc: str) -> int:
    ok = 0
    for eng in all_bot_engines():
        if await eng.set_desc(chat_id, desc):
            ok += 1
    return ok

def extract_bot_tokens(raw_text: str) -> list[str]:
    matches = re.findall(r"\b\d{6,12}:[A-Za-z0-9_-]{20,}\b", raw_text)
    seen = set()
    out = []
    for tok in matches:
        t = tok.strip()
        if t not in seen and t != DEFAULT_BOT_TOKEN:
            seen.add(t)
            out.append(t)
    return out

async def register_fleet_bot(token: str, persist: bool = True) -> tuple[bool, str]:
    tok = token.strip()
    if ":" not in tok or tok == "0000":
        return False, "⚠️ Valid bot token do"
    if tok in fleet_engines:
        eng = fleet_engines[tok]
        return True, f"🤖 Already paired: @{eng.username}"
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
    return True, f"🤖 Paired: @{eng.username}"

async def register_fleet_bots_bulk(tokens: list[str], progress_cb=None) -> str:
    if not tokens:
        return "⚠️ Koi valid bot token nahi mila. Usage: .addbots <tok1> <tok2> ..."
    ok_list, fail_list = [], []
    total = len(tokens)
    for idx, tok in enumerate(tokens, start=1):
        success, info = await register_fleet_bot(tok, persist=False)
        if success:
            ok_list.append(info.replace("🤖 Paired: ", ""))
        else:
            fail_list.append(f"{tok[:10]}...")
        if progress_cb and (idx == total or idx % 2 == 0):
            await progress_cb(f"🤖 Pairing {progress_bar(idx, total)} ({idx}/{total})")
    persist_fleet()
    return f"✅ Done {progress_bar(total, total)}\nPaired ({len(ok_list)}): {', '.join(ok_list) or 'none'}\nFailed ({len(fail_list)}): {', '.join(fail_list) or 'none'}"

async def bulk_invite_usernames(target_chat: str, usernames: list[str], progress_cb=None) -> str:
    if not USER_CLIENTS:
        return "❌ Userbot online nahi hai."
    clean_users = [u.lstrip("@").strip() for u in usernames if u.strip()]
    if not clean_users:
        return "❌ Username do."
    client = USER_CLIENTS[0][1]
    entity = await client.get_entity(int(target_chat) if re.fullmatch(r"-?\d+", target_chat) else target_chat)
    ok_list, fail_list = [], []
    for idx, uname in enumerate(clean_users, start=1):
        try:
            u_ent = await client.get_entity(uname)
            try:
                await client(InviteToChannelRequest(entity, [u_ent]))
            except Exception:
                await client(AddChatUserRequest(entity.id, u_ent, fwd_limit=5))
            ok_list.append(f"@{uname}")
        except Exception as e:
            fail_list.append(f"@{uname} ({str(e)[:30]})")
        if progress_cb and (idx == len(clean_users) or idx % 2 == 0):
            await progress_cb(f"👥 Inviting {progress_bar(idx, len(clean_users))}")
        await asyncio.sleep(0.8)
    return f"✅ Added: {', '.join(ok_list) or 'none'}\nFailed: {', '.join(fail_list) or 'none'}"

# ==================== COMMAND EXECUTOR ====================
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
    delete_fn=None,
    pin_fn=None,
    leave_fn=None,
    poll_fn=None,
    mode_label: str = "ALL-FLEET",
):
    global prefix, BOT_ENABLED, AUTO_REPLY_TEXT, BURN_MODE, PRIVATE_MODE, SAVED_PIC, SAVED_DESC
    chat_key = str(chat_id)

    if cmd == "admin" and chat_type == "private" and uid is not None:
        owners.add(str(uid))
        persist_users()
        await send_fn(f"👑 Owner granted: {uid}", msg_id)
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
    elif cmd in ("@", "fleet", "fleetall", "bots"):
        bots = paired_bots_list()
        body = "\n".join(f"• {b}" for b in bots) if bots else "• Koi bot/UB paired nahi hai"
        await send_fn(f"🤖 𝐀𝐂𝐓𝐈𝐕𝐄 𝐒𝐄𝐍𝐃𝐄𝐑𝐒 ({len(bots)})\n{body}", msg_id)
    elif cmd == "fonts":
        await send_fn(format_fonts_list(), msg_id)
    elif cmd == "ping":
        t0 = time.monotonic()
        sent = await send_fn("⚡ Measuring...", msg_id)
        rtt = int((time.monotonic() - t0) * 1000)
        if edit_fn and sent:
            await edit_fn(sent, f"⚡ PING: {rtt}ms | Senders: {len(paired_bots_list())} | Tasks: {len(tasks)}")
    elif cmd == "pre" and args and is_owner_only(uid):
        prefix = args[0]
        save_json(PREFIX_FILE, {"prefix": prefix})
        await send_fn(f"✅ Prefix: {prefix}", msg_id)
    elif cmd == "addbot" and args and is_owner_only(uid):
        st = await send_fn("🤖 Pairing bot...", msg_id)
        _, msg_txt = await register_fleet_bot(args[0].strip(), persist=True)
        if edit_fn and st:
            await edit_fn(st, msg_txt)
    elif cmd in ("addbots", "pairbots", "bulkbot") and is_owner_only(uid):
        tokens = extract_bot_tokens(rest)
        st = await send_fn(f"🤖 Pairing {len(tokens)} bots...", msg_id)
        async def prog(txt):
            if edit_fn and st:
                await edit_fn(st, txt)
        report = await register_fleet_bots_bulk(tokens, prog)
        if edit_fn and st:
            await edit_fn(st, report)
    elif cmd in ("invitegc", "addmany") and is_owner_only(uid):
        if len(args) < 2:
            await send_fn("👥 Usage: .invitegc <gc_id|link|@gc> @bot1 @bot2 ...", msg_id)
            return
        usernames = re.findall(r"@?[A-Za-z0-9_]{3,}", " ".join(args[1:]))
        st = await send_fn(f"👥 Inviting {len(usernames)}...", msg_id)
        async def prog(txt):
            if edit_fn and st:
                await edit_fn(st, txt)
        report = await bulk_invite_usernames(args[0], usernames, prog)
        if edit_fn and st:
            await edit_fn(st, report)

    elif cmd == "playsong":
        if not rest.strip():
            await send_fn("🎵 Usage: .playsong <song name>", msg_id)
            return
        st = await send_fn(f"🔎 Searching: {rest.strip()}...", msg_id)
        ogg_path, title, err = await fetch_exact_song_voice(rest.strip())
        if not ogg_path:
            if edit_fn and st:
                await edit_fn(st, f"❌ {err}")
            return
        if voice_fn:
            await voice_fn(ogg_path, f"🎙️ {title}", msg_id)
        if edit_fn and st:
            await edit_fn(st, f"✅ Sent: {title}")

    # -------- NAME CHANGE (ALL BOTS + USERBOTS TRY) --------
    elif cmd in SETS and rest:
        emojis = SETS[cmd]
        ok, total = await broadcast_title(chat_id, f"{rest} {emojis[0]}")
        async def nc_loop():
            i = 0
            while True:
                em = emojis[i % len(emojis)] if i % 2 == 0 else next_emoji()
                await broadcast_title(chat_id, f"{rest} {em}")
                i += 1
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:nc", nc_loop())
        await send_fn(f"⚡ {cmd.upper()} ON (Title OK: {ok}/{total} senders; non-admins skipped)", msg_id)

    elif cmd == "allnc" and rest:
        ok, total = await broadcast_title(chat_id, f"{rest} {next_emoji()}")
        async def allnc_loop():
            while True:
                await broadcast_title(chat_id, f"{rest} {next_emoji()}")
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:allnc", allnc_loop())
        await send_fn(f"⚡ ALLNC ON (Title OK: {ok}/{total})", msg_id)

    elif cmd == "name" and rest:
        ok, total = await broadcast_title(chat_id, rest)
        await send_fn(f"✅ Name updated ({ok}/{total} senders)", msg_id)

    elif cmd == "speed" and len(args) >= 2 and args[0] in SETS:
        delay = max(int(args[1]) / 1000.0, 0.5) if args[1].isdigit() else 1.5
        emojis = SETS[args[0]]
        txt = " ".join(args[2:]) or "SPEED"
        async def spd_loop():
            i = 0
            while True:
                await broadcast_title(chat_id, f"{txt} {emojis[i % len(emojis)]}")
                i += 1
                await asyncio.sleep(delay)
        spawn_loop(f"{chat_id}:speed", spd_loop())
        await send_fn(f"⚡ Speed {args[0]} ({delay}s) ON", msg_id)

    elif cmd in ("nc", "conemo", "ncemo") and rest:
        async def cyc_loop():
            while True:
                await broadcast_title(chat_id, f"{rest} {next_emoji()}")
                await asyncio.sleep(1.5)
        spawn_loop(f"{chat_id}:{cmd}", cyc_loop())
        await send_fn(f"⚡ {cmd.upper()} ON", msg_id)

    elif cmd == "tne" and len(args) >= 3:
        font_tag = args[0]
        pool = SETS.get(font_tag, ALL_EMOJIS)
        delay = max(int(args[-1]) / 1000.0, 0.6) if args[-1].isdigit() else 1.5
        txt = " ".join(args[1:-1]) if args[-1].isdigit() else " ".join(args[1:])
        async def tne_loop():
            i = 0
            while True:
                await broadcast_title(chat_id, f"[{font_tag}] {txt} {pool[i % len(pool)]}")
                i += 1
                await asyncio.sleep(delay)
        spawn_loop(f"{chat_id}:tne", tne_loop())
        await send_fn("⚡ TNE ON", msg_id)

    elif cmd in ("fstop", "stopname", "stopallnc", "stopnc", "unc", "untne"):
        stop_chat_tasks(chat_id, None if cmd == "fstop" else cmd.replace("stop", "").replace("un", ""))
        await send_fn(f"🛑 {cmd.upper()} DONE", msg_id)

    # -------- MASS MESSAGE / SPAM (ALL BOTS + USERBOTS) --------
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
                await broadcast_send(chat_id, "\n\n".join(tpl for _ in range(6)), None)
                i += 1
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spam", spam_loop())
        await send_fn(f"💣 SPAM ALL-FLEET ON ({len(paired_bots_list())} senders)", msg_id)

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
                await broadcast_send(chat_id, f"{next_emoji()} {txt}", None)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:spamfast", sf_loop())
        await send_fn(f"⚡ SPAMFAST ALL-FLEET ON ({len(paired_bots_list())} senders)", msg_id)

    elif cmd in ("spamx", "dtx") and rest:
        async def sxd_loop():
            while True:
                await broadcast_send(chat_id, f"{cmd.upper()} • {rest} {next_emoji()}", None)
                await asyncio.sleep(0.8)
        spawn_loop(f"{chat_id}:{cmd}", sxd_loop())
        await send_fn(f"💣 {cmd.upper()} ALL-FLEET ON", msg_id)

    elif cmd == "txt" and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.6) if args[-1].isdigit() else 1.0
        txt = " ".join(args[:-1]) if args[-1].isdigit() else rest
        async def txt_loop():
            while True:
                await broadcast_send(chat_id, txt, None)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:txt", txt_loop())
        await send_fn("💣 TXT ALL-FLEET ON", msg_id)

    elif cmd in ("slide", "s") and reply_msg_id and len(args) >= 2:
        ms = max(int(args[-1]) / 1000.0, 0.6) if args[-1].isdigit() else 1.0
        txt = " ".join(args[:-1]) if args[-1].isdigit() else rest
        async def slide_loop():
            while True:
                await broadcast_send(chat_id, txt, reply_msg_id)
                await asyncio.sleep(ms)
        spawn_loop(f"{chat_id}:slide", slide_loop())
        await send_fn("🎯 SLIDE ALL-FLEET ON", msg_id)

    elif cmd in ("stopspam", "stopspamfast", "stopspamx", "stopdtx", "stoptxt", "stopslide", "stop"):
        for sfx in ("spam", "spamfast", "spamx", "dtx", "txt", "slide"):
            stop_chat_tasks(chat_id, sfx)
        await send_fn("🛑 Mass spam stopped", msg_id)

    elif cmd == "target":
        tid = reply_uid or (args[0].lstrip("@") if args else None)
        if tid:
            target_map.setdefault(chat_key, set()).add(str(tid))
            await send_fn(f"🎯 Target locked: {tid}", msg_id)
    elif cmd == "stoptarget":
        target_map.pop(chat_key, None)
        await send_fn("🛑 Target cleared", msg_id)

    elif cmd == "auto":
        if args and args[0].lower() in ("off", "stop"):
            auto_react_chats.discard(chat_key)
            await send_fn("🛑 Auto-React OFF", msg_id)
        else:
            auto_react_chats.add(chat_key)
            await send_fn("⚡ Auto-React ON", msg_id)

    elif cmd == "fdesc" and rest:
        async def fdesc_loop():
            while True:
                await broadcast_desc(chat_id, f"{rest} {next_emoji()}")
                await asyncio.sleep(5.0)
        spawn_loop(f"{chat_id}:fdesc", fdesc_loop())
        await send_fn("⚡ FDESC ON", msg_id)
    elif cmd in ("stopfdesc", "stopdesc"):
        stop_chat_tasks(chat_id, "fdesc")
        await send_fn("🛑 FDESC OFF", msg_id)

    elif cmd == "leave" and leave_fn:
        await leave_fn()
    elif cmd == "pin" and reply_msg_id and pin_fn:
        await pin_fn(reply_msg_id)
    elif cmd == "del" and reply_msg_id and delete_fn:
        await delete_fn(reply_msg_id)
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

# ==================== BOT POLLING ====================
async def handle_bot_message(engine: TgBotEngine, msg: dict):
    chat_id = msg["chat"]["id"]
    chat_key = str(chat_id)
    uid = (msg.get("from") or {}).get("id")
    msg_id = msg["message_id"]
    text = (msg.get("text") or msg.get("caption") or "").strip()
    reply = msg.get("reply_to_message") or {}
    reply_msg_id = reply.get("message_id")
    reply_uid = str((reply.get("from") or {}).get("id") or "") or None

    if not text:
        return
    if not (text.startswith(prefix) or text.startswith("/") or text.startswith(".")):
        if chat_key in auto_react_chats:
            asyncio.create_task(engine.react(chat_id, msg_id, next_react_emoji()))
        targets = target_map.get(chat_key)
        if targets and uid is not None and str(uid) in targets:
            asyncio.create_task(broadcast_send(chat_id, TARGET_MSGS[msg_id % len(TARGET_MSGS)], msg_id))
        return

    if is_duplicate_command(f"{chat_id}:{msg_id}:{text}"):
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

    async def voice_fn(ogg_path: Path, cap: str, r_id=None):
        return await engine.send_voice(chat_id, ogg_path, cap, r_id)

    async def delete_fn(mid):
        await engine.call("deleteMessage", {"chat_id": chat_id, "message_id": mid})

    async def pin_fn(mid):
        await engine.call("pinChatMessage", {"chat_id": chat_id, "message_id": mid, "disable_notification": True})

    async def leave_fn():
        await engine.call("leaveChat", {"chat_id": chat_id})

    await execute_command(
        cmd, args, rest, chat_id, uid, msg_id, reply_msg_id, reply_uid, msg["chat"]["type"],
        send_fn, edit_fn, voice_fn, delete_fn, pin_fn, leave_fn, None, mode_label=f"BOT @{engine.username}",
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

# ==================== TELETHON USERBOT ====================
async def run_userbot(session_str: str, label: str = "UB"):
    if not (API_ID and API_HASH and session_str):
        return
    client = TelegramClient(StringSession(session_str), API_ID, API_HASH)
    await client.start()
    me = await client.get_me()
    USER_SELF_IDS.add(me.id)
    USER_CLIENTS.append((label, client))
    owners.add(str(me.id))
    persist_users()
    print(f"[{label} ONLINE] {me.first_name} ({me.id})")

    @client.on(events.NewMessage())
    async def on_msg(event: events.NewMessage.Event):
        msg = event.message
        chat_id = event.chat_id
        chat_key = str(chat_id)
        uid = event.sender_id
        text = (msg.raw_text or "").strip()
        if not text:
            return
        if not (text.startswith(prefix) or text.startswith(".") or text.startswith("/")):
            if uid != me.id and chat_key in auto_react_chats:
                try:
                    await client(SendReactionRequest(peer=chat_id, msg_id=msg.id, reaction=[ReactionEmoji(emoticon=next_react_emoji())]))
                except Exception:
                    pass
            return

        if is_duplicate_command(f"{chat_id}:{msg.id}:{text}"):
            return

        raw = text[len(prefix):].strip() if text.startswith(prefix) else text[1:].strip()
        parts = raw.split()
        if not parts:
            return
        cmd = parts[0].split("@")[0].lower()
        args = parts[1:]
        rest = raw[len(parts[0]):].strip()
        reply_obj = await msg.get_reply_message() if msg.is_reply else None

        async def send_fn(t, r_id=None):
            return await client.send_message(chat_id, t[:4096], reply_to=r_id)

        async def edit_fn(sent_msg, t):
            if sent_msg:
                try:
                    await sent_msg.edit(t)
                except Exception:
                    pass

        async def voice_fn(ogg_path: Path, cap: str, r_id=None):
            return await client.send_file(chat_id, str(ogg_path), caption=cap[:1024], voice_note=True, reply_to=r_id)

        async def delete_fn(mid):
            await client.delete_messages(chat_id, [mid])

        async def pin_fn(mid):
            await client.pin_message(chat_id, mid, notify=False)

        async def leave_fn():
            await client(LeaveChannelRequest(chat_id))

        await execute_command(
            cmd, args, rest, chat_id, uid, msg.id,
            reply_obj.id if reply_obj else None,
            str(reply_obj.sender_id) if (reply_obj and reply_obj.sender_id) else None,
            "private" if event.is_private else "group",
            send_fn, edit_fn, voice_fn, delete_fn, pin_fn, leave_fn, None, mode_label=f"{label} {me.id}",
        )

    await client.run_until_disconnected()

# ==================== HTTP & PING ====================
async def start_http_server():
    app = web.Application()
    async def health(_):
        return web.json_response({"ok": True, "uptime_sec": int(time.monotonic() - START_TIME), "senders": paired_bots_list()})
    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()

async def ping_worker(label: str, interval_sec: int, setter):
    async with ClientSession(timeout=ClientTimeout(total=10)) as s:
        while True:
            try:
                async with s.get(SELF_URL) as r:
                    setter({"ok": r.status == 200, "status": r.status})
            except Exception as e:
                setter({"ok": False, "err": str(e)})
            await asyncio.sleep(interval_sec)

async def main():
    global MAIN_ENGINE, MAIN_BOT_ONLINE, MAIN_BOT_USERNAME
    await start_http_server()
    asyncio.create_task(ping_worker("PING-3M", 180, lambda v: globals().__setitem__("last_ping_3m", v)))
    asyncio.create_task(ping_worker("PING-5M", 300, lambda v: globals().__setitem__("last_ping_5m", v)))

    runners = []
    if DEFAULT_BOT_TOKEN and DEFAULT_BOT_TOKEN != "0000" and ":" in DEFAULT_BOT_TOKEN:
        engine = TgBotEngine(DEFAULT_BOT_TOKEN)
        if await engine.start():
            MAIN_ENGINE = engine
            MAIN_BOT_ONLINE = True
            MAIN_BOT_USERNAME = engine.username
            runners.append(asyncio.create_task(poll_updates(engine)))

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
        while True:
            await asyncio.sleep(3600)
    await asyncio.gather(*runners)

if __name__ == "__main__":
    asyncio.run(main())
