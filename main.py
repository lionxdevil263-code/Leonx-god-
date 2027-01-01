# ==============================================================================
#  Anaya_2.py — Multi-Bot + Telethon Selfbot | Render Auto-Ping Edition
# ==============================================================================

import os
import io
import sys
import json
import time
import random
import asyncio
import logging
from datetime import datetime
import pytz

from aiohttp import web, ClientSession
import telegram
from telegram import Update
from telegram.error import RetryAfter, Conflict
from telegram.ext import Application, CommandHandler, ContextTypes

from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.tl.functions.messages import (
    ImportChatInviteRequest,
    SendReactionRequest,
    EditChatTitleRequest,
)
from telethon.tl.functions.channels import (
    JoinChannelRequest,
    InviteToChannelRequest,
    EditAdminRequest,
    EditTitleRequest,
)
from telethon.tl.types import ChatAdminRights, ReactionEmoji

# ==============================================================================
#  MANUAL CONFIG (EDIT DIRECTLY — NO input() FOR RENDER)
# ==============================================================================
NOT_SUDO_MSG = """𝐁ᴏʟ #𝐀ɴᴀʏᴀ ~!!~ 𝐁ʜɢᴡᴀɴ 𝐇ʏ 𝐅ʀ 𝐒ᴜᴅᴏ 𝐌𝐢ɪʟᴇɢᴀ 🎀 """
OWNER = "Obera"
MENU_TITAL = """𝐏ᴏᴡᴇʀ 𝐁ʏ : 𓆩#𝐀ɴᴀʏᴀ ~!!"""

OWNER_ID = int(os.getenv("OWNER_ID", "8926915578"))
CHAT_ID = None
BOT_ID = os.getenv("BOT_ID", "9151194023")

# Telegram API & Userbot (Self-Use) credentials — fill directly or via Render Env
API_ID = int(os.getenv("API_ID", "34640941"))          # e.g. 12345678
API_HASH = os.getenv("API_HASH", "8271ede093e2d7ec0d021872448da126")            # e.g. "0123456789abcdef..."
TG_SESSION = os.getenv("TG_SESSION", "")        # Telethon StringSession

# Render Keep-Alive / Auto-Ping
RENDER_URL = os.getenv("RENDER_URL", "")        # e.g. "https://your-app.onrender.com"
PING_INTERVAL = int(os.getenv("PING_INTERVAL", "90"))  # 60-120s recommended
PORT = int(os.getenv("PORT", "8080"))

PREFIX_FILE = "anaya_prefix.json"
DEFAULT_PREFIX = "."

TOKENS = [
    "9151194023:AAHh7ZTgGwYZkctJrCHg0qdfkOE1QdyY9n8"
]

# ==============================================================================
#  EMOJI SETS & POOL
# ==============================================================================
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
    "n8": ["💐", "🌹", "🥀", "🌺", "🌷", "🪷", "🌸", "💮", "🏵️", "🪻", "🌻", "🌼", "🍂", "🍁", "🍄", "🌾", "🌿", "🌱", "🍃", "☘️", "🍀", "🌵", "🌴", "🌳", "🌲"],
    "n9": ["🦅", "🕊️", "🦢", "🪿", "🦆", "🐦‍🔥", "🦃", "⚽", "⚾", "🥎", "🏀", "🏐", "🏈", "🏉"],
    "n10": ["🦈", "🐬", "🐋", "🐳", "🐟", "🐠", "🐡", "🦐", "🦞", "🦀", "🦑", "🐙", "🦪", "🪸", "🫧"],
    "n11": ["🚀", "✈️", "🛫", "🛬", "🛩️", "🕋", "🏙️", "🌆", "🌇", "🌃", "🌉", "🌁", "🗾", "🗺️"],
    "n12": ["🔮", "🧿", "🪬", "📿", "🏺", "⚱️", "⚰️", "🪦", "🚬", "💣", "🪤", "📜", "⚔️", "🗡️", "🛡️", "🗝️", "🔑", "🔐", "🔏", "🔒", "🔓"],
    "n13": ["🪓", "🪝", "🧲", "🗜️", "🔩", "🪛", "🪚", "🔧", "🔨", "🛠️", "⚒️", "⛏️", "⚙️", "⛓️‍💥", "🔗", "⛓️", "📎", "🖇️", "✂️", "📏", "📐"],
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
    "👋 🤚 🖐 ✋ 🖖 👌 🤌 🤏 ✌️ 🤞 🤟 🤘 🤙 👈 👉 👆 👇 👍 👎 ✊ 👊 🤛 🤜 👏 🙌 🫶 👐 🤦 💁 🙋 🙇 🤷 💆 💇 🚶 🏃 💃 🕺 👯 🧖 🧗 🏇 ⛷ 🏂 🏌️ 🏄 🚣 🏊 🚴 🚵 🤸 🤼 🤽 🤾 🤹 💅 🤳 💪 🦵 🦶 👂 🦻 👃 🧠 🫀 🫁 🦷 🦴 👀 👁 👅 👄 💋 🩸 🤝 🫱🏻‍🫲🏼 🫱🏼‍🫲🏽 🫱🏽‍🫲🏾 🫱🏾‍🫲🏿 🫶🏻 🫶🏼 🫶🏽 🫶🏾 🫶🏿 🫂 "
    "❤️ 🧡 💛 💚 💙 💜 🖤 🤍 🤎 🩷 🩵 🩶 🔥 ⚡ ✨ 🌟 🌙 🌊 🌸 🌹 🦋 👑 ⚔️ 🏆 🎯 💎 🔱 🚀 ✈️ 🚁 🚂 🚗 🏍️ ⚓ 🧿 🔮 🎀 🏴 🚩"
)

def build_emoji_pool():
    pool = []
    seen = set()
    for arr in SETS.values():
        for e in arr:
            e = e.strip()
            if e and e not in seen:
                seen.add(e)
                pool.append(e)
    for e in EXTRA_EMOJIS_RAW.split():
        e = e.strip()
        if e and e not in seen:
            seen.add(e)
            pool.append(e)
    return pool or ["🔥", "⚡", "✨", "❤️", "😂"]

ALL_EMOJI_POOL = build_emoji_pool()

# ==============================================================================
#  PREFIX & STATE
# ==============================================================================
def load_prefix():
    if os.path.exists(PREFIX_FILE):
        try:
            with open(PREFIX_FILE, "r") as f:
                return json.load(f).get("prefix", DEFAULT_PREFIX)
        except Exception:
            pass
    return DEFAULT_PREFIX

def save_prefix(p):
    with open(PREFIX_FILE, "w") as f:
        json.dump({"prefix": p}, f)

CURRENT_PREFIX = load_prefix()

MENU_FILE = "nullx_menu.json"
MENU_MEDIA = {"type": None, "file_ids": {}}

def load_menu_media():
    if os.path.exists(MENU_FILE):
        try:
            with open(MENU_FILE) as f:
                data = json.load(f)
                MENU_MEDIA["type"] = data.get("type")
                MENU_MEDIA["file_ids"] = data.get("file_ids", {})
        except Exception:
            pass

def save_menu_media():
    with open(MENU_FILE, "w") as f:
        json.dump(MENU_MEDIA, f)

load_menu_media()
START_TIME = time.monotonic()

OWNER_FILE = "owner.json"
def load_owner():
    if os.path.exists(OWNER_FILE):
        try:
            with open(OWNER_FILE, "r") as f:
                return int(json.load(f)["owner"])
        except Exception:
            pass
    return OWNER_ID

OWNER_ID = load_owner()

SUDO_FILE = "null_sudo.json"
def load_sudo():
    if os.path.exists(SUDO_FILE):
        try:
            with open(SUDO_FILE, "r") as f:
                return set(int(x) for x in json.load(f))
        except Exception:
            pass
    return set()

SUDO_USERS = load_sudo()

def save_sudo():
    with open(SUDO_FILE, "w") as f:
        json.dump(list(SUDO_USERS), f)

def save_owner(new_owner_id):
    global OWNER_ID
    OWNER_ID = int(new_owner_id)
    with open(OWNER_FILE, "w") as f:
        json.dump({"owner": OWNER_ID}, f, indent=4)

apps = []
bots = []
BOT_STATUS = {}
INDIA_TZ = pytz.timezone("Asia/Kolkata")
GLOBAL_DELAY = 0.05

nc_tasks = {}
mass_tasks = {}
replyr_tasks = {}
pfp_tasks = {}
auto_tasks = {}
chat_pfps = {}
user_client = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("Anaya2")

# ==============================================================================
#  CLEAN MENU BUILDER
# ==============================================================================
def build_clean_menu(prefix: str = CURRENT_PREFIX) -> str:
    ub_state = "Online" if user_client else "Off (No TG_SESSION)"
    return (
        f"╔══════════════════════════════╗\n"
        f"║  {MENU_TITAL}\n"
        f"║  Owner : <code>{OWNER_ID}</code> ({OWNER})\n"
        f"╚══════════════════════════════╝\n\n"
        f"📊 <b>Live Status</b>\n"
        f"• Bots Online : <code>{len(bots)}</code>\n"
        f"• Selfbot     : <code>{ub_state}</code>\n"
        f"• Prefix      : <code>{prefix}</code>\n"
        f"• Emoji Pool  : <code>{len(ALL_EMOJI_POOL)}</code>\n\n"
        f"🤖 <b>Bot API Commands (GC &amp; DM)</b>\n"
        f"• /start, /menu, /ping, /uptime\n"
        f"• /auto [text] | /stopauto\n"
        f"• /mass &lt;text&gt; | /nc &lt;text&gt;\n"
        f"• /addbots &lt;tok1&gt; ... | /adminmake\n"
        f"• /pauseall | /addsudo | /changeowner\n\n"
        f"👤 <b>Selfbot Commands (GC &amp; DM)</b>\n"
        f"• {prefix}menu, {prefix}ping, {prefix}uptime\n"
        f"• {prefix}prefix &lt;sym&gt;\n"
        f"• {prefix}auto [text] | {prefix}stopauto\n"
        f"• {prefix}mass, {prefix}tmass, {prefix}smass, {prefix}lmass\n"
        f"• {prefix}nc &lt;text&gt; | {prefix}invitegc &lt;link&gt;\n"
        f"• {prefix}adminmake | {prefix}addbots &lt;tok1&gt; ...\n"
        f"• {prefix}pauseall | {prefix}stop"
    )

# ==============================================================================
#  RENDER WEB SERVER & AUTO-PING
# ==============================================================================
async def handle_health(request):
    uptime_s = int(time.monotonic() - START_TIME)
    return web.Response(
        text=f"Anaya_2 Alive | Bots: {len(bots)} | Prefix: {CURRENT_PREFIX} | Uptime: {uptime_s}s",
        status=200
    )

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_health)
    app.router.add_get("/health", handle_health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logger.info(f"🌐 Keep-alive server on 0.0.0.0:{PORT}")

async def auto_ping_loop():
    target = RENDER_URL.strip() or f"http://127.0.0.1:{PORT}"
    async with ClientSession() as session:
        while True:
            try:
                async with session.get(target, timeout=10) as resp:
                    logger.info(f"🏓 Auto-Ping [{resp.status}] -> {target}")
            except Exception as e:
                logger.warning(f"⚠️ Auto-Ping error: {e}")
            await asyncio.sleep(PING_INTERVAL)

# ==============================================================================
#  AUTH HELPERS
# ==============================================================================
def is_owner_or_sudo(uid):
    return uid == OWNER_ID or uid in load_sudo()

def owner_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id == OWNER_ID:
            return await func(update, context)
        await update.message.reply_text(f"𝐓ʜɪꜱ 𝐂ᴏᴍᴍɴᴅꜱ ᴏ𝐍ʟʏ ᴜꜱᴇ 𝐎ᴡɴᴇʀ\n\n𝐎ᴡɴᴇʀ : {OWNER_ID}")
    return wrapper

def sudo_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if is_owner_or_sudo(update.effective_user.id):
            return await func(update, context)
        await update.message.reply_text(NOT_SUDO_MSG)
    return wrapper

# ==============================================================================
#  MEDIA & AUTO LOOPS
# ==============================================================================
async def _do_send_media(bot, chat_id, typ, fid, caption=None, parse_mode=None):
    kwargs = {}
    if caption:
        kwargs["caption"] = caption
        kwargs["parse_mode"] = parse_mode
    try:
        if typ == "photo":
            await bot.send_photo(chat_id, fid, **kwargs)
        elif typ == "video":
            await bot.send_video(chat_id, fid, supports_streaming=True, **kwargs)
        elif typ == "animation":
            await bot.send_animation(chat_id, fid, **kwargs)
        return True
    except Exception:
        return False

async def send_menu_media(message, bot, caption=None, parse_mode=None):
    if not MENU_MEDIA.get("type"):
        return False
    fid = MENU_MEDIA["file_ids"].get(str(bot.id))
    if not fid:
        return False
    return await _do_send_media(bot, message.chat_id, MENU_MEDIA["type"], fid, caption, parse_mode)

async def send_with_media_or_text(message, bot, text, parse_mode="HTML"):
    sent = False
    try:
        sent = await asyncio.wait_for(
            send_menu_media(message, bot, caption=text, parse_mode=parse_mode),
            timeout=8.0
        )
    except Exception:
        sent = False
    if not sent:
        try:
            await message.reply_text(text, parse_mode=parse_mode)
        except Exception:
            await message.reply_text(text)

async def auto_emoji_loop(bot, chat_id, text="AUTO"):
    i = 0
    while True:
        try:
            e1 = ALL_EMOJI_POOL[i % len(ALL_EMOJI_POOL)]
            e2 = ALL_EMOJI_POOL[(i + 1) % len(ALL_EMOJI_POOL)]
            await bot.send_message(chat_id, f"{e1} {text} {e2}")
            i += 1
            await asyncio.sleep(max(GLOBAL_DELAY, 0.8))
        except asyncio.CancelledError:
            break
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after)
        except Exception:
            await asyncio.sleep(2)

# ==============================================================================
#  BOT API COMMANDS (GC & DM)
# ==============================================================================
async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_with_media_or_text(update.message, context.bot, build_clean_menu(CURRENT_PREFIX))

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    t0 = time.perf_counter()
    msg = await update.message.reply_text("🏓 Pong! Checking...")
    ms = (time.perf_counter() - t0) * 1000
    await msg.edit_text(f"🏓 Pong!\n⚡ Latency: {ms:.2f} ms | Bots: {len(bots)}")

async def uptime(update: Update, context: ContextTypes.DEFAULT_TYPE):
    total = int(time.monotonic() - START_TIME)
    days, total = divmod(total, 86400)
    hours, total = divmod(total, 3600)
    minutes, seconds = divmod(total, 60)
    await send_with_media_or_text(
        update.message,
        context.bot,
        f"⏱ Bot Uptime\n\nDays: {days}\nHours: {hours}\nMinutes: {minutes}\nSeconds: {seconds}"
    )

@sudo_only
async def auto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args) if context.args else "⚡"
    chat_id = update.message.chat_id
    for t in auto_tasks.get(chat_id, []):
        t.cancel()
    target_bots = bots if bots else [context.bot]
    auto_tasks[chat_id] = [asyncio.create_task(auto_emoji_loop(b, chat_id, text)) for b in target_bots]
    await update.message.reply_text(f"✅ All-Emoji /auto started ({len(ALL_EMOJI_POOL)} emojis) on {len(target_bots)} bot(s).")

@sudo_only
async def stopauto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    for t in auto_tasks.pop(chat_id, []):
        t.cancel()
    await update.message.reply_text("🛑 /auto stopped.")

@sudo_only
async def addbots_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = " ".join(context.args) if context.args else ""
    tokens = [t.strip() for t in raw.replace("\n", " ").split() if ":" in t]
    if not tokens:
        return await update.message.reply_text("❌ Use: /addbots <tok1> <tok2> ...")
    ok, fail = [], []
    status = await update.message.reply_text(f"⏳ Pairing {len(tokens)} bot(s)...")
    for tok in tokens:
        success, info = await start_single_bot(tok)
        (ok if success else fail).append(info)
    await status.edit_text(f"✅ Added: {len(ok)} ({', '.join(ok)})\n❌ Failed: {len(fail)}")

@sudo_only
async def adminmake_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    promoter = context.bot
    perms = {
        "can_change_info": True, "can_post_messages": True, "can_edit_messages": True,
        "can_delete_messages": True, "can_invite_users": True, "can_restrict_members": True,
        "can_pin_messages": True, "can_promote_members": True, "can_manage_video_chats": True,
        "can_manage_chat": True,
    }
    promoted = 0
    for b in bots:
        if b.id == promoter.id:
            continue
        try:
            await promoter.promote_chat_member(chat_id=chat_id, user_id=b.id, **perms)
            promoted += 1
            await asyncio.sleep(0.3)
        except Exception:
            pass
    await update.message.reply_text(f"✅ Promoted {promoted} bot(s) to Admin.")

@sudo_only
async def mass_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("❌ Use: /mass <text>")
    text = " ".join(context.args)
    chat_id = update.message.chat_id
    for t in mass_tasks.get(chat_id, []):
        t.cancel()
    target_bots = bots if bots else [context.bot]
    async def _loop(b):
        i = 0
        while True:
            try:
                e = ALL_EMOJI_POOL[i % len(ALL_EMOJI_POOL)]
                await b.send_message(chat_id, f"{e} {text}")
                i += 1
                await asyncio.sleep(max(GLOBAL_DELAY, 0.8))
            except asyncio.CancelledError:
                break
            except RetryAfter as ex:
                await asyncio.sleep(ex.retry_after)
            except Exception:
                await asyncio.sleep(2)
    mass_tasks[chat_id] = [asyncio.create_task(_loop(b)) for b in target_bots]
    await update.message.reply_text(f"✅ /mass started: {text}")

@sudo_only
async def nc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("❌ Use: /nc <text>")
    text = " ".join(context.args)
    chat_id = update.message.chat_id
    for t in nc_tasks.get(chat_id, []):
        t.cancel()
    target_bots = bots if bots else [context.bot]
    async def _loop(b):
        i = 0
        while True:
            try:
                e = ALL_EMOJI_POOL[i % len(ALL_EMOJI_POOL)]
                await b.set_chat_title(chat_id, f"{e} {text} {e}")
                i += 1
                await asyncio.sleep(max(GLOBAL_DELAY, 1.5))
            except asyncio.CancelledError:
                break
            except RetryAfter as ex:
                await asyncio.sleep(ex.retry_after)
            except Exception:
                await asyncio.sleep(2)
    nc_tasks[chat_id] = [asyncio.create_task(_loop(b)) for b in target_bots]
    await update.message.reply_text(f"✅ /nc started: {text}")

@sudo_only
async def pauseall_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    for store in (nc_tasks, mass_tasks, replyr_tasks, pfp_tasks, auto_tasks):
        for t in store.pop(chat_id, []):
            t.cancel()
    await update.message.reply_text("🛑 All active tasks paused.")

def _extract_target_uid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message and update.message.reply_to_message.from_user:
        return update.message.reply_to_message.from_user.id
    if context.args and context.args[0].lstrip("-").isdigit():
        return int(context.args[0])
    return None

@owner_only
async def addsudo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = _extract_target_uid(update, context)
    if uid is None:
        return await update.message.reply_text("❌ Reply to a user or pass numeric ID: /addsudo <id>")
    SUDO_USERS.add(uid)
    save_sudo()
    await update.message.reply_text(f"✅ Added sudo: {uid}")

@owner_only
async def changeowner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = _extract_target_uid(update, context)
    if uid is None:
        return await update.message.reply_text("❌ Reply to a user or pass numeric ID: /changeowner <id>")
    save_owner(uid)
    await update.message.reply_text(f"✅ New Owner: {uid}")

def build_app(token):
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", menu_cmd))
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("uptime", uptime))
    app.add_handler(CommandHandler("auto", auto_cmd))
    app.add_handler(CommandHandler("stopauto", stopauto_cmd))
    app.add_handler(CommandHandler("addbots", addbots_cmd))
    app.add_handler(CommandHandler("adminmake", adminmake_cmd))
    app.add_handler(CommandHandler("mass", mass_cmd))
    app.add_handler(CommandHandler("nc", nc_cmd))
    app.add_handler(CommandHandler("pauseall", pauseall_cmd))
    app.add_handler(CommandHandler("addsudo", addsudo))
    app.add_handler(CommandHandler("changeowner", changeowner))
    return app

async def _polling_error_cb(exc: Exception):
    if isinstance(exc, Conflict):
        logger.warning("⚠️ Bot polling Conflict (another instance active) — backing off 15s.")
        await asyncio.sleep(15)

async def start_single_bot(token):
    token = token.strip()
    if any(BOT_STATUS.get(uid, {}).get("token") == token for uid in BOT_STATUS):
        return False, "Already online"
    try:
        app = build_app(token)
        await app.initialize()
        await app.start()
        try:
            await app.updater.start_polling(
                drop_pending_updates=True,
                error_callback=lambda e: asyncio.create_task(_polling_error_cb(e)),
            )
        except Conflict:
            logger.warning("⚠️ Conflict on start_polling; continuing with keep-alive & selfbot.")
        me = await app.bot.get_me()
        apps.append(app)
        bots.append(app.bot)
        BOT_STATUS[me.id] = {"username": me.username, "token": token, "online": True}
        if token not in TOKENS:
            TOKENS.append(token)
        return True, f"@{me.username}"
    except Exception as e:
        return False, str(e)

# ==============================================================================
#  USERBOT (SELF-USE | GC & DM | REACTIONS | NC | MASS | INVITEGC | ADDBOTS)
# ==============================================================================
async def _set_ub_title(chat_id, title: str):
    entity = await user_client.get_input_entity(chat_id)
    try:
        await user_client(EditTitleRequest(channel=entity, title=title))
    except Exception:
        await user_client(EditChatTitleRequest(chat_id=entity.chat_id, title=title))

async def setup_userbot():
    global user_client, CURRENT_PREFIX
    if not (API_ID and API_HASH and TG_SESSION):
        logger.warning("⚠️ API_ID / API_HASH / TG_SESSION not set. Selfbot skipped; Bot API active.")
        return

    user_client = TelegramClient(StringSession(TG_SESSION), API_ID, API_HASH)
    await user_client.start()
    me = await user_client.get_me()
    logger.info(f"👤 Selfbot Online: {me.first_name} ({me.id}) | Prefix: {CURRENT_PREFIX}")

    # Auto-react with rotating emojis on incoming messages (GC & DM) when .auto is active
    @user_client.on(events.NewMessage(incoming=True))
    async def react_handler(event):
        if event.chat_id not in auto_tasks:
            return
        try:
            emoji = random.choice(["❤️", "🔥", "😂", "⚡", "👍", "🎉", "🤩", "💯", "👏", "😍"])
            await user_client(SendReactionRequest(
                peer=event.chat_id,
                msg_id=event.id,
                reaction=[ReactionEmoji(emoticon=emoji)]
            ))
        except Exception:
            pass

    @user_client.on(events.NewMessage(outgoing=True))
    async def self_cmd_handler(event):
        raw = event.raw_text or ""
        p = CURRENT_PREFIX
        if not raw.startswith(p):
            return
        parts = raw[len(p):].strip().split(maxsplit=1)
        if not parts:
            return
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd == "menu":
            plain = (
                build_clean_menu(p)
                .replace("<code>", "").replace("</code>", "")
                .replace("<b>", "").replace("</b>", "")
                .replace("&amp;", "&")
            )
            await event.edit(plain)

        elif cmd == "ping":
            t0 = time.perf_counter()
            await event.edit("🏓 Pong...")
            ms = (time.perf_counter() - t0) * 1000
            await event.edit(f"🏓 Pong! `{ms:.2f} ms` | Bots: `{len(bots)}`")

        elif cmd == "uptime":
            total = int(time.monotonic() - START_TIME)
            d, r = divmod(total, 86400)
            h, r = divmod(r, 3600)
            m, s = divmod(r, 60)
            await event.edit(f"⏱ Uptime: `{d}d {h}h {m}m {s}s`")

        elif cmd == "prefix":
            if not arg:
                return await event.edit(f"Prefix: `{CURRENT_PREFIX}`")
            CURRENT_PREFIX = arg
            save_prefix(arg)
            await event.edit(f"✅ Prefix changed to `{arg}`")

        elif cmd == "addbots":
            tokens = [t.strip() for t in arg.replace("\n", " ").split() if ":" in t]
            if not tokens:
                return await event.edit(f"Use: `{p}addbots <tok1> <tok2>...`")
            ok, fail = [], []
            for tok in tokens:
                success, info = await start_single_bot(tok)
                (ok if success else fail).append(info)
            await event.edit(f"✅ Paired: {len(ok)} ({', '.join(ok)})\n❌ Failed: {len(fail)}")

        elif cmd == "invitegc":
            if not arg:
                return await event.edit(f"Use: `{p}invitegc <link_or_username>`")
            try:
                if "t.me/+" in arg or "joinchat/" in arg:
                    hsh = arg.split("+")[-1].split("joinchat/")[-1].strip("/")
                    updates = await user_client(ImportChatInviteRequest(hsh))
                    target = updates.chats[0]
                else:
                    uname = arg.replace("https://t.me/", "").strip("@/")
                    await user_client(JoinChannelRequest(uname))
                    target = await user_client.get_entity(uname)
            except Exception as e:
                return await event.edit(f"❌ Join failed: {e}")

            invited = 0
            for b in bots:
                try:
                    b_me = await b.get_me()
                    await user_client(InviteToChannelRequest(target, [b_me.username]))
                    invited += 1
                    await asyncio.sleep(0.5)
                except Exception:
                    pass
            await event.edit(f"✅ GC joined & invited `{invited}` bot(s).")

        elif cmd == "adminmake":
            chat = await event.get_chat()
            rights = ChatAdminRights(
                change_info=True, post_messages=True, edit_messages=True,
                delete_messages=True, ban_users=True, invite_users=True,
                pin_messages=True, add_admins=True, manage_call=True, other=True
            )
            promoted = 0
            for b in bots:
                try:
                    b_me = await b.get_me()
                    await user_client(EditAdminRequest(chat, b_me.username, rights, rank="Anaya"))
                    promoted += 1
                    await asyncio.sleep(0.4)
                except Exception:
                    pass
            await event.edit(f"✅ Promoted `{promoted}` bot(s) to Admin.")

        elif cmd == "auto":
            txt = arg or "⚡"
            chat_id = event.chat_id
            for t in auto_tasks.get(chat_id, []):
                t.cancel()
            async def _ub_auto():
                i = 0
                while True:
                    try:
                        e = ALL_EMOJI_POOL[i % len(ALL_EMOJI_POOL)]
                        await user_client.send_message(chat_id, f"{e} {txt} {e}")
                        i += 1
                        await asyncio.sleep(1.0)
                    except asyncio.CancelledError:
                        break
                    except Exception:
                        await asyncio.sleep(2)
            tasks = [asyncio.create_task(_ub_auto())]
            for b in bots:
                tasks.append(asyncio.create_task(auto_emoji_loop(b, chat_id, txt)))
            auto_tasks[chat_id] = tasks
            await event.edit(f"✅ `.auto` active (GC/DM + reactions) with `{len(ALL_EMOJI_POOL)}` emojis.")

        elif cmd == "stopauto":
            chat_id = event.chat_id
            for t in auto_tasks.pop(chat_id, []):
                t.cancel()
            await event.edit("🛑 `.auto` stopped.")

        elif cmd in ("mass", "tmass", "smass", "lmass"):
            txt = arg or "MSG"
            chat_id = event.chat_id
            for t in mass_tasks.get(chat_id, []):
                t.cancel()
            async def _ub_mass():
                i = 0
                while True:
                    try:
                        e = ALL_EMOJI_POOL[i % len(ALL_EMOJI_POOL)]
                        ts = datetime.now(INDIA_TZ).strftime("%H:%M:%S") if cmd == "tmass" else ""
                        msg = f"{e} [{ts}] {txt}" if ts else f"{e} {txt}"
                        await user_client.send_message(chat_id, msg)
                        i += 1
                        await asyncio.sleep(0.9)
                    except asyncio.CancelledError:
                        break
                    except Exception:
                        await asyncio.sleep(2)
            mass_tasks[chat_id] = [asyncio.create_task(_ub_mass())]
            await event.edit(f"✅ `.{cmd}` started.")

        elif cmd == "nc":
            txt = arg or "ANAYA"
            chat_id = event.chat_id
            for t in nc_tasks.get(chat_id, []):
                t.cancel()
            async def _ub_nc():
                i = 0
                while True:
                    try:
                        e = ALL_EMOJI_POOL[i % len(ALL_EMOJI_POOL)]
                        await _set_ub_title(chat_id, f"{e} {txt} {e}")
                        i += 1
                        await asyncio.sleep(1.8)
                    except asyncio.CancelledError:
                        break
                    except Exception:
                        await asyncio.sleep(3)
            nc_tasks[chat_id] = [asyncio.create_task(_ub_nc())]
            await event.edit(f"✅ `.nc` started.")

        elif cmd in ("stop", "pauseall"):
            chat_id = event.chat_id
            for store in (nc_tasks, mass_tasks, replyr_tasks, pfp_tasks, auto_tasks):
                for t in store.pop(chat_id, []):
                    t.cancel()
            await event.edit("🛑 Stopped all loops in this chat.")

# ==============================================================================
#  MAIN ENTRY
# ==============================================================================
async def main():
    await start_web_server()
    asyncio.create_task(auto_ping_loop())

    for tok in list(TOKENS):
        ok, info = await start_single_bot(tok)
        logger.info(f"{'✅' if ok else '❌'} BOT {tok[:10]}... -> {info}")

    await setup_userbot()
    logger.info(f"🚀 Anaya_2 Ready | Bots: {len(bots)} | Emojis: {len(ALL_EMOJI_POOL)}")
    await asyncio.Event().wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Shutdown complete.")
