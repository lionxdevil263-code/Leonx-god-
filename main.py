// ╔══════════════════════════════════════════════════════════════════════════════╗
// ║        ⚡ LIONX GOD x LEONX ULTIMATE MERGED ENGINE (.JS) ⚡                 ║
// ║  100% Exact Merge + ALL User Emojis + Fast Auto-React Cycle + .fonts Cmd    ║
// ║  Fast Loops + HSEE + Auto-Resume + .on/.off + Full Master & Part Menus      ║
// ╚══════════════════════════════════════════════════════════════════════════════╝

import makeWASocket, {
    useMultiFileAuthState,
    DisconnectReason,
    delay,
    fetchLatestBaileysVersion,
    Browsers,
    downloadMediaMessage,
    downloadContentFromMessage
} from '@whiskeysockets/baileys';
import { Boom } from '@hapi/boom';
import pino from 'pino';
import fs from 'fs';
import os from 'os';
import path from 'path';
import readline from 'readline';
import { spawn, spawnSync, exec, execSync } from 'child_process';

let gtts = null;
try {
    const mod = await import('node-gtts');
    gtts = mod?.default || mod;
} catch (_) {}

let PQueueClass = null;
try {
    const pq = await import('p-queue');
    PQueueClass = pq?.default || pq;
} catch (_) {}

let axios = null;
try {
    const ax = await import('axios');
    axios = ax?.default || ax;
} catch (_) {}

let cheerio = null;
try {
    const ch = await import('cheerio');
    cheerio = ch;
} catch (_) {}

// ==================== ULTRA ANTI-CRASH SYSTEM ====================
process.on('uncaughtException', (err) => {
    console.log(`[ANTI-CRASH] ${err?.message || err}`);
});
process.on('unhandledRejection', (reason) => {
    console.log(`[ANTI-REJECTION] ${reason?.message || reason}`);
});
process.on('warning', (warning) => {
    console.warn('[WARNING]', warning?.message || warning);
});
process.setMaxListeners(0);

// ==================== CYBER EXOTIC & HIGH-SPEED ENGINE ====================
const THREADS_PER_BOT = 50;

class FallbackQueue {
    constructor(opts = {}) {
        this.concurrency = opts.concurrency || 30;
        this.running = 0;
        this.queue = [];
    }
    add(fn) {
        return new Promise((resolve, reject) => {
            this.queue.push({ fn, resolve, reject });
            this._drain();
        });
    }
    clear() {
        this.queue.length = 0;
    }
    _drain() {
        while (this.running < this.concurrency && this.queue.length > 0) {
            const item = this.queue.shift();
            this.running++;
            Promise.resolve()
                .then(() => item.fn())
                .then(item.resolve, item.reject)
                .finally(() => {
                    this.running--;
                    this._drain();
                });
        }
    }
}

const HSEE = {
    attackQueue: PQueueClass
        ? new PQueueClass({ concurrency: 300, interval: 50, intervalCap: 300 })
        : new FallbackQueue({ concurrency: 300 }),
    normalQueue: PQueueClass
        ? new PQueueClass({ concurrency: 30, interval: 50, intervalCap: 30 })
        : new FallbackQueue({ concurrency: 30 }),
    async runAttack(task) {
        try { return await this.attackQueue.add(task); } catch (_) { return null; }
    },
    async runNormal(task) {
        try { return await this.normalQueue.add(task); } catch (_) { return null; }
    },
    clearAll() {
        this.attackQueue.clear();
        this.normalQueue.clear();
    }
};

// ==================== STORAGE PATHS & JSON HELPERS ====================
const HOME_DIR = os.homedir();
const DATA_DIR = path.join(HOME_DIR, 'data');
const AUTH_DIR = path.join(HOME_DIR, 'auth');

const PATH_USERS = path.join(DATA_DIR, 'users.json');
const PATH_BOTS = path.join(DATA_DIR, 'bots.json');
const PATH_TIMING = path.join(DATA_DIR, 'timing.json');
const PATH_DELAYS = path.join(DATA_DIR, 'ncDelays.json');
const PATH_PREFIX = path.join(DATA_DIR, 'prefix.json');
const PATH_TASKS = path.join(DATA_DIR, 'activeTasks.json');
const PATH_MSG_HIST = path.join(DATA_DIR, 'msgHistory.json');
const PATH_LOCKS = path.join(DATA_DIR, 'lockedUsers.json');
const PATH_BURNED = path.join(DATA_DIR, 'burnedUsers.json');
const PATH_PRIVACY = path.join(DATA_DIR, 'privacy.json');

const STOP_FLAG_FILE = path.join(HOME_DIR, '.leonx_stopped');
const LOG_FILE = path.join(HOME_DIR, 'leonx_bg.log');

function ensureDir(dir) {
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

function readJson(filePath, def) {
    try {
        if (fs.existsSync(filePath)) {
            return JSON.parse(fs.readFileSync(filePath, 'utf8'));
        }
    } catch (_) {}
    return typeof def === 'function' ? def() : JSON.parse(JSON.stringify(def));
}

function writeJson(filePath, data) {
    try {
        ensureDir(path.dirname(filePath));
        const tmpFile = `${filePath}.tmp`;
        fs.writeFileSync(tmpFile, JSON.stringify(data, null, 2));
        fs.renameSync(tmpFile, filePath);
    } catch (e) {
        console.error(`[WRITE-ERR] ${filePath}:`, e.message);
    }
}

// ==================== MEGA EMOJI BANK (ALL PROVIDED EMOJIS) ====================
const MEGA_EMOJI_POOL = [
    '😀','😃','😄','😁','😆','😅','😂','🤣','🥲','🥹','😊','😇','🙂','🙃','😉','😌','😍','🥰','😘','😗','😙','😚','😋','😛','😝','😜','🤪','🤨','🧐','🤓','😎','🥸','🤩','🥳','😏','😒','😞','😔','😟','😕','🙁','☹️','😣','😖','😫','😩','🥺','😢','😭','😤','😠','😡','🤬','🤯','😳','🥵','🥶','😱','😨','😰','😥','😓','🤗','🤔','🤭','🫢','🫣','🤫','🤥','😶','😐','😑','😬','🙄','😯','😦','😧','😮','😲','🥱','😴','🤤','😪','😵','🤐','🥴','🤢','🤮','🤧','😷','🤒','🤕','🤑','🤠','😈','👿','👹','👺','💀','☠️','👻','👽','👾','🤖','💩','😺','😸','😹','😻','😼','😽','🙀','😿','😾','🫨','🫩','🫠','🫡','🫤','🫥','😶‍🌫️','😮‍💨','😵‍💫','🙂‍↔️','🙂‍↕️',
    '👋','🤚','🖐','✋','🖖','👌','🤌','🤏','✌️','🤞','🤟','🤘','🤙','👈','👉','👆','👇','👍','👎','✊','👊','🤛','🤜','👏','🙌','🫶','👐','🤦','💁','🙋','🙇','🤷','💆','💇','🚶','🏃','💃','🕺','👯','🧖','🧗','🏇','⛷','🏂','🏌️','🏄','🚣','🏊','🚴','🚵','🤸','🤼','🤽','🤾','🤹','💅','🤳','💪','🦵','🦶','👂','🦻','👃','🧠','🫀','🫁','🦷','🦴','👀','👁','👅','👄','💋','🩸','🤝','🫂',
    '👶','👧','🧒','👦','👩','🧑','👨','👵','🧓','👴','👮','🕵️','💂','🥷','👷','🤴','👸','👳','👲','🧕','🤵','👰','🤰','🫃','🫄','🤱','👼','🎅','🤶','🦸','🦹','🧙','🧚','🧛','🧜','🧝','🧞','🧟','🧌','🧑‍💻','👩‍💻','👨‍💻','🧑‍🔬','👩‍🔬','👨‍🔬','🧑‍🎨','👩‍🎨','👨‍🎨','🧑‍🚀','👩‍🚀','👨‍🚀','🧑‍🚒','👩‍🚒','👨‍🚒',
    '🐶','🐱','🐭','🐹','🐰','🦊','🐻','🐼','🐨','🐯','🦁','🐮','🐷','🐽','🐸','🐵','🙈','🙉','🙊','🐒','🐔','🐧','🐦','🐤','🐣','🐥','🦆','🦅','🦉','🦇','🐺','🐗','🐴','🦄','🐝','🐛','🦋','🐌','🐞','🐜','🪲','🪳','🦟','🪰','🪱','🐢','🐍','🦎','🦖','🦕','🐙','🦑','🦐','🦞','🦀','🐡','🐠','🐟','🐬','🐳','🐋','🦈','🐊','🐅','🐆','🦓','🦍','🦧','🦣','🐘','🦛','🦏','🐪','🐫','🦒','🦘','🦬','🐃','🐂','🐄','🐎','🐖','🐏','🐑','🦙','🐐','🦌','🐕','🐩','🦮','🐈','🐓','🦃','🦚','🦜','🦢','🦩','🕊','🐇','🦝','🦨','🦡','🦫','🦦','🦥','🐁','🐀','🦔','🐾','🐉','🐲','🐈‍⬛','🐕‍🦺','🐻‍❄️','🐦‍🔥','🪿','🪽','🪼','🪻','🪸','🪷','🪴','🪮','🪏','🫎','🫍','🫆','🌵','🎄','🌲','🌳','🌴','🌱','🌿','☘️','🍀','🎍','🎋','🍃','🍂','🍁','🪺','🪹','🍄','🐚','🪨',
    '🍏','🍎','🍐','🍊','🍋','🍌','🍉','🍇','🍓','🫐','🍈','🍒','🍑','🥭','🍍','🥥','🥝','🍅','🍆','🥑','🥦','🥬','🥒','🌶','🫑','🌽','🥕','🫒','🧄','🧅','🥔','🍠','🥐','🥯','🍞','🥖','🥨','🧀','🥚','🍳','🧈','🥞','🧇','🥓','🥩','🍗','🍖','🌭','🍔','🍟','🍕','🫓','🥪','🥙','🧆','🌮','🌯','🫔','🥗','🥘','🫕','🥫','🍝','🍜','🍲','🍛','🍣','🍱','🥟','🦪','🍤','🍙','🍚','🍘','🍥','🥠','🥮','🍢','🍡','🍧','🍨','🍦','🥧','🧁','🍰','🎂','🍮','🍭','🍬','🍫','🍿','🍩','🍪','🌰','🥜','🫘','🫛','🫚','🫜','🫝','🫞','🫟','🫙','🫗','☕','🫖','🍵','🧃','🥤','🧋','🍶','🍺','🍻','🥂','🍷','🥃','🍸','🍹','🧉','🍾','🧊','🥄','🍴','🍽','🥣','🥡','🥢','🧂','🍋‍🟩','🍄‍🟫',
    '🌍','🌎','🌐','🗺','🧭','🏔','⛰','🌋','🗻','🏕','🏖','🏜','🏝','🏞','🏟','🏛','🏗','🧱','🪵','🛖','🏘','🏚','🏠','🏡','🏢','🏣','🏤','🏥','🏦','🏨','🏩','🏪','🏫','🏬','🏭','🏯','🏰','💒','🗼','🗽','⛪','🕌','🛕','🕍','⛩','🕋','⛲','⛺','🌁','🌃','🏙','🌄','🌅','🌆','🌇','🌉','♨️','🎠','🛝','🎡','🎢','💈','🎪','🚂','🚃','🚄','🚅','🚆','🚇','🚈','🚉','🚊','🚝','🚞','🚋','🚌','🚍','🚐','🚑','🚒','🚓','🚔','🚕','🚖','🚗','🚘','🚙','🛻','🚚','🚛','🚜','🏎','🏍','🛵','🦽','🦼','🛺','🚲','🛴','🛹','🛼','🚏','⛽','🛢','🚨','🚥','🚦','🛑','🚧','⚓','🛟','⛵','🛶','🚤','🛳','⛴','🛥','🚢','✈️','🛩','🛫','🛬','🪂','💺','🚁','🚟','🚠','🚡','🚀','🛸','🛎','🧳','⌛','⏳','⌚','⏰','⏱','⏲','🕰','🕛','🕐','🕑','🕒','🕓','🕔','🕕','🕖','🕗','🕘','🕙','🕚','🌑','🌒','🌓','🌔','🌕','🌖','🌗','🌘','🌙','🌚','🌛','🌜','🌡','☀️','🌝','🌞','🪐','⭐','🌟','🌠','🌌','☁️','⛅','⛈','🌤','🌥','🌦','🌧','🌨','🌩','🌪','🌫','🌬','🌀','🌈','🌂','☂️','☔','⛱','⚡','❄️','☃️','⛄','☄️','🔥','💧','🫧',
    '⚽','🏀','🏈','⚾','🥎','🎾','🏐','🏉','🥏','🎱','🪀','🏓','🏸','🏒','🏑','🥍','🏏','🪃','🥅','⛳','🪁','🏹','🎣','🤿','🥊','🥋','🎽','🛷','⛸','🥌','🎿','🏆','🥇','🥈','🥉','🏅','🎖','🏵','🎗','🎫','🎟','🎭','🩰','🎨','🎬','🎤','🎧','🎼','🎹','🥁','🪘','🎷','🎺','🎸','🪕','🎻','🎲','🧩','♟','🎯','🎮','🎰','🎳','🪩','🪭','🪇','🪈','🪉',
    '📱','📲','💻','⌨️','🖥','🖨','🖱','🖲','🕹','🗜','💽','💾','💿','📀','📼','📷','📸','📹','🎥','📽','🎞','📞','☎️','📟','📠','📺','📻','🎙','🎚','🎛','📡','🔋','🪫','🔌','💡','🔦','🕯','🪔','🧯','💸','💵','💴','💶','💷','🪙','💰','💳','🧾','💎','⚖️','🪜','🔧','🔨','⚒','🛠','⛏','🪓','🪚','🔩','⚙️','🪤','🧲','🔫','💣','🧨','🔪','🗡','⚔️','🛡','🚬','⚰️','🪦','⚱️','🏺','🔮','📿','🧿','🪬','🪪','⚗️','🔭','🔬','🕳','🩹','🩺','🩻','🩼','💊','💉','🧬','🦠','🧫','🧪','🧹','🪠','🧺','🧻','🚽','🚰','🚿','🛁','🛀','🧼','🪥','🪒','🧽','🪣','🧴','🔑','🗝','🚪','🪑','🛋','🛏','🛌','🧸','🪆','🖼','🪞','🪟','🛍','🛒','🎁','🎈','🎏','🎀','🪄','🪅','🎉','🎊','🧧','✉️','📩','📨','📧','💌','📥','📤','📦','🏷','🪧','📪','📫','📬','📭','📮','📯','📜','📃','📄','📑','📊','📈','📉','🗒','🗓','📆','📅','🗑','📇','🔒','🔓','🔏','🔐','🔍','🔎','📋','📌','📍','📎','🖇','✂️','🗂','🗃','🗄','🗳','🗞','📰','📓','📒','📕','📗','📘','📙','📚','📖','🔗','⛓️','⛓️‍💥','🖊','🖋','✒️','📝','🖍','🖌','📐','📏',
    '🧡','❤️','💛','💚','💙','💜','🖤','🤍','🤎','🩷','🩵','🩶','💔','❤️‍🔥','❤️‍🩹','❣️','💕','💞','💓','💗','💖','💘','💝','💟','☮️','✝️','☪️','🕉','☸️','✡️','🔯','🕎','☯️','☦️','🛐','⛎','♈','♉','♊','♋','♌','♍','♎','♏','♐','♑','♒','♓','🆔','⚛️','🉑','☢️','☣️','📴','📳','🈶','🈚','🈸','🈺','🈷️','✴️','🆚','💮','🉐','㊙️','㊗️','🈴','🈵','🈹','🈲','🅰️','🅱️','🆎','🅾️','🆑','🆘','❌','⭕','⛔','📛','🚫','💯','💢','🚷','🚯','🚳','🚱','🔞','📵','🚭','❗','❕','❓','❔','‼️','⁉️','🔱','⚜️','〽️','⚠️','🚸','🔰','♻️','🈯','💹','❇️','✳️','✔️','☑️','✖️','➕','➖','➗','♾️','💱','💲','©️','®️','™️','0️⃣','1️⃣','2️⃣','3️⃣','4️⃣','5️⃣','6️⃣','7️⃣','8️⃣','9️⃣','🔟','🔠','🔡','🔢','🔣','🔤','⏩','⏪','⏫','⏬','◀️','▶️','🔼','🔽','➡️','⬅️','⬆️','⬇️','↗️','↘️','↙️','↖️','↕️','↔️','↪️','↩️','⤴️','⤵️','🔄','🔃','🔀','🔁','🔂','🔙','🔚','🔛','🔜','🔝','⏯️','⏭️','⏮️','⏹️','⏺️','⏏️','🎦','🔆','🔅','📶','🛜','⚕️','🚮','🟥','🟧','🟨','🟩','🟦','🟪','🟫','⬛','⬜','◼️','◻️','◾','◽','🔶','🔷','🔸','🔹','🔺','🔻','💠','🔘','🔳','🔲','♠️','♥️','♦️','♣️','🃏','🀄','🎴','🔈','🔇','📢','📣','🔔','🔕','🎵','🎶',
    '🏳️','🏴','🏴‍☠️','🏁','🚩','🏳️‍🌈','🏳️‍⚧️','🇺🇳','🇮🇳','🇺🇸','🇬🇧','🇯🇵','🇰🇷','🇨🇳','🇷🇺','🇩🇪','🇫🇷','🇮🇹','🇪🇸','🇧🇷','🇨🇦','🇦🇺','🇳🇵','🇧🇩','🇱🇰','🇲🇾','🇹🇭','🇻🇳','🇵🇭','🇮🇩','🇸🇬','🇰🇿','🇺🇿','🇦🇿','🇬🇪','🇮🇶','🇮🇷','🇸🇾','🇯🇴','🇱🇧','🇾🇪','🇲🇳'
];

// ==================== EMOJI BANKS, CYCLES & FONT ENGINES ====================
const SETS = {
    faces:   ['🤡', '🥸', '😶‍🌫️', '🫠', '🥴', '🤑', '😈', '👿', '😵‍💫', '🤧', '🥲', '😬', '🫡', '🧑‍💻', '🧐'],
    hearts:  ['🎋', '🎍', '🪴', '🎑', '🌾', '🍀', '🌴', '🪦', '🌵', '🎄', '🍄', '🍃', '🌿', '🍁', '🌴'],
    hands:   ['🍕', '🍔', '🌮', '🍜', '🍣', '🍩', '🧁', '🍰', '🧋', '🥞', '🫔', '🥙', '🧆', '🥗', '🫕'],
    flowers: ['🏗️', '🏚️', '🏠', '🏡', '🏢', '🏣', '🏤', '🏥', '🏦', '🏧', '🏨', '🏩', '🏪', '🏫', '🏬'],
    sky:     ['⚽', '🏀', '🏈', '⚾', '🎾', '🏐', '🥏', '🎱', '🏑', '🏒', '🥍', '🏸', '🥊', '🪃'],
    animals: ['🎸', '🎹', '🎺', '🎻', '🥁', '🪕', '🎷', '🪗', '🎙️', '🎚️', '🎛️', '📻', '🪘', '🪈', '🎼'],
    fruits:  ['🚂', '🛳️', '🏎️', '🚁', '🛻', '🚡', '🛶', '🚤', '🚠', '🛺', '🚜', '🏍️', '🛵', '🚲', '🛴']
};

const SET_KEYS = {
    f1: 'faces',
    f2: 'hearts',
    f3: 'hands',
    f4: 'flowers',
    f5: 'sky',
    f6: 'animals',
    f7: 'fruits'
};

const FLAG_CYCLE = [
    '🇳🇵', '🇧🇩', '🇱🇰', '🇲🇾', '🇹🇭', '🇻🇳', '🇵🇭', '🇮🇩', '🇸🇬', '🇰🇿',
    '🇺🇿', '🇦🇿', '🇬🇪', '🇮🇶', '🇮🇷', '🇸🇾', '🇯🇴', '🇱🇧', '🇾🇪', '🇲🇳'
];

const EMO_CYCLE = MEGA_EMOJI_POOL;

const WORD_CYCLE = [
    'CHUD🪣', 'TMKL🫏', 'TMKC🪲', 'CHUDAI KHA🪳', 'CHUDJA🦠',
    'MAR JA🚽', 'MAR MAT🗑️', 'TMKC MAY SALT🧂', 'TERI MAA PANEER KHA KAR CHODUNGA🪤',
    'RNDI🧻', 'BITCH🦟', 'TERI MAA KA BLACKHOLE🕳️', 'BITCH SON🪰', 'DICKLESS🤡', 'TATTI💩'
];

const WAR_4_STYLES = [
    '〘{TARGET}〙 ᴛᴇʀɪ ᴍᴀᴀ ᴍᴀᴀ ᴋᴀ ßʜᴏꜱᴅᴀ ғᴀᴛ ɢᴀʏᴀ 𖨩    『💙』',
    '{TARGET}_____/𝑹𝑵𝑫𝑰 𝑲𝑨 𝑩𝑬𝑻𝑨 🇫🇷',
    '{TARGET} TᴇRᴇ BᴀᴀP 𝐃ᴇꪜ  अब्बू',
    '{TARGET} तेरा बाप 𝐃ᴇꪜ के अलावा कोई ओर होसकता हे क्या?🎀'
];

const targetMessages = [
    "Chal Tmkb Me Ghuss Ke Nanga Nachh Kruuu 🦈🦈",
    "🔥ꪻꫀ᥅ﺃ ꪑꪖꪖ ꪗꪖꫝꪖ ᥴꪊᦔꪻﺃ ꫝꫀꫀ 💢",
    "🧬Tmkc random 🤢🤢🖕🏻🖕🏻🖕🏻🧬",
    "𝘼𝙒𝘼𝙕 𝙉𝙄𝘾𝙃𝙀 𝙍𝙔𝙉𝘿𝙔 𝙆𝙀 𝘽𝘾𝘾𝙃𝙀 🗞️🗞️",
    "",
    "Itna codunga ki 10 din tak tryma hag bhi nhi payegi rndice 🤢🤢🔥🔥🔥",
    "(👑)LIONX HEE BAGHWAN HAI TERA BAAP H  😂 (👑)",
    "🔥Likhna sikh low lvl rndy ᛕꪊꪻꪻﺃ ᛕꫀꫀ ᜣﺃꪶꪶꫀ ꪻꪑᛕᥴ 🤢👞-...🔥"
];

const emojiArrays = {
    n1:['🔥','💥','⚡','🌪️','🌈','☄️','💫','🌊','❄️','🌸','💀','☠️','👺','🔱','⚜️','🌟','✨','💢','💤','💨','💦','🌀','🌙'],
    n2:['🌑','🌒','🌓','🌔','🌕','🌖','🌗','🌘','☁️','🌨️','🌧️','🌩️','⛈️','🌦️','🌥️','⛅','🌤️','☀️'],
    n3:['🛑','🚧','🚨','⛽','🛢️','⚓','📫','📪','📬','📭','📧','💌','✉️','📨','📩','📥','📤'],
    n4:['📒','📔','📕','📓','📗','📘','📙','🖌️','🖍️','🖊️','🖋️','✒️','✏️'],
    n5:['🕛','🕧','🕐','🕜','🕑','🕝','🕒','🕞','🕓','🕟','🕔','🕠','🕕','🕡','🕖','🕢','⑧','🕣','🕘','🕤','🕙','🕥','🕚','🕦'],
    n6:['❤️','🧡','💛','💚','💙','💜','🤎','🖤','🤍','🩷','🩵','🩶','♥️'],
    n7:['💟','⚛️','🛐','🕉️','☸️','☮️','☯️','☪️','🪯','✝️','☦️','✡️','🔯','🕎','🆔','♈','♉','♊','♋','♌','♍','♎','♏','♐','♑','♒','♓','⛎'],
    n8:['💐','🌹','🥀','🌺','🌷','🪷','🌸','💮','🏵️','🪻','🌻','🌼','🍂','🍁','🍄','🌾','🌿','🌱','🍃','☘️','🍀','🌵','🌴','🪾','🌳','🌲'],
    n9:['🦅','🕊️','🦢','🪿','🦆','🐦‍🔥','🦃','⚽','⚾','🥎','🏀','🏐','🏈','🏉'],
    n10:['🦈','🐬','🐋','🐳','🐟','🐠','🐡','🦐','🦞','🦀','🦑','🐙','🪼','🦪','🪸','🫧'],
    n11:['🚀','✈️','🛫','🛬','🛩️','🕋','🏙️','🌆','🌇','🌃','🌉','🌁','🗾','🗺️'],
    n12:['🔮','🧿','🪬','📿','🏺','⚱️','⚰️','🪦','🚬','💣','🪤','📜','⚔️','🗡️','🛡️','🗝️','🔑','🔐','🔏','🔒','🔓'],
    n13:['🪓','🪝','🧲','🗜️','🔩','🪛','🪚','🔧','🔨','🛠️','⚒️','⛏️','🪏','⚙️','⛓️‍💥','🔗','⛓️','📎','🖇️','✂️','📏','📐'],
    n14:['◼️','◾','▪️','🔳','🔲','◻️','◽','▫️','🔴','🟠','🟡','🟢','🔵','🟣','🟤','⚫','⚪'],
    nc1:  ['😀', '😃', '😄', '😁', '😆', '😅', '😂', '🤣', '😊', '😇', '🙂', '🙃'],
    nc2:  ['😉', '😌', '😍', '🥰', '😘', '😗', '😙', '😚', '😋', '😛', '😝', '😜'],
    nc3:  ['🤪', '😎', '🥸', '🤓', '🧐', '🤯', '🥳', '😏', '😒', '😞', '😔', '😟'],
    nc4:  ['😕', '🙁', '☹️', '😣', '😖', '😫', '😩', '🥺', '😢', '😭', '😤', '😠'],
    nc5:  ['😡', '🤬', '🤯', '😳', '🥵', '🥶', '😱', '😨', '😰', '😥', '😓', '🤗'],
    nc6:  ['🤔', '🫣', '🤭', '🤫', '🤥', '😶', '🫥', '😐', '🫤', '😑', '😬', '🫨'],
    nc7:  ['🙄', '😯', '😦', '😧', '😮', '😲', '🥱', '😴', '🤤', '😪', '😵', '🤐'],
    nc8:  ['🥴', '😷', '🤒', '🤕', '🤢', '🤮', '🤧', '😇', '🥳', '🥸', '😈', '👿'],
    nc9:  ['👹', '👺', '🤡', '💩', '👻', '💀', '☠️', '👽', '👾', '🤖', '🎃', '😺'],
    nc10: ['😸', '😹', '😻', '😼', '😽', '🙀', '😿', '😾', '👋', '🤚', '🖐️', '✋'],
    nc11: ['🖖', '👌', '🤌', '🤏', '✌️', '🤞', '🫰', '🤟', '🤘', '🤙', '🫵', '🫲'],
    nc12: ['🫳', '👈', '👉', '👆', '🖕', '👇', '☝️', '👍', '👎', '✊', '👊', '🤛'],
    nc13: ['🤜', '👏', '🙌', '🫶', '👐', '🤲', '🤝', '🙏', '✍️', '💅', '🤳', '💪'],
    nc14: ['🦾', '🦿', '🦵', '🦶', '👂', '🦻', '👃', '🧠', '🫀', '🫁', '🦷', '🦴'],
    nc15: ['👀', '👁️', '👅', '👄', '🫦', '👶', '🧒', '👦', '👧', '🧑', '👨', '👩'],
    nc16: ['🧔', '👨‍🦰', '👩‍🦰', '👨‍🦱', '👩‍🦱', '👨‍🦳', '👩‍🦳', '👨‍🦲', '👩‍🦲', '🧑‍🦰', '🧑‍🦱', '🧑‍🦳'],
    nc17: ['🧑‍🦲', '👱', '👱‍♀️', '🧓', '👴', '👵', '🙍', '🙍‍♂️', '🙍‍♀️', '🙎', '🙎‍♂️', '🙎‍♀️'],
    nc18: ['🙅', '🙅‍♂️', '🙅‍♀️', '🙆', '🙆‍♂️', '🙆‍♀️', '💁', '💁‍♂️', '💁‍♀️', '🙋', '🙋‍♂️', '🙋‍♀️'],
    nc19: ['🧏', '🧏‍♂️', '🧏‍♀️', '🙇', '🙇‍♂️', '🙇‍♀️', '🤦', '🤦‍♂️', '🤦‍♀️', '🤷', '🤷‍♂️', '🤷‍♀️'],
    nc20: ['👮', '👮‍♂️', '👮‍♀️', '🕵️', '🕵️‍♂️', '🕵️‍♀️', '💂', '💂‍♂️', '💂‍♀️', '🥷', '👷', '👷‍♂️'],
    nc21: ['👷‍♀️', '👨‍⚕️', '👩‍⚕️', '👨‍🎓', '👩‍🎓', '👨‍🏫', '👩‍🏫', '👨‍⚖️', '👩‍⚖️', '👨‍🌾', '👩‍🌾', '👨‍🍳'],
    nc22: ['👩‍🍳', '👨‍🔧', '👩‍🔧', '👨‍🏭', '👩‍🏭', '👨‍💼', '👩‍💼', '👨‍🔬', '👩‍🔬', '👨‍💻', '👩‍💻', '👨‍🎤'],
    nc23: ['👩‍🎤', '👨‍🎨', '👩‍🎨', '👨‍✈️', '👩‍✈️', '👨‍🚀', '👩‍🚀', '👨‍🚒', '👩‍🚒', '👮', '🕵️', '💂'],
    nc24: ['👷', '🤴', '👸', '👳', '👳‍♂️', '👳‍♀️', '🧕', '👲', '🧔‍♀️', '🤵', '🤵‍♂️', '🤵‍♀️'],
    nc25: ['👰', '👰‍♂️', '👰‍♀️', '🤰', '🫃', '🫄', '🤱', '👼', '🎅', '🤶', '🦸', '🦸‍♂️'],
    nc26: ['🦸‍♀️', '🦹', '🦹‍♂️', '🦹‍♀️', '🧙', '🧙‍♂️', '🧙‍♀️', '🧚', '🧚‍♂️', '🧚‍♀️', '🧛', '🧛‍♂️'],
    nc27: ['🧛‍♀️', '🧜', '🧜‍♂️', '🧜‍♀️', '🧝', '🧝‍♂️', '🧝‍♀️', '🧞', '🧞‍♂️', '🧞‍♀️', '🧟', '🧟‍♂️'],
    nc28: ['🧟‍♀️', '💆', '💆‍♂️', '💆‍♀️', '💇', '💇‍♂️', '💇‍♀️', '🚶', '🚶‍♂️', '🚶‍♀️', '🏃', '🏃‍♂️'],
    nc29: ['🏃‍♀️', '💃', '🕺', '🕴️', '👯', '👯‍♂️', '👯‍♀️', '🧖', '🧖‍♂️', '🧖‍♀️', '🧗', '🧗‍♂️'],
    nc30: ['🧗‍♀️', '🏇', '🏂', '🏌️', '🏌️‍♂️', '🏌️‍♀️', '🏄', '🏄‍♂️', '🏄‍♀️', '🚣', '🚣‍♂️', '🚣‍♀️'],
    nc31: ['🏊', '🏊‍♂️', '🏊‍♀️', '⛹️', '⛹️‍♂️', '⛹️‍♀️', '🏋️', '🏋️‍♂️', '🏋️‍♀️', '🚴', '🚴‍♂️', '🚴‍♀️'],
    nc32: ['🚵', '🚵‍♂️', '🚵‍♀️', '🤸', '🤸‍♂️', '🤸‍♀️', '🤼', '🤼‍♂️', '🤼‍♀️', '🤽', '🤽‍♂️', '🤽‍♀️'],
    nc33: ['🤾', '🤾‍♂️', '🤾‍♀️', '🤺', '🤹', '🤹‍♂️', '🤹‍♀️', '🧘', '🧘‍♂️', '🧘‍♀️', '🛀', '🛌'],
    nc34: ['🧑‍🤝‍🧑', '👭', '👫', '👬', '💏', '👩‍❤️‍💋‍👨', '👨‍❤️‍💋‍👨', '👩‍❤️‍💋‍👩', '💑', '👩‍❤️‍👨', '👨‍❤️‍👨', '👩‍❤️‍👩'],
    nc35: ['👨‍👩‍👦', '👨‍👩‍👧', '👨‍👩‍👧‍👦', '👨‍👩‍👦‍👦', '👨‍👩‍👧‍👧', '👨‍👨‍👦', '👨‍👨‍👧', '👨‍👨‍👧‍👦', '👨‍👨‍👦‍👦', '👨‍👨‍👧‍👧', '👩‍👩‍👦', '👩‍👩‍👧'],
    nc36: ['👩‍👩‍👧‍👦', '👩‍👩‍👦‍👦', '👩‍👩‍👧‍👧', '👨‍👦', '👨‍👦‍👦', '👨‍👧', '👨‍👧‍👦', '👨‍👧‍👧', '👩‍👦', '👩‍👦‍👦', '👩‍👧', '👩‍👧‍👦'],
    nc37: ['👩‍👧‍👧', '🗣️', '👤', '👥', '🫂', '👣', '🐵', '🐒', '🦍', '🦧', '🐶', '🐕'],
    nc38: ['🐩', '🐺', '🦊', '🦝', '🐱', '🐈', '🦁', '🐯', '🐅', '🐆', '🐴', '🐎'],
    nc39: ['🦄', '🦓', '🦌', '🐮', '🐂', '🐃', '🐄', '🐷', '🐖', '🐗', '🐽', '🐏'],
    nc40: ['🐑', '🐐', '🐪', '🐫', '🦙', '🦒', '🐘', '🦏', '🦛', '🐭', '🐁', '🐀'],
    nc41: ['🐹', '🐰', '🐇', '🐿️', '🦫', '🦔', '🦇', '🐻', '🐨', '🐼', '🦥', '🦦'],
    nc42: ['🦨', '🦘', '🦡', '🐾', '🦃', '🐔', '🐓', '🐣', '🐤', '🐥', '🐦', '🐧'],
    nc43: ['🕊️', '🦅', '🦆', '🦢', '🦉', '🦤', '🪶', '🦩', '🦚', '🦜', '🐸', '🐊'],
    nc44: ['🐢', '🦎', '🐍', '🐲', '🐉', '🦕', '🦖', '🐳', '🐋', '🐬', '🦭', '🐟'],
    nc45: ['🐠', '🐡', '🦈', '🐙', '🐚', '🪸', '🐌', '🦋', '🐛', '🐜', '🐝', '🪲'],
    nc46: ['🐞', '🦗', '🕷️', '🕸️', '🦂', '🦟', '🪳', '🪰', '🪱', '🦠', '💐', '🌸'],
    nc47: ['💮', '🪷', '🏵️', '🌹', '🥀', '🌺', '🌻', '🌼', '🌷', '🌱', '🪴', '🌲'],
    nc48: ['🌳', '🌴', '🌵', '🌾', '🌿', '☘️', '🍀', '🍁', '🍂', '🍃', '🪹', '🪺'],
    nc49: ['🍄', '🍇', '🍈', '🍉', '🍊', '🍋', '🍌', '🍍', '🥭', '🍎', '🍏', '🍐'],
    nc50: ['🍑', '🍒', '🍓', '🫐', '🥝', '🍅', '🫒', '🥥', '🥑', '🍆', '🥔', '🥕'],
    nc51: ['🌽', '🌶️', '🫑', '🥒', '🥬', '🥦', '🧄', '🧅', '🍄', '🥜', '🫘', '🌰'],
    nc52: ['🍞', '🥐', '🥖', '🫓', '🥨', '🥯', '🥞', '🧇', '🧀', '🍖', '🍗', '🥩'],
    nc53: ['🥓', '🍔', '🍟', '🍕', '🌭', '🥪', '🌮', '🌯', '🫔', '🥙', '🧆', '🥚'],
    nc54: ['🍳', '🥘', '🍲', '🫕', '🥣', '🥗', '🍿', '🧈', '🧂', '🥫', '🍝', '🍜'],
    nc55: ['🍠', '🍢', '🍣', '🍤', '🍥', '🥮', '🍡', '🥟', '🥠', '🥡', '🦪', '🍦'],
    nc56: ['🍧', '🍨', '🍩', '🍪', '🎂', '🍰', '🧁', '🥧', '🍫', '🍬', '🍭', '🍮'],
    nc57: ['🍯', '🍼', '🥛', '☕', '🫖', '🍵', '🍶', '🍾', '🍷', '🍸', '🍹', '🍺'],
    nc58: ['🍻', '🥂', '🥃', '🥤', '🧋', '🧃', '🧉', '🧊', '🥢', '🍽️', '🍴', '🥄'],
    nc59: ['🔪', '🏺', '🌍', '🌎', '🌏', '🌐', '🗺️', '🗾', '🧭', '🏔️', '⛰️', '🌋'],
    nc60: ['🗻', '🏕️', '🏖️', '🏜️', '🏝️', '🏞️', '🏟️', '🏛️', '🏗️', '🧱', '🪨', '🪵'],
    nc61: ['🛖', '🏘️', '🏚️', '🏠', '🏡', '🏢', '🏣', '🏤', '🏥', '🏦', '🏨', '🏩'],
    nc62: ['🏪', '🏫', '🏬', '🏭', '🏯', '🏰', '💒', '🗼', '🗽', '⛪', '🕌', '🛕'],
    nc63: ['🕍', '⛩️', '🕋', '⛲', '⛺', '🌁', '🌃', '🏙️', '🌄', '🌅', '🌆', '🌇'],
    nc64: ['🌉', '♨️', '🎠', '🎡', '🎢', '💈', '🎪', '🚂', '🚃', '🚄', '🚅', '🚆'],
    nc65: ['🚇', '🚈', '🚉', '🚊', '🚝', '🚞', '🚋', '🚌', '🚍', '🚎', '🚐', '🚑'],
    nc66: ['🚒', '🚓', '🚔', '🚕', '🚖', '🚗', '🚘', '🚙', '🛻', '🚚', '🚛', '🚜'],
    nc67: ['🏎️', '🏍️', '🛵', '🛺', '🚲', '🛴', '🚏', '🛣️', '🛤️', '🛢️', '⛽', '🚨'],
    nc68: ['🚥', '🚦', '🛑', '🚧', '⚓', '⛵', '🛶', '🚤', '🛳️', '⛴️', '🛥️', '🚢'],
    nc69: ['✈️', '🛩️', '🛫', '🛬', '🪂', '💺', '🚁', '🚟', '🚠', '🚡', '🛰️', '🚀'],
    nc70: ['🛸', '🪐', '🌠', '🌌', '⛱️', '🧨', '🎆', '🎇', '🎑', '✨', '🎈', '🎉'],
    nc71: ['🎊', '🎋', '🎍', '🎎', '🎏', '🎐', '🎀', '🎁', '🤿', '🪀', '🪁', '🧿'],
    nc72: ['🎫', '🎟️', '🎖️', '🏆', '🏅', '🥇', '🥈', '🥉', '⚽', '⚾', '🥎', '🏀'],
    nc73: ['🏐', '🏈', '🏉', '🎾', '🥏', '🎳', '🏏', '🏑', '🏒', '🥍', '🏓', '🏸'],
    nc74: ['🥊', '🥋', '🥅', '⛳', '⛸️', '🎣', '🤿', '🎽', '🎿', '🛷', '🥌', '🎯'],
    nc75: ['🪀', '🪃', '🥏', '🎱', '🔮', '🧿', '🪄', '🎮', '🎰', '🎲', '🧩', '🧸'],
    nc76: ['🪅', '🪆', '♠️', '♥️', '♦️', '♣️', '♟️', '🃏', '🀄', '🎴', '🎭', '🖼️'],
    nc77: ['🎨', '🧵', '🪡', '🧶', '🪢', '👓', '🕶️', '🥽', '🥼', '🦺', '👔', '👕'],
    nc78: ['👖', '🧣', '🧤', '🧥', '🧦', '👗', '👘', '🥻', '🩱', '🩲', '🩳', '👙'],
    nc79: ['👚', '👛', '👜', '👝', '🎒', '🩴', '👞', '👟', '🥾', '🥿', '👠', '👡'],
    nc80: ['🩰', '👢', '👑', '👒', '🎩', '🎓', '🧢', '🪖', '⛑️', '💄', '💍', '💼'],
    nc81: ['📱', '📲', '☎️', '📞', '📟', '📠', '🔋', '🔌', '💻', '🖥️', '🖨️', '⌨️'],
    nc82: ['🖱️', '🖲️', '💽', '💾', '💿', '📀', '🧮', '🎥', '📽️', '🎬', '📺', '📷'],
    nc83: ['📸', '📹', '📼', '🔍', '🔎', '🕯️', '💡', '🔦', '🏮', '🪔', '📔', '📕'],
    nc84: ['📖', '🗂️', '📂', '📅', '📆', '🗒️', '📊', '📈', '📉', '🗃️', '🗄️', '🗑️'],
    nc85: ['🔒', '🔓', '🔏', '🔐', '🔑', '🗝️', '🔨', '🪓', '⛏️', '⚒️', '🛠️', '🗡️'],
    nc86: ['⚔️', '🔫', '🏹', '🛡️', '🔧', '🔩', '⚙️', '🗜️', '⚖️', '🦯', '🔗', '⛓️'],
    nc87: ['🧰', '🧲', '⚗️', '🧪', '🧫', '🧬', '🔬', '🔭', '📡', '💉', '🩸', '💊'],
    nc88: ['🩹', '🩺', '🚪', '🛏️', '🛋️', '🪑', '🚽', '🚿', '🛁', '🧴', '🧷', '🧹'],
    nc89: ['🧺', '🧻', '🪣', '🧼', '🪥', '🧽', '🧯', '🛒', '🚬', '⚰️', '🪦', '⚱️'],
    nc90: ['🏧', '🚮', '🚰', '♿', '🚹', '🚺', '🚻', '🚼', '🚾', '🛂', '🛃', '🛄'],
    nc91: ['🛅', '⚠️', '🚸', '⛔', '🚫', '🚳', '🚭', '🚯', '🚱', '🚷', '📵', '🔞'],
    nc92: ['☢️', '☣️', '⬆️', '↗️', '➡️', '↘️', '⬇️', '↙️', '⬅️', '↖️', '↕️', '↔️'],
    nc93: ['↩️', '↪️', '⤴️', '⤵️', '🔃', '🔄', '🔙', '🔚', '🔛', '🔜', '🔝', '🛐'],
    nc94: ['⚛️', '🕉️', '✡️', '☸️', '☪️', '✝️', '☦️', '☮️', '🕎', '🔯', '♈', '♉'],
    nc95: ['♊', '♋', '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓', '⛎', '🔀'],
    nc96: ['🔁', '🔂', '▶️', '⏩', '⏭️', '⏯️', '◀️', '⏪', '⏮️', '🔼', '⏫', '🔽'],
    nc97: ['⏬', '⏸️', '⏹️', '⏺️', '⏏️', '🎦', '🔅', '🔆', '📶', '📳', '📴', '♀️'],
    nc98: ['♂️', '⚧️', '✖️', '➕', '➖', '➗', '♾️', '‼️', '⁉️', '❓', '❔', '❕'],
    nc99: ['❗', '〰️', '💱', '💲', '⚕️', '♻️', '⚜️', '🔱', '📛', '🔰', '⭕', '🟠'],
    nc100:['🟡', '🟢', '🔵', '🟣', '🟤', '⚫', '⚪', '🟥', '🟧', '🟨', '🟩', '🟦']
};

const ALL_NC_EMOJIS = [...new Set([...MEGA_EMOJI_POOL, ...Object.values(SETS).flat()])];
const globalEmojiList = [...new Set([...MEGA_EMOJI_POOL, ...Object.values(emojiArrays).flat()])];

const tripleNcCombos = {
    triple1: ['nc1', 'nc2', 'nc3'],   triple2: ['nc4', 'nc5', 'nc6'],   triple3: ['nc7', 'nc8', 'nc9'],
    triple4: ['nc10', 'nc11', 'nc12'], triple5: ['nc13', 'nc14', 'nc15'], triple6: ['nc16', 'nc17', 'nc18'],
    triple7: ['nc19', 'nc20', 'nc21'], triple8: ['nc22', 'nc23', 'nc24'], triple9: ['nc25', 'nc26', 'nc27'],
    triple10:['nc28', 'nc29', 'nc30'], triple11:['nc81', 'nc82', 'nc83'], triple12:['nc84', 'nc85', 'nc86'],
    triple13:['nc87', 'nc88', 'nc89'], triple14:['nc90', 'nc91', 'nc92'], triple15:['nc93', 'nc94', 'nc95'],
    triple16:['nc1', 'nc4', 'nc7'],   triple17:['nc2', 'nc5', 'nc8'],   triple18:['nc3', 'nc6', 'nc9'],
    triple19:['nc11', 'nc12', 'nc13'], triple20:['nc50', 'nc51', 'nc52'], triple21:['nc53', 'nc54', 'nc55'],
    triple22:['nc56', 'nc57', 'nc58'], triple23:['nc64', 'nc65', 'nc66'], triple24:['nc67', 'nc68', 'nc69'],
    triple25:['nc72', 'nc73', 'nc74'], triple26:['nc77', 'nc78', 'nc79'], triple27:['nc93', 'nc97', 'nc99'],
    triple28:['nc94', 'nc95', 'nc96'], triple29:['nc98', 'nc99', 'nc100'],triple30:['nc31', 'nc41', 'nc71'],
    triple31:['nc20', 'nc40', 'nc60'], triple32:['nc35', 'nc45', 'nc55'], triple33:['nc25', 'nc35', 'nc45'],
    triple34:['nc15', 'nc25', 'nc35'], triple35:['nc5', 'nc15', 'nc25']
};

const fontStyles = {
    double: {
        name: 'Double Strike',
        chars: {
            A:'𝔸',B:'𝔹',C:'ℂ',D:'𝔻',E:'𝔼',F:'𝔽',G:'𝔾',H:'ℍ',I:'𝕀',J:'𝕁',K:'𝕂',L:'𝕃',M:'𝕄',N:'ℕ',O:'𝕆',P:'ℙ',Q:'ℚ',R:'ℝ',S:'𝕊',T:'𝕋',U:'𝕌',V:'𝕍',W:'𝕎',X:'𝕏',Y:'𝕐',Z:'ℤ',
            a:'𝕒',b:'𝕓',c:'𝕔',d:'𝕕',e:'𝕖',f:'𝕗',g:'𝕘',h:'𝕙',i:'𝕚',j:'𝕛',k:'𝕜',l:'𝕝',m:'𝕞',n:'𝕟',o:'𝕠',p:'𝕡',q:'𝕢',r:'𝕣',s:'𝕤',t:'𝕥',u:'𝕦',v:'𝕧',w:'𝕨',x:'𝕩',y:'𝕪',z:'𝕫',
            0:'𝟘',1:'𝟙',2:'𝟚',3:'𝟛',4:'𝟜',5:'𝟝',6:'𝟞',7:'𝟟',8:'𝟠',9:'𝟡'
        }
    },
    mono: {
        name: 'Monospace',
        chars: {
            A:'𝙰',B:'𝙱',C:'𝙲',D:'𝙳',E:'𝙴',F:'𝙵',G:'𝙶',H:'𝙷',I:'𝙸',J:'𝙹',K:'𝙺',L:'𝙻',M:'𝙼',N:'𝙽',O:'𝙾',P:'𝙿',Q:'𝚀',R:'𝚁',S:'𝚂',T:'𝚃',U:'𝚄',V:'𝚅',W:'𝚆',X:'𝚇',Y:'𝚈',Z:'𝚉',
            a:'𝚊',b:'𝚋',c:'𝚌',d:'𝚍',e:'𝚎',f:'𝚏',g:'𝚐',h:'𝚑',i:'𝚒',j:'𝚓',k:'𝚔',l:'𝚕',m:'𝚖',n:'𝚗',o:'𝚘',p:'𝚙',q:'𝚚',r:'𝚛',s:'𝚜',t:'𝚝',u:'𝚞',v:'𝚟',w:'𝚠',x:'𝚡',y:'𝚢',z:'𝚣',
            0:'𝟶',1:'𝟷',2:'𝟸',3:'𝟹',4:'𝟺',5:'𝟻',6:'𝟼',7:'𝟽',8:'𝟾',9:'𝟿'
        }
    },
    script: {
        name: 'Script',
        chars: {
            A:'𝒜',B:'𝐵',C:'𝒞',D:'𝒟',E:'𝐸',F:'𝐹',G:'𝒢',H:'𝐻',I:'𝐼',J:'𝒥',K:'𝒦',L:'𝐿',M:'𝑀',N:'𝒩',O:'𝒪',P:'𝒫',Q:'𝒬',R:'𝑅',S:'𝒮',T:'𝒯',U:'𝒰',V:'𝒱',W:'𝒲',X:'𝒳',Y:'𝒴',Z:'𝒵',
            a:'𝒶',b:'𝒷',c:'𝒸',d:'𝒹',e:'𝑒',f:'𝒻',g:'ℊ',h:'𝒽',i:'𝒾',j:'𝒿',k:'𝓀',l:'𝓁',m:'𝓂',n:'𝓃',o:'𝑜',p:'𝓅',q:'𝓆',r:'𝓇',s:'𝓈',t:'𝓉',u:'𝓊',v:'𝓋',w:'𝓌',x:'𝓍',y:'𝓎',z:'𝓏'
        }
    },
    square: {
        name: 'Square',
        chars: {
            A:'Ａ',B:'Ｂ',C:'Ｃ',D:'Ｄ',E:'Ｅ',F:'Ｆ',G:'Ｇ',H:'Ｈ',I:'Ｉ',J:'Ｊ',K:'Ｋ',L:'Ｌ',M:'Ｍ',N:'Ｎ',O:'Ｏ',P:'Ｐ',Q:'Ｑ',R:'Ｒ',S:'Ｓ',T:'Ｔ',U:'Ｕ',V:'Ｖ',W:'Ｗ',X:'Ｘ',Y:'Ｙ',Z:'Ｚ',
            a:'ａ',b:'ｂ',c:'ｃ',d:'ｄ',e:'ｅ',f:'ｆ',g:'ｇ',h:'ｈ',i:'ｉ',j:'ｊ',k:'ｋ',l:'ｌ',m:'ｍ',n:'ｎ',o:'ｏ',p:'ｐ',q:'ｑ',r:'ｒ',s:'ｓ',t:'ｔ',u:'ｕ',v:'ｖ',w:'ｗ',x:'ｘ',y:'ｙ',z:'ｚ',
            0:'０',1:'１',2:'２',3:'３',4:'４',5:'５',6:'６',7:'７',8:'８',9:'９'
        }
    }
};

function convertToFont(text, fontName) {
    const font = fontStyles[fontName];
    if (!font) return text;
    return [...String(text)].map(ch => font.chars[ch] || font.chars[ch.toUpperCase()] || ch).join('');
}

const fontMap = {
    'A': '𝐀', 'B': '𝐁', 'C': '𝐂', 'D': '𝐃', 'E': '𝐄', 'F': '𝐅', 'G': '𝐆', 'H': '𝐇', 'I': '𝐈', 'J': '𝐉', 'K': '𝐊', 'L': '𝐋', 'M': '𝐌', 'N': '𝐍', 'O': '𝐎', 'P': '𝐏', 'Q': '𝐐', 'R': '𝐑', 'S': '𝐒', 'T': '𝐓', 'U': '𝐔', 'V': '𝐕', 'W': '𝐖', 'X': '𝐗', 'Y': '𝐘', 'Z': '𝐙',
    'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ғ', 'g': 'ɢ', 'h': 'ʜ', 'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ', 'm': 'ᴍ', 'n': 'ɴ', 'o': 'ᴏ', 'p': 'ᴘ', 'q': 'ǫ', 'r': 'ʀ', 's': 's', 't': 'ᴛ', 'u': 'ᴜ', 'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x', 'y': 'ʏ', 'z': 'ᴢ'
};
function styleText(text) {
    if (!text) return text;
    return String(text).replace(/[a-zA-Z]/g, c => fontMap[c] || c);
}

const DRAGON_GLYPH = {
    A:'𝗔',B:'𝗕',C:'𝗖',D:'𝗗',E:'𝗘',F:'𝗙',G:'𝗚',H:'𝗛',I:'𝗜',J:'𝗝',K:'𝗞',L:'𝗟',M:'𝗠',N:'𝗡',O:'𝗢',P:'𝗣',Q:'𝗤',R:'𝗥',S:'𝗦',T:'𝗧',U:'𝗨',V:'𝗩',W:'𝗪',X:'𝗫',Y:'𝗬',Z:'𝗭',
    a:'𝗮',b:'𝗯',c:'𝗰',d:'𝗱',e:'𝗲',f:'𝗳',g:'𝗴',h:'𝗵',i:'𝗶',j:'𝗷',k:'𝗸',l:'𝗹',m:'𝗺',n:'𝗻',o:'𝗼',p:'𝗽',q:'𝗾',r:'𝗿',s:'𝘀',t:'𝘁',u:'𝘂',v:'𝘃',w:'𝘄',x:'𝘅',y:'𝘆',z:'𝘇',
    0:'𝟬',1:'𝟭',2:'𝟮',3:'𝟯',4:'𝟰',5:'𝟱',6:'𝟲',7:'𝟳',8:'𝟴',9:'𝟵'
};
const dark = str => [...String(str)].map(c => DRAGON_GLYPH[c] ?? c).join('');

function render15LineBomb(templateStr, targetName) {
    const cleanTarget = (targetName || '').trim() || 'TARGET';
    const singleLine = templateStr.replace(/\{TARGET\}/g, cleanTarget);
    return Array.from({ length: 15 }, () => `*${singleLine}*`).join('\n\n');
}

function parseTargetAndMs(args, defaultMs = 120) {
    if (!args || args.length === 0) return { target: 'TARGET', ms: defaultMs };
    const last = args[args.length - 1];
    if (/^\d+$/.test(last)) {
        const msVal = parseInt(last, 10);
        const target = args.slice(0, -1).join(' ').trim() || 'TARGET';
        return { target, ms: Math.max(msVal, 10) };
    }
    return { target: args.join(' ').trim() || 'TARGET', ms: defaultMs };
}

const isRateErr = (e) => {
    const msg = (e?.message || '').toLowerCase();
    const code = e?.output?.statusCode;
    return msg.includes('rate') || msg.includes('overlimit') || msg.includes('wait') ||
           msg.includes('spam') || msg.includes('too many') || code === 429 || code === 503;
};

const normalizeJid = jid => String(jid || '').replace(/:\d+(?=@)/, '').trim().toLowerCase();
const extractUserPart = jid => normalizeJid(jid).split('@')[0];
const sameJid = (a, b) => {
    if (!a || !b) return false;
    const na = normalizeJid(a);
    const nb = normalizeJid(b);
    if (na === nb) return true;
    const ua = extractUserPart(na);
    const ub = extractUserPart(nb);
    return !!(ua && ub && ua === ub);
};

const unwrapIncomingMessage = (message) => {
    let current = message;
    for (let i = 0; i < 5; i++) {
        const key = current && Object.keys(current)[0];
        if (key === 'ephemeralMessage' || key === 'viewOnceMessage' ||
            key === 'viewOnceMessageV2' || key === 'documentWithCaptionMessage') {
            current = current[key]?.message || current;
        } else break;
    }
    return current || {};
};

// ==================== CONFIG, ROLES, LOCKS, BURNS & PRIVACY ====================
let userData = readJson(PATH_USERS, { owners: [], subs: {} });
if (!Array.isArray(userData.owners)) userData.owners = [];
if (!userData.subs || typeof userData.subs !== 'object') userData.subs = {};

let lockedUsers = readJson(PATH_LOCKS, {});
if (!lockedUsers || typeof lockedUsers !== 'object') lockedUsers = {};

let burnedUsers = readJson(PATH_BURNED, {});
if (!burnedUsers || typeof burnedUsers !== 'object') burnedUsers = {};

let privateGroups = new Set(readJson(PATH_PRIVACY, []));

const saveUsers = () => writeJson(PATH_USERS, userData);
const saveLocks = () => writeJson(PATH_LOCKS, lockedUsers);
const saveBurned = () => writeJson(PATH_BURNED, burnedUsers);
const savePrivacy = () => writeJson(PATH_PRIVACY, [...privateGroups]);

const isUserLocked = (chat, jid) => {
    if (!chat || !jid) return false;
    const list = lockedUsers[chat];
    return Array.isArray(list) && list.some(u => sameJid(u, jid));
};

const lockUserInChat = (chat, jid) => {
    const n = normalizeJid(jid);
    if (!chat || !n) return false;
    if (!Array.isArray(lockedUsers[chat])) lockedUsers[chat] = [];
    if (!lockedUsers[chat].some(u => sameJid(u, n))) {
        lockedUsers[chat].push(n);
        saveLocks();
        return true;
    }
    return false;
};

const unlockUserInChat = (chat, jid) => {
    if (!chat || !Array.isArray(lockedUsers[chat])) return false;
    const before = lockedUsers[chat].length;
    lockedUsers[chat] = lockedUsers[chat].filter(u => !sameJid(u, jid));
    if (lockedUsers[chat].length !== before) {
        if (!lockedUsers[chat].length) delete lockedUsers[chat];
        saveLocks();
        return true;
    }
    return false;
};

const isUserBurned = (chat, jid) => {
    if (!chat || !jid) return false;
    const list = burnedUsers[chat];
    return Array.isArray(list) && list.some(u => sameJid(u, jid));
};

const burnUserInChat = (chat, jid) => {
    const n = normalizeJid(jid);
    if (!chat || !n) return false;
    if (!Array.isArray(burnedUsers[chat])) burnedUsers[chat] = [];
    if (!burnedUsers[chat].some(u => sameJid(u, n))) {
        burnedUsers[chat].push(n);
        saveBurned();
        return true;
    }
    return false;
};

const unburnUserInChat = (chat, jid) => {
    if (!chat || !Array.isArray(burnedUsers[chat])) return false;
    const before = burnedUsers[chat].length;
    burnedUsers[chat] = burnedUsers[chat].filter(u => !sameJid(u, jid));
    if (burnedUsers[chat].length !== before) {
        if (!burnedUsers[chat].length) delete burnedUsers[chat];
        saveBurned();
        return true;
    }
    return false;
};

let timingMap = readJson(PATH_TIMING, { f1: 0, f2: 0, f3: 0, f4: 0, f5: 0, f6: 0, f7: 0 });
for (const k of ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7']) {
    if (typeof timingMap[k] !== 'number') timingMap[k] = 0;
}

const defaultDelays = {};
for (let i = 1; i <= 100; i++) defaultDelays[`nc${i}`] = 80;
for (let i = 1; i <= 35; i++) defaultDelays[`triple${i}`] = 80;
let ncDelays = { ...defaultDelays, ...readJson(PATH_DELAYS, defaultDelays) };

let prefixConfig = readJson(PATH_PREFIX, { prefix: '.' });
let currentPrefix = prefixConfig.prefix || '.';

const saveTiming = () => writeJson(PATH_TIMING, timingMap);
const saveDelays = () => writeJson(PATH_DELAYS, ncDelays);
const savePrefix = () => writeJson(PATH_PREFIX, { prefix: currentPrefix });

const isOwner = j => userData.owners.some(o => sameJid(o, j));
const isSub   = (j, gId) => Array.isArray(userData.subs[gId]) && userData.subs[gId].some(s => sameJid(s, j));

const grantOwner  = j => { const n = normalizeJid(j); if (n && !userData.owners.some(o => sameJid(o, n))) { userData.owners.push(n); saveUsers(); return true; } return false; };
const revokeOwner = j => { const before = userData.owners.length; userData.owners = userData.owners.filter(o => !sameJid(o, j)); if (userData.owners.length !== before) { saveUsers(); return true; } return false; };
const grantSub    = (j, gId) => { const n = normalizeJid(j); if (!n) return false; if (!userData.subs[gId]) userData.subs[gId] = []; if (!userData.subs[gId].some(s => sameJid(s, n))) { userData.subs[gId].push(n); saveUsers(); return true; } return false; };
const revokeSub   = (j, gId) => { if (!userData.subs[gId]) return false; const before = userData.subs[gId].length; userData.subs[gId] = userData.subs[gId].filter(s => !sameJid(s, j)); if (userData.subs[gId].length !== before) { saveUsers(); return true; } return false; };

// ==================== PERSISTENT TASK & HISTORY STORE ====================
let persistedTasks = readJson(PATH_TASKS, {});
if (!persistedTasks || typeof persistedTasks !== 'object') persistedTasks = {};

let savedMsgHistory = readJson(PATH_MSG_HIST, {});
if (!savedMsgHistory || typeof savedMsgHistory !== 'object') savedMsgHistory = {};

let histSaveTimer = null;
function scheduleSaveMsgHistory(msgHistoryMap) {
    const plain = {};
    for (const [chatId, arr] of msgHistoryMap.entries()) {
        plain[chatId] = arr;
    }
    savedMsgHistory = plain;
    if (histSaveTimer) clearTimeout(histSaveTimer);
    histSaveTimer = setTimeout(() => {
        writeJson(PATH_MSG_HIST, savedMsgHistory);
    }, 500);
}

function flushSaveMsgHistory(msgHistoryMap) {
    if (histSaveTimer) {
        clearTimeout(histSaveTimer);
        histSaveTimer = null;
    }
    const plain = {};
    for (const [chatId, arr] of msgHistoryMap.entries()) {
        plain[chatId] = arr;
    }
    savedMsgHistory = plain;
    writeJson(PATH_MSG_HIST, savedMsgHistory);
}

function persistTask(taskKey, cmd, payload) {
    persistedTasks[taskKey] = { cmd, payload, updatedAt: Date.now() };
    writeJson(PATH_TASKS, persistedTasks);
}

function unpersistTask(taskKey) {
    if (persistedTasks[taskKey]) {
        delete persistedTasks[taskKey];
        writeJson(PATH_TASKS, persistedTasks);
    }
}

function clearPersistedTasksForChat(chat) {
    let changed = false;
    for (const [key, val] of Object.entries(persistedTasks)) {
        if (key.startsWith(`${chat}__`) || val?.payload?.chat === chat) {
            delete persistedTasks[key];
            changed = true;
        }
    }
    if (changed) writeJson(PATH_TASKS, persistedTasks);
}

// ==================== TERMUX .ON / .OFF PROCESS CONTROLLER ====================
function setTermuxPowerState(turnOn) {
    try {
        if (turnOn) {
            if (fs.existsSync(STOP_FLAG_FILE)) fs.unlinkSync(STOP_FLAG_FILE);
            exec('termux-wake-lock 2>/dev/null || true');
            const runnerScript = path.join(HOME_DIR, 'start_leonx.sh');
            const check = spawnSync('pgrep', ['-f', 'start_leonx.sh'], { encoding: 'utf8' });
            const hasRunner = (check.stdout || '').trim().length > 0;
            if (!hasRunner && fs.existsSync(runnerScript)) {
                const logFd = fs.openSync(LOG_FILE, 'a');
                const child = spawn('bash', [runnerScript], {
                    detached: true,
                    stdio: ['ignore', logFd, logFd]
                });
                child.unref();
            }
            return '🟢 *BOT ON*: Termux wake-lock enabled & background runner active.';
        } else {
            fs.writeFileSync(STOP_FLAG_FILE, String(Date.now()));
            exec('termux-wake-unlock 2>/dev/null || true');
            setTimeout(() => {
                exec(`pkill -f "start_leonx.sh" || true; kill -9 ${process.pid}`);
            }, 800);
            return '🔴 *BOT OFF*: Stopping Termux bot & background runner...';
        }
    } catch (e) {
        return `⚠️ Toggle error: ${e.message}`;
    }
}

// ==================== TTS HELPER ====================
let ffmpegBin = null;
for (const candidate of ['ffmpeg', '/data/data/com.termux/files/usr/bin/ffmpeg']) {
    try {
        if (spawnSync(candidate, ['-version'], { encoding: 'utf8' }).status === 0) {
            ffmpegBin = candidate;
            break;
        }
    } catch (_) {}
}

const makeTTS = (text, lang = 'en') => new Promise((res, rej) => {
    if (!gtts) return rej(new Error('node-gtts not installed'));
    const chunks = [];
    gtts(lang).stream(text)
        .on('data', c => chunks.push(c))
        .on('end', () => {
            const mp3 = Buffer.concat(chunks);
            if (ffmpegBin) {
                const r = spawnSync(ffmpegBin, [
                    '-y', '-i', 'pipe:0',
                    '-acodec', 'libopus', '-b:a', '24k',
                    '-vbr', 'on', '-compression_level', '10',
                    '-f', 'ogg', 'pipe:1'
                ], { input: mp3, maxBuffer: 10 * 1024 * 1024 });
                if (r.status === 0 && r.stdout?.length > 0) {
                    return res({ buffer: r.stdout, mimetype: 'audio/ogg; codecs=opus', ptt: true });
                }
            }
            res({ buffer: mp3, mimetype: 'audio/mpeg', ptt: false });
        })
        .on('error', rej);
});

// ==================== MODULAR SUB-MENUS & FULL MASTER MENU ====================
function getPartMenuText(part, p = currentPrefix, hub = null) {
    const fleet = hub?.router?.getAll?.() || [];
    const online = fleet.filter(s => s.online).length;
    const fleetText = fleet.length ? `${online}/${fleet.length} Active` : '1/1 Active';
    const savedTasks = Object.keys(persistedTasks).length;

    const top = (title) => `╔═━─ 𓆩⚡𓆪 ─━═╗
『𓍼ֶָ֢˖ ࣪ꨄ ${title} ⚡ .་༘࿐』
╚═━─ 𖤐🐉𖤐 ─━═╝

╭━━━𓆩 🐉 𝐋𝐄𝐎𝐍𝐗 x 𝐋𝐈𝐎𝐍𝐗 𝐆𝐎𝐃 🐉 𓆪━━━╮
│ ✦ ⚙️ 𝐏𝐫𝐞𝐟𝐢𝐱: [ ${p} ] ⚙️ ꨄ
│ 𖤐 🤖 𝐅𝐥𝐞𝐞𝐭: ${fleetText} 🟢 ꨄ
│ ✦ ♻️ 𝐒𝐚𝐯𝐞𝐝 𝐓𝐚𝐬𝐤𝐬: ${savedTasks} 💾 ✧
╰━━━༺❀༻━━━╯\n`;

    const bot = `\n┈┉┅━❀꧁ 𓆩♡𓆪 ꧂❀━┅┉┈
𖤐 𝐅𝐮𝐥𝐥 𝐌𝐞𝐧𝐮: ${p}menu / ${p}allmenu 📜 • 𝐏𝐚𝐫𝐭𝐬: ${p}menu1 .. ${p}menu8 🧩 𖤐
⋆｡°✩ ❝ 𝐃𝐞𝐬𝐢𝐠𝐧𝐞𝐝 𝐟𝐨𝐫 𝐋𝐄𝐎𝐍𝐗 x 𝐋𝐈𝐎𝐍𝐗 𝐆𝐎𝐃 ~!! 🐉 ❞ ✩°｡⋆`;

    switch (String(part)) {
        case '1':
            return `${top('𝐌𝐄𝐍𝐔 𝟏 • 𝐀𝐂𝐂𝐄𝐒𝐒 & 𝐅𝐋𝐄𝐄𝐓')}
╭━━━𓆩 🔐 𝐀𝐂𝐂𝐄𝐒𝐒 & 𝐅𝐋𝐄𝐄𝐓 🔐 𓆪━━━╮
│ ✦ ${p}admin 👑
│     𝐂𝐥𝐚𝐢𝐦 𝐀𝐝𝐦𝐢𝐧 𝐢𝐧 𝐃𝐌 🔑 | 𝐄𝐱: ${p}admin 👑
│ 𖤐 ${p}unadmin 🚫
│     𝐑𝐞𝐦𝐨𝐯𝐞 𝐎𝐰𝐧𝐞𝐫 𝐀𝐜𝐜𝐞𝐬𝐬 ❌ | 𝐄𝐱: ${p}unadmin 🚫
│ ✦ ${p}sub / ${p}unsub / ${p}rmsub 👤
│     𝐌𝐚𝐧𝐚𝐠𝐞 𝐒𝐮𝐛-𝐔𝐬𝐞𝐫𝐬 🔄 | 𝐄𝐱: ${p}sub 👤 (𝐑𝐞𝐩𝐥𝐲/𝐌𝐞𝐧𝐭𝐢𝐨𝐧)
│ 𖤐 ${p}addbot <num> 📱
│     𝐋𝐢𝐧𝐤 𝐚 𝐍𝐞𝐰 𝐍𝐮𝐦𝐛𝐞𝐫 🔗 | 𝐄𝐱: ${p}addbot 919876543210 📱
│ ✦ ${p}bots / ${p}alive 🤖
│     𝐋𝐢𝐬𝐭 𝐋𝐢𝐧𝐤𝐞𝐝 𝐁𝐨𝐭𝐬 📋 | 𝐄𝐱: ${p}bots 🤖
│ 𖤐 ${p}pre <pfx> 🔧
│     𝐂𝐡𝐚𝐧𝐠𝐞 𝐏𝐫𝐞𝐟𝐢𝐱 ✏️ | 𝐄𝐱: ${p}pre ! 🔧
│ ✦ ${p}on / ${p}off 🟢🔴
│     𝐓𝐞𝐫𝐦𝐮𝐱 𝐖𝐚𝐤𝐞-𝐋𝐨𝐜𝐤 & 𝐏𝐫𝐨𝐜𝐞𝐬𝐬 ⚡ | 𝐄𝐱: ${p}on 🟢
│ 𖤐 global <cmd> 🌐
│     𝐑𝐮𝐧 𝐀𝐜𝐫𝐨𝐬𝐬 𝐅𝐥𝐞𝐞𝐭 𝐢𝐧 𝐃𝐌 🚀 | 𝐄𝐱: global ${p}ping 🌐
╰━━━༺❀༻━━━╯${bot}`;

        case '2':
            return `${top('𝐌𝐄𝐍𝐔 𝟐 • 𝐍𝐀𝐌𝐄 𝐀𝐑𝐒𝐄𝐍𝐀𝐋 (𝐅𝟏-𝐅𝟕 & 𝐀𝐋𝐋𝐍𝐂)')}
╭━━━𓆩 ⚔️ 𝐍𝐀𝐌𝐄 𝐀𝐑𝐒𝐄𝐍𝐀𝐋 ⚔️ 𓆪━━━╮
│ ✦ ${p}f1..${p}f7 [text] 🤡
│     𝟎𝐦𝐬 𝐅𝐚𝐬𝐭 𝐒𝐞𝐭 𝐍𝐂 (𝐟𝟏–𝐟𝟕) ⚡ | 𝐄𝐱: ${p}f1 LIONX 🤡
│ 𖤐 ${p}fstop 🛑
│     𝐒𝐭𝐨𝐩 𝐀𝐥𝐥 𝐒𝐞𝐭 𝐍𝐂 ⏹️ | 𝐄𝐱: ${p}fstop 🛑
│ ✦ ${p}allnc [text] 🐉
│     𝐀𝐥𝐥-𝐄𝐦𝐨𝐣𝐢 𝐂𝐲𝐜𝐥𝐞 • 𝟐𝟓𝟎𝐦𝐬 🔥 | 𝐄𝐱: ${p}allnc LIONX 🐉
│ 𖤐 ${p}stopallnc 🛑
│     𝐒𝐭𝐨𝐩 𝐀𝐥𝐥-𝐄𝐦𝐨𝐣𝐢 𝐂𝐲𝐜𝐥𝐞 ⏹️ | 𝐄𝐱: ${p}stopallnc 🛑
│ ✦ ${p}name [text] 🏷️
│     𝐒𝐮𝐛𝐣𝐞𝐜𝐭 𝐀𝐧𝐧𝐢𝐡𝐢𝐥𝐚𝐭𝐢𝐨𝐧 𝐋𝐨𝐨𝐩 🔄 | 𝐄𝐱: ${p}name LIONX 🏷️
│ 𖤐 ${p}stopname 🛑
│     𝐒𝐭𝐨𝐩 𝐍𝐚𝐦𝐞 𝐀𝐭𝐭𝐚𝐜𝐤 ⏹️ | 𝐄𝐱: ${p}stopname 🛑
│ ✦ ${p}speed [f1-f7] [ms] ⚡
│     𝐂𝐡𝐚𝐧𝐠𝐞 𝐅-𝐒𝐞𝐭 𝐃𝐞𝐥𝐚𝐲 ⏱️ | 𝐄𝐱: ${p}speed f1 0 ⚡
╰━━━༺❀༻━━━╯${bot}`;

        case '3':
            return `${top('𝐌𝐄𝐍𝐔 𝟑 • 𝐂𝐘𝐂𝐋𝐄, 𝐍𝐂𝟏-𝟏𝟎𝟎, 𝐓𝐑𝐈𝐏𝐋𝐄 & 𝐅𝐎𝐍𝐓𝐒')}
╭━━━𓆩 🌀 𝐂𝐘𝐂𝐋𝐄 & 𝐒𝐓𝐘𝐋𝐄𝐃 𝐍𝐂 🌀 𓆪━━━╮
│ ✦ ${p}nc [text] 🔤
│     𝟏𝟓-𝐖𝐨𝐫𝐝 𝐂𝐲𝐜𝐥𝐞 • 𝟎𝐦𝐬 ⚡ | 𝐄𝐱: ${p}nc LIONX 🔤
│ 𖤐 ${p}stopnc 🛑
│     𝐒𝐭𝐨𝐩 𝐖𝐨𝐫𝐝 𝐂𝐲𝐜𝐥𝐞 ⏹️ | 𝐄𝐱: ${p}stopnc 🛑
│ ✦ ${p}conemo [text] 🏳️
│     𝟐𝟎-𝐅𝐥𝐚𝐠 𝐂𝐲𝐜𝐥𝐞 • 𝟎𝐦𝐬 🌍 | 𝐄𝐱: ${p}conemo LIONX 🏳️
│ 𖤐 ${p}stopconemo 🛑
│     𝐒𝐭𝐨𝐩 𝐅𝐥𝐚𝐠 𝐂𝐲𝐜𝐥𝐞 ⏹️ | 𝐄𝐱: ${p}stopconemo 🛑
│ ✦ ${p}ncemo [text] ✨
│     𝐌𝐞𝐠𝐚 𝐄𝐦𝐨𝐣𝐢 𝐂𝐲𝐜𝐥𝐞 • 𝟎𝐦𝐬 🌟 | 𝐄𝐱: ${p}ncemo LIONX ✨
│ 𖤐 ${p}stopncemo 🛑
│     𝐒𝐭𝐨𝐩 𝐄𝐦𝐨𝐣𝐢 𝐂𝐲𝐜𝐥𝐞 ⏹️ | 𝐄𝐱: ${p}stopncemo 🛑
│ ✦ ${p}nc1..nc100 [text] 🔢
│     𝐍𝐮𝐦𝐛𝐞𝐫𝐞𝐝 𝐍𝐂 𝐋𝐨𝐨𝐩 🔥 | 𝐄𝐱: ${p}nc5 LIONX 🔢
│ 𖤐 ${p}triple1..35 [text] 🎰
│     𝐓𝐫𝐢𝐩𝐥𝐞 𝐍𝐂 𝐂𝐨𝐦𝐛𝐨 ⚡ | 𝐄𝐱: ${p}triple1 LIONX 🎰
│ ✦ ${p}unc 🛑
│     𝐒𝐭𝐨𝐩 𝐍𝐮𝐦 & 𝐓𝐫𝐢𝐩𝐥𝐞 𝐍𝐂 ⏹️ | 𝐄𝐱: ${p}unc 🛑
│ 𖤐 ${p}tne <font> <nc#> <txt> <ms> 🎨
│     𝐒𝐭𝐲𝐥𝐞𝐝 𝐍𝐂 ✍️ | 𝐄𝐱: ${p}tne mono nc1 LIONX 150 🎨
│ ✦ ${p}untne 🛑
│     𝐒𝐭𝐨𝐩 𝐒𝐭𝐲𝐥𝐞𝐝 𝐍𝐂 ⏹️ | 𝐄𝐱: ${p}untne 🛑
│ 𖤐 ${p}fonts 🔤
│     𝐒𝐡𝐨𝐰 𝐀𝐥𝐥 𝐀𝐯𝐚𝐢𝐥𝐚𝐛𝐥𝐞 𝐅𝐨𝐧𝐭 𝐍𝐚𝐦𝐞𝐬 📋 | 𝐄𝐱: ${p}fonts 🔤
╰━━━༺❀༻━━━╯${bot}`;

        case '4':
            return `${top('𝐌𝐄𝐍𝐔 𝟒 • 𝐒𝐏𝐀𝐌, 𝐒𝐏𝐀𝐌𝐗 & 𝐃𝐓𝐗')}
╭━━━𓆩 💬 𝐒𝐏𝐀𝐌, 𝐒𝐏𝐀𝐌𝐗 & 𝐃𝐓𝐗 💬 𓆪━━━╮
│ ✦ ${p}spam [target] [ms] / [txt] 💣
│     𝟏𝟓-𝐋𝐢𝐧𝐞 𝟒-𝐖𝐚𝐫 / 𝐄𝐦𝐨𝐣𝐢 𝐒𝐩𝐚𝐦 🔥 | 𝐄𝐱: ${p}spam TARGET 200 💣
│ 𖤐 ${p}stopspam / ${p}stop 🛑
│     𝐒𝐭𝐨𝐩 𝐒𝐩𝐚𝐦 𝐋𝐨𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}stopspam 🛑
│ ✦ ${p}spamfast [delay] [txt] 🚀
│     𝐂𝐡𝐚𝐨𝐬 𝐈𝐧𝐬𝐭𝐚𝐧𝐭 𝐒𝐩𝐞𝐞𝐝 𝐒𝐩𝐚𝐦 💨 | 𝐄𝐱: ${p}spamfast 0 LIONX 🚀
│ 𖤐 ${p}stopspamfast 🛑
│     𝐒𝐭𝐨𝐩 𝐒𝐩𝐚𝐦𝐅𝐚𝐬𝐭 ⏹️ | 𝐄𝐱: ${p}stopspamfast 🛑
│ ✦ ${p}spamx @user 🎯
│     𝟐-𝐒𝐭𝐞𝐩 𝐓𝐚𝐫𝐠𝐞𝐭 𝐄𝐱𝐞𝐜𝐮𝐭𝐢𝐨𝐧 💀 | 𝐄𝐱: ${p}spamx @user 🎯
│ 𖤐 ${p}stopspamx 🛑
│     𝐒𝐭𝐨𝐩 𝐒𝐩𝐚𝐦𝐗 𝐀𝐜𝐫𝐨𝐬𝐬 𝐅𝐥𝐞𝐞𝐭 ⏹️ | 𝐄𝐱: ${p}stopspamx 🛑
│ ✦ ${p}dtx [txt] [ms] 💣
│     𝐓𝐡𝐞 𝐃𝐞𝐥𝐚𝐲𝐞𝐝 𝐏𝐚𝐢𝐧 𝐌𝐚𝐭𝐫𝐢𝐱 ⏱️ | 𝐄𝐱: ${p}dtx Boom 100 💣
│ 𖤐 ${p}stopdtx 🛑
│     𝐒𝐭𝐨𝐩 𝐃𝐓𝐗 𝐋𝐨𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}stopdtx 🛑
│ ✦ ${p}txt [text] [ms] ⌨️
│     𝐓𝐢𝐦𝐞𝐝 𝐓𝐞𝐱𝐭 𝐋𝐨𝐨𝐩 ⚡ | 𝐄𝐱: ${p}txt Hello 100 ⌨️
│ 𖤐 ${p}stoptxt / ${p}untxt 🛑
│     𝐒𝐭𝐨𝐩 𝐓𝐢𝐦𝐞𝐝 𝐓𝐞𝐱𝐭 ⏹️ | 𝐄𝐱: ${p}stoptxt 🛑
╰━━━༺❀༻━━━╯${bot}`;

        case '5':
            return `${top('𝐌𝐄𝐍𝐔 𝟓 • 𝐇𝐔𝐍𝐓, 𝐒𝐋𝐈𝐃𝐄 & 𝐀𝐔𝐓𝐎')}
╭━━━𓆩 🎯 𝐇𝐔𝐍𝐓, 𝐒𝐋𝐈𝐃𝐄 & 𝐀𝐔𝐓𝐎 🎯 𓆪━━━╮
│ ✦ ${p}target @user 🎯
│     𝐋𝐨𝐜𝐤 𝐕𝐢𝐜𝐭𝐢𝐦 & 𝐄𝐱𝐞𝐜𝐮𝐭𝐞 𝐇𝐮𝐧𝐭 ⛓️ | 𝐄𝐱: ${p}target @user 🎯
│ 𖤐 ${p}stoptarget 🛑
│     𝐑𝐞𝐥𝐞𝐚𝐬𝐞 𝐓𝐚𝐫𝐠𝐞𝐭 ⏹️ | 𝐄𝐱: ${p}stoptarget 🛑
│ ✦ ${p}slide [text] [ms] ↩️
│     𝐑𝐞𝐩𝐥𝐲 𝐋𝐨𝐨𝐩 • 𝟏𝐦𝐬+ ⚡ | 𝐄𝐱: ${p}slide Kya haal 50 ↩️
│ 𖤐 ${p}stopslide / ${p}uns 🛑
│     𝐒𝐭𝐨𝐩 𝐑𝐞𝐩𝐥𝐲 𝐋𝐨𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}stopslide 🛑
│ ✦ ${p}s [text] [ms] ⚡
│     𝐐𝐮𝐢𝐜𝐤 𝐒𝐥𝐢𝐝𝐞 / 𝐑𝐞𝐩𝐥𝐲 𝐒𝐭𝐫𝐢𝐤𝐞 🔁 | 𝐄𝐱: ${p}s Bol 1000 ⚡
│ 𖤐 ${p}replyall [txt] 📥
│     𝐇𝐮𝐧𝐭 𝐄𝐯𝐞𝐫𝐲 𝐈𝐧𝐜𝐨𝐦𝐢𝐧𝐠 𝐌𝐬𝐠 🕳️ | 𝐄𝐱: ${p}replyall Hi 📥
│ ✦ ${p}stopreplyall 🛑
│     𝐒𝐭𝐨𝐩 𝐑𝐞𝐩𝐥𝐲-𝐀𝐥𝐥 ⏹️ | 𝐄𝐱: ${p}stopreplyall 🛑
│ 𖤐 ${p}autoreply [txt] 🤖
│     𝐃𝐞𝐦𝐨𝐧𝐢𝐜 𝐀𝐮𝐭𝐨-𝐑𝐞𝐬𝐩𝐨𝐧𝐬𝐞 👁️ | 𝐄𝐱: ${p}autoreply 🤖
│ ✦ ${p}swipe [reply] 🔁
│     𝐀𝐮𝐭𝐨 𝐑𝐞𝐩𝐥𝐲 𝐌𝐨𝐝𝐞 💬 | 𝐄𝐱: ${p}swipe Dekh liya 🔁
│ 𖤐 ${p}stopswipe 🛑
│     𝐒𝐭𝐨𝐩 𝐒𝐰𝐢𝐩𝐞 𝐌𝐨𝐝𝐞 ⏹️ | 𝐄𝐱: ${p}stopswipe 🛑
│ ✦ ${p}auto [on/off/emoji] ⭐
│     𝐅𝐚𝐬𝐭 𝐌𝐞𝐠𝐚-𝐄𝐦𝐨𝐣𝐢 𝐂𝐲𝐜𝐥𝐞 𝐑𝐞𝐚𝐜𝐭 🎭 | 𝐄𝐱: ${p}auto on ⭐
╰━━━༺❀༻━━━╯${bot}`;

        case '6':
            return `${top('𝐌𝐄𝐍𝐔 𝟔 • 𝐆𝐑𝐎𝐔𝐏, 𝐆𝐂𝐏𝐅𝐏, 𝐃𝐄𝐒𝐂 & 𝐏𝐎𝐋𝐋')}
╭━━━𓆩 🧩 𝐆𝐑𝐎𝐔𝐏 & 𝐏𝐎𝐋𝐋 🧩 𓆪━━━╮
│ ✦ ${p}fdesc [text] 📝
│     𝐅𝐚𝐬𝐭 𝐃𝐞𝐬𝐜 𝐋𝐨𝐨𝐩 ⚡ | 𝐄𝐱: ${p}fdesc Active 📝
│ 𖤐 ${p}stopfdesc / ${p}fdescoff 🛑
│     𝐒𝐭𝐨𝐩 𝐅𝐚𝐬𝐭 𝐃𝐞𝐬𝐜 𝐋𝐨𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}stopfdesc 🛑
│ ✦ ${p}desc [text] ⚡
│     𝐁𝐥𝐨𝐨𝐝𝐲 𝐃𝐞𝐬𝐜𝐫𝐢𝐩𝐭𝐢𝐨𝐧 𝐁𝐥𝐢𝐭𝐳 📝 | 𝐄𝐱: ${p}desc LIONX ⚡
│ 𖤐 ${p}stopdesc 🛑
│     𝐒𝐭𝐨𝐩 𝐃𝐞𝐬𝐜 𝐒𝐩𝐚𝐦 ⏹️ | 𝐄𝐱: ${p}stopdesc 🛑
│ ✦ ${p}gcpfp 🖼️
│     𝐔𝐧𝐥𝐢𝐦𝐢𝐭𝐞𝐝 • 𝐑𝐞𝐩𝐥𝐲 𝐈𝐦𝐠 📸 | 𝐄𝐱: ${p}gcpfp 🖼️ (𝐑𝐞𝐩𝐥𝐲 𝐈𝐦𝐠)
│ 𖤐 ${p}stopgcpfp / ${p}stoppfp 🛑
│     𝐒𝐭𝐨𝐩 𝐆𝐫𝐨𝐮𝐩 𝐏𝐅𝐏 𝐋𝐨𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}stoppfp 🛑
│ ✦ ${p}tagall 📣
│     𝐓𝐚𝐠 𝐀𝐥𝐥 𝐌𝐞𝐦𝐛𝐞𝐫𝐬 👥 | 𝐄𝐱: ${p}tagall 📣
│ 𖤐 ${p}kickall 👢
│     𝐑𝐞𝐦𝐨𝐯𝐞 𝐍𝐨𝐧-𝐀𝐝𝐦𝐢𝐧𝐬 🛡️ | 𝐄𝐱: ${p}kickall 👢
│ ✦ ${p}leave 🚪
│     𝐋𝐞𝐚𝐯𝐞 𝐆𝐫𝐨𝐮𝐩 👋 | 𝐄𝐱: ${p}leave 🚪
│ 𖤐 ${p}dm [num] [txt] 📲
│     𝐈𝐧𝐛𝐨𝐱 𝐁𝐥𝐢𝐭𝐳 𝐒𝐭𝐫𝐢𝐤𝐞 💥 | 𝐄𝐱: ${p}dm 919999999999 Hi 📲
│ ✦ ${p}poll / ${p}mpoll 📊
│     𝐒𝐢𝐧𝐠𝐥𝐞 / 𝐌𝐮𝐥𝐭𝐢 𝐕𝐨𝐭𝐞 𝐏𝐨𝐥𝐥 🗳️ | 𝐄𝐱: ${p}poll Q? | A | B 📊
│ 𖤐 ${p}pollatk / ${p}stoppoll 🔥
│     𝐓𝐢𝐦𝐞𝐝 𝐏𝐨𝐥𝐥 𝐋𝐨𝐨𝐩 / 𝐒𝐭𝐨𝐩 ⏱️ | 𝐄𝐱: ${p}pollatk Q|A|B|1000 🔥
╰━━━༺❀༻━━━╯${bot}`;

        case '7':
            return `${top('𝐌𝐄𝐍𝐔 𝟕 • 𝐆𝐔𝐀𝐑𝐃, 𝐋𝐎𝐂𝐊, 𝐁𝐔𝐑𝐍 & 𝐏𝐑𝐈𝐕𝐀𝐂𝐘')}
╭━━━𓆩 🛡️ 𝐆𝐔𝐀𝐑𝐃 & 𝐁𝐔𝐑𝐍 🛡️ 𓆪━━━╮
│ ✦ ${p}lock @user 🔒
│     𝐀𝐮𝐭𝐨-𝐃𝐞𝐥𝐞𝐭𝐞 𝐓𝐚𝐫𝐠𝐞𝐭 𝐌𝐬𝐠𝐬 🚫 | 𝐄𝐱: ${p}lock 🔒 (𝐑𝐞𝐩𝐥𝐲/𝐌𝐞𝐧𝐭𝐢𝐨𝐧)
│ 𖤐 ${p}unlock @user 🔓
│     𝐑𝐞𝐥𝐞𝐚𝐬𝐞 𝐅𝐫𝐨𝐦 𝐋𝐨𝐜𝐤 🕊️ | 𝐄𝐱: ${p}unlock 🔓 (𝐑𝐞𝐩𝐥𝐲/𝐌𝐞𝐧𝐭𝐢𝐨𝐧)
│ ✦ ${p}lockall 🛡️
│     𝐋𝐨𝐜𝐤 𝐍𝐨𝐧-𝐀𝐝𝐦𝐢𝐧 𝐌𝐞𝐦𝐛𝐞𝐫𝐬 🏰 | 𝐄𝐱: ${p}lockall 🛡️
│ 𖤐 ${p}unlockall 🗝️
│     𝐔𝐧𝐥𝐨𝐜𝐤 𝐀𝐥𝐥 𝐋𝐨𝐜𝐤𝐞𝐝 𝐔𝐬𝐞𝐫𝐬 🌐 | 𝐄𝐱: ${p}unlockall 🗝️
│ ✦ ${p}burn @user 🔥
│     𝟑𝐗 𝐁𝐥𝐨𝐜𝐤/𝐔𝐧𝐛𝐥𝐨𝐜𝐤 𝐁𝐮𝐫𝐧 𝐋𝐨𝐨𝐩 ⚠️ | 𝐄𝐱: ${p}burn @user 🔥
│ 𖤐 ${p}unburn / ${p}ub 💧
│     𝐏𝐮𝐫𝐠𝐞 𝐁𝐮𝐫𝐧 / 𝐔𝐧𝐛𝐮𝐫𝐧 𝐔𝐬𝐞𝐫 ✨ | 𝐄𝐱: ${p}unburn 💧
│ ✦ ${p}private / ${p}public 🥷
│     𝐆𝐫𝐨𝐮𝐩 𝐏𝐫𝐢𝐯𝐚𝐜𝐲 𝐂𝐨𝐧𝐭𝐫𝐨𝐥 👁️ | 𝐄𝐱: ${p}private 🥷
│ 𖤐 ${p}del / ${p}dele / ${p}delall / ${p}deleall 🗑️
│     𝐃𝐞𝐥𝐞𝐭𝐞 𝐌𝐬𝐠𝐬 / 𝐇𝐢𝐬𝐭𝐨𝐫𝐲 🧹 | 𝐄𝐱: ${p}del 🗑️ (𝐑𝐞𝐩𝐥𝐲 𝐌𝐬𝐠)
│ ✦ ${p}pin 📌
│     𝐃𝐞𝐚𝐭𝐡 𝐒𝐭𝐫𝐢𝐤𝐞 𝐂𝐨𝐮𝐧𝐭𝐞𝐫-𝐏𝐢𝐧 🎯 | 𝐄𝐱: ${p}pin 📌 (𝐑𝐞𝐩𝐥𝐲 𝐌𝐬𝐠)
╰━━━༺❀༻━━━╯${bot}`;

        case '8':
            return `${top('𝐌𝐄𝐍𝐔 𝟖 • 𝐌𝐄𝐃𝐈𝐀, 𝐕𝐎𝐈𝐂𝐄 & 𝐒𝐘𝐒𝐓𝐄𝐌')}
╭━━━𓆩 🎤 𝐌𝐄𝐃𝐈𝐀 & 𝐒𝐘𝐒𝐓𝐄𝐌 🎤 𓆪━━━╮
│ ✦ ${p}tts [text] 🎙️
│     𝐒𝐞𝐧𝐝 𝐕𝐨𝐢𝐜𝐞 𝐍𝐨𝐭𝐞 🔊 | 𝐄𝐱: ${p}tts Namaste 🎙️
│ 𖤐 ${p}ttsatk [text] [ms] 📢
│     𝐕𝐨𝐢𝐜𝐞 𝐋𝐨𝐨𝐩 🔁 | 𝐄𝐱: ${p}ttsatk Jaldi 2000 📢
│ ✦ ${p}unttsatk 🛑
│     𝐒𝐭𝐨𝐩 𝐕𝐨𝐢𝐜𝐞 𝐋𝐨𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}unttsatk 🛑
│ 𖤐 ${p}pic / ${p}pcspm [ms] 📸
│     𝐈𝐦𝐚𝐠𝐞 𝐋𝐨𝐨𝐩 (𝐑𝐞𝐩𝐥𝐲) 🖼️ | 𝐄𝐱: ${p}pic 500 📸
│ ✦ ${p}unpic / ${p}stoppc 🛑
│     𝐒𝐭𝐨𝐩 𝐈𝐦𝐚𝐠𝐞 𝐋𝐨𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}unpic 🛑
│ 𖤐 ${p}stspm / ${p}stopst 🎭
│     𝐒𝐭𝐢𝐜𝐤𝐞𝐫 𝐋𝐨𝐨𝐩 / 𝐒𝐭𝐨𝐩 ⏹️ | 𝐄𝐱: ${p}stspm 🎭 (𝐑𝐞𝐩𝐥𝐲 𝐒𝐭𝐢𝐜𝐤𝐞𝐫)
│ ✦ ${p}playsong [name] 🎶
│     𝐒𝐞𝐚𝐫𝐜𝐡 & 𝐒𝐞𝐧𝐝 𝐒𝐨𝐧𝐠 𝐕𝐍 🎧 | 𝐄𝐱: ${p}playsong Kesariya 🎶
│ 𖤐 ${p}playvid [name] 🎬
│     𝐒𝐞𝐚𝐫𝐜𝐡 & 𝐒𝐞𝐧𝐝 𝐕𝐢𝐝𝐞𝐨 📽️ | 𝐄𝐱: ${p}playvid Status 🎬
│ ✦ ${p}playpic [name] 🖼️
│     𝐒𝐞𝐚𝐫𝐜𝐡 & 𝐒𝐞𝐧𝐝 𝐈𝐦𝐚𝐠𝐞 👁️ | 𝐄𝐱: ${p}playpic Wolf 🖼️
│ 𖤐 ${p}ping / ${p}status / ${p}sys 💻
│     𝐒𝐭𝐚𝐭𝐮𝐬, 𝐏𝐢𝐧𝐠 & 𝐒𝐲𝐬𝐭𝐞𝐦 𝐒𝐩𝐞𝐜𝐬 📊 | 𝐄𝐱: ${p}status 💻
│ ✦ ${p}runtime / ${p}restart / ${p}wipe / ${p}clear 🔄
│     𝐑𝐮𝐧𝐭𝐢𝐦𝐞, 𝐑𝐞𝐛𝐨𝐨𝐭 & 𝐖𝐢𝐩𝐞 🧹 | 𝐄𝐱: ${p}wipe 🧹
│ 𖤐 ${p}killall / ${p}stopall / ${p}globalstop ☢️
│     𝐒𝐭𝐨𝐩 𝐀𝐜𝐭𝐢𝐯𝐞 𝐋𝐨𝐨𝐩𝐬 / 𝐒𝐡𝐮𝐭𝐝𝐨𝐰𝐧 ⛔ | 𝐄𝐱: ${p}killall 🛑
╰━━━༺❀༻━━━╯${bot}`;

        default:
            return getFullMasterMenuText(p, hub);
    }
}

function getFullMasterMenuText(p = currentPrefix, hub = null) {
    const fleet = hub?.router?.getAll?.() || [];
    const online = fleet.filter(s => s.online).length;
    const fleetText = fleet.length ? `${online}/${fleet.length} Active` : '1/1 Active';
    const savedTasks = Object.keys(persistedTasks).length;

    return `╔═━─ 𓆩⚡𓆪 ─━═╗
『𓍼ֶָ֢˖ ࣪ꨄ 𝐋𝐄𝐎𝐍𝐗 x 𝐋𝐈𝐎𝐍𝐗 𝐆𝐎𝐃 𝐔𝐋𝐓𝐈𝐌𝐀𝐓𝐄 𝐌𝐄𝐍𝐔 ⚡ .་༘࿐』
╚═━─ 𖤐🐉𖤐 ─━═╝

╭━━━𓆩 🐉 𝐋𝐄𝐎𝐍𝐗 x 𝐋𝐈𝐎𝐍𝐗 𝐆𝐎𝐃 𝐄𝐍𝐆𝐈𝐍𝐄 🐉 𓆪━━━╮
│ ✦ 🤖 𝐁𝐨𝐭: 𝐋𝐄𝐎𝐍𝐗 x 𝐋𝐈𝐎𝐍𝐗 𝐆𝐎𝐃 𝐔𝐋𝐓𝐑𝐀 🤖 ~!!ꨄ
│ 𖤐 👑 𝐎𝐰𝐧𝐞𝐫: 𝐅𝐢𝐫𝐬𝐭 𝐀𝐝𝐦𝐢𝐧 / 𝐎𝐰𝐧𝐞𝐫 👑 ✧
│ ✦ ⚙️ 𝐏𝐫𝐞𝐟𝐢𝐱: [ ${p} ] ⚙️ ꨄ
│ 𖤐 🟢 𝐌𝐨𝐝𝐞: 𝐅𝐚𝐬𝐭 + 𝐇𝐒𝐄𝐄 + 𝐀𝐮𝐭𝐨-𝐑𝐞𝐬𝐮𝐦𝐞 ♻️ ✧
│ ✦ 🤖 𝐅𝐥𝐞𝐞𝐭: ${fleetText} 🟢 ꨄ
│ 𖤐 ♻️ 𝐒𝐚𝐯𝐞𝐝 𝐓𝐚𝐬𝐤𝐬: ${savedTasks} 💾 ✧
╰━━━༺❀༻━━━╯

╭━━━𓆩 🧩 𝐒𝐔𝐁-𝐌𝐄𝐍𝐔 𝐏𝐀𝐑𝐓𝐒 🧩 𓆪━━━╮
│ ✦ ${p}menu1  → Access & Fleet      │ 𖤐 ${p}menu2  → Name Arsenal (f1-f7)
│ ✦ ${p}menu3  → Cycle, NC & Fonts   │ 𖤐 ${p}menu4  → Spam, SpamX & DTX
│ ✦ ${p}menu5  → Hunt, Slide & Auto  │ 𖤐 ${p}menu6  → Group, PFP, Desc & Poll
│ ✦ ${p}menu7  → Guard, Lock & Burn  │ 𖤐 ${p}menu8  → Media, Voice & System
│ ✦ ${p}menu / ${p}allmenu → Full Master Menu 📜
╰━━━༺❀༻━━━╯

╭━━━𓆩 ⚔️ 𝐍𝐂 & 𝐀𝐔𝐓𝐎 (𝐌𝐄𝐆𝐀 𝐄𝐌𝐎𝐉𝐈 𝐂𝐘𝐂𝐋𝐄) ⚔️ 𓆪━━━╮
│ ✦ ${p}nc [text] / ${p}stopnc 🔤
│     𝐌𝐞𝐠𝐚-𝐄𝐦𝐨𝐣𝐢 & 𝐖𝐨𝐫𝐝 𝐍𝐂 • 𝟎𝐦𝐬 ⚡ | 𝐄𝐱: ${p}nc LIONX 🔤
│ 𖤐 ${p}ncemo [text] / ${p}stopncemo ✨
│     𝐀𝐥𝐥-𝐄𝐦𝐨𝐣𝐢 𝐍𝐂 𝐂𝐲𝐜𝐥𝐞 • 𝟎𝐦𝐬 🌟 | 𝐄𝐱: ${p}ncemo LIONX ✨
│ ✦ ${p}conemo [text] / ${p}stopconemo 🏳️
│     𝐅𝐥𝐚𝐠 𝐍𝐂 𝐂𝐲𝐜𝐥𝐞 • 𝟎𝐦𝐬 🌍 | 𝐄𝐱: ${p}conemo LIONX 🏳️
│ 𖤐 ${p}allnc [text] / ${p}stopallnc 🐉
│     𝐀𝐥𝐥-𝐄𝐦𝐨𝐣𝐢 𝐂𝐲𝐜𝐥𝐞 • 𝟐𝟓𝟎𝐦𝐬 🔥 | 𝐄𝐱: ${p}allnc LIONX 🐉
│ ✦ ${p}nc1..${p}nc100 [text] / ${p}triple1..35 / ${p}unc 🔢
│     𝐍𝐮𝐦𝐛𝐞𝐫𝐞𝐝 & 𝐓𝐫𝐢𝐩𝐥𝐞 𝐍𝐂 𝐋𝐨𝐨𝐩 🔥 | 𝐄𝐱: ${p}nc1 LIONX 🔢
│ 𖤐 ${p}tne <font> <nc#> <txt> <ms> / ${p}untne 🎨
│     𝐒𝐭𝐲𝐥𝐞𝐝 𝐍𝐂 ✍️ | 𝐄𝐱: ${p}tne mono nc1 LIONX 150 🎨
│ ✦ ${p}fonts 🔤
│     𝐒𝐡𝐨𝐰 𝐀𝐥𝐥 𝐅𝐨𝐧𝐭 𝐍𝐚𝐦𝐞𝐬 & 𝐏𝐫𝐞𝐯𝐢𝐞𝐰 📋 | 𝐄𝐱: ${p}fonts 🔤
│ 𖤐 ${p}auto [on/off/emoji] ⭐
│     𝐅𝐚𝐬𝐭 𝐀𝐮𝐭𝐨-𝐑𝐞𝐚𝐜𝐭 (𝐄𝐯𝐞𝐫𝐲 𝐌𝐬𝐠, 𝐍𝐞𝐰 𝐄𝐦𝐨𝐣𝐢!) 🎭 | 𝐄𝐱: ${p}auto on ⭐
╰━━━༺❀༻━━━╯

┈┉┅━❀꧁ 𓆩♡𓆪 ꧂❀━┅┉┈
𖤐 𝐅𝐚𝐬𝐭 ⚡ • 𝐒𝐥𝐢𝐝𝐞 ↩️ • 𝐇𝐒𝐄𝐄 🚀 • 𝐀𝐮𝐭𝐨-𝐑𝐞𝐬𝐮𝐦𝐞 ♻️ 𖤐
⋆｡°✩ ❝ 𝐃𝐞𝐬𝐢𝐠𝐧𝐞𝐝 𝐟𝐨𝐫 𝐋𝐄𝐎𝐍𝐗 x 𝐋𝐈𝐎𝐍𝐗 𝐆𝐎𝐃 ~!! 🐉 ❞ ✩°｡⋆`;
}

// ==================== ROUTER ====================
class Router {
    constructor() {
        this.registry = new Map();
        this.processed = new Map();
        setInterval(() => {
            const now = Date.now();
            for (const [k, v] of this.processed) {
                if (now - v > 90000) this.processed.delete(k);
            }
        }, 90000);
    }

    attach(id, session) { this.registry.set(id, session); }
    detach(id) { this.registry.delete(id); }

    dedupe(msgId) {
        if (!msgId) return true;
        if (this.processed.has(msgId)) return false;
        this.processed.set(msgId, Date.now());
        return true;
    }

    getAll() { return [...this.registry.values()]; }
    getAlive() { return [...this.registry.values()].filter(s => s.online); }
    getPrimary() { return this.getAlive()[0] || null; }

    async push(cmd, payload, fromId, notify = true) {
        const alive = this.getAlive();
        await Promise.all(alive.map(s =>
            s.handle(cmd, payload, s.id === fromId && notify).catch(e => console.error(`[${s.id}]`, e.message))
        ));
    }

    async pushAll(cmd, payload, fromId, notify = true) {
        const all = this.getAlive();
        await Promise.all(all.map(s =>
            s.handle(cmd, payload, s.id === fromId && notify).catch(e => console.error(`[${s.id}]`, e.message))
        ));
    }
}

// ==================== UNIFIED SESSION ====================
class Session {
    constructor(id, phone, hub, notifyJid = null, useQR = false) {
        this.id = id;
        this.displayId = id === 'Bot_1' ? '𝐒𝐔𝐏𝐄𝐑 𝐁𝐎𝐓' : id.replace('Bot_', '𝐁𝐎𝐓 ');
        this.phone = phone;
        this.hub = hub;
        this.notifyJid = notifyJid;
        this.useQR = useQR;
        this.socket = null;
        this.online = false;
        this.self = null;
        this.selfLid = null;
        this.didPair = false;
        this.resumedOnce = false;
        this.isSuppressed = false;
        this.autoReactMode = null; // null | 'cycle' | string(emoji)
        this.autoReactIdx = 0;

        this.nameLoops = new Map();
        this.wordLoop = new Map();
        this.flagLoop = new Map();
        this.emojiLoop = new Map();
        this.spamLoop = new Map();
        this.spamFastLoop = new Map();
        this.swipeLoop = new Map();
        this.txtLoop = new Map();
        this.slideLoop = new Map();
        this.allNcLoop = new Map();
        this.fdescLoop = new Map();
        this.gcpfpLoop = new Map();
        this.voiceLoop = new Map();
        this.imgLoop = new Map();
        this.stickerLoop = new Map();
        this.pollLoop = new Map();
        this.tneLoop = new Map();
        this.targetLoop = new Map();
        this.autoReplyLoop = new Map();
        this.replyAllLoop = new Map();
        this.tagallLoop = new Map();
        this.spamXLoop = new Map();
        this.pendingSpamX = new Map();

        this.msgHistory = new Map();
        for (const [chatId, arr] of Object.entries(savedMsgHistory)) {
            if (Array.isArray(arr) && arr.length) {
                this.msgHistory.set(chatId, arr.slice(-2500));
            }
        }
    }

    trackMessage(chat, msg) {
        if (!chat || !msg?.key?.id) return;
        const isGroup = chat.endsWith('@g.us');
        const sender = msg.key.fromMe
            ? (this.self || chat)
            : (isGroup ? (msg.key.participant || chat) : chat);

        if (!this.msgHistory.has(chat)) this.msgHistory.set(chat, []);
        const arr = this.msgHistory.get(chat);

        if (!arr.some(m => m.id === msg.key.id)) {
            arr.push({
                key: {
                    remoteJid: chat,
                    id: msg.key.id,
                    fromMe: !!msg.key.fromMe,
                    ...(msg.key.participant ? { participant: msg.key.participant } : {})
                },
                id: msg.key.id,
                sender,
                fromMe: !!msg.key.fromMe
            });
            if (arr.length > 2500) arr.splice(0, arr.length - 2500);
            scheduleSaveMsgHistory(this.msgHistory);
        }
    }

    stopAllLocal(chat = null) {
        const stopMap = (map, matcher) => {
            for (const [k, v] of [...map.entries()]) {
                if (!chat || matcher(k, v)) {
                    if (v && typeof v === 'object') {
                        if ('on' in v) v.on = false;
                        if ('live' in v) v.live = false;
                        if ('active' in v) v.active = false;
                    }
                    map.delete(k);
                }
            }
        };
        stopMap(this.nameLoops, k => k.startsWith(`${chat}__`));
        stopMap(this.wordLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.flagLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.emojiLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.spamLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.spamFastLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.swipeLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.txtLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.slideLoop, (_, v) => v?.room === chat);
        stopMap(this.allNcLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.fdescLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.gcpfpLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.voiceLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.imgLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.stickerLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.pollLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.tneLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.targetLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.autoReplyLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.replyAllLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.tagallLoop, k => k.startsWith(`${chat}__`));
        stopMap(this.spamXLoop, k => k.startsWith(`${chat}__`));
        for (const k of [...this.pendingSpamX.keys()]) {
            if (!chat || k.startsWith(`${chat}_`)) this.pendingSpamX.delete(k);
        }
        if (!chat) this.autoReactMode = null;
    }

    async resumePersistedTasks() {
        const entries = Object.values(persistedTasks);
        if (!entries.length) return;
        console.log(`[${this.id}] ♻️ Resuming ${entries.length} saved task(s)...`);
        for (const item of entries) {
            if (!item?.cmd || !item?.payload) continue;
            if (item.cmd === 'slide_start' && !item.payload.refMsg) continue;
            await this.handle(item.cmd, item.payload, false).catch(() => {});
            await delay(80);
        }
    }

    async _sendPairCode(code) {
        const msg =
            `⚡ *PAIRING CODE (${this.id})*\n\n` +
            `🔑 Code: *${code}*\n` +
            `📱 Number: +${this.phone}\n` +
            `WhatsApp > Linked Devices > Link with phone number`;
        for (let attempt = 0; attempt < 3; attempt++) {
            const first = this.hub.router.getPrimary();
            if (first && first.socket && first.online && this.notifyJid) {
                try {
                    await first.socket.sendMessage(this.notifyJid, { text: msg });
                    return;
                } catch (_) {}
            }
            await delay(2000);
        }
        console.log(`\n[${this.id}] 🔑 PAIR CODE: ${code}\n`);
    }

    async init() {
        try {
            const authDir = path.join(AUTH_DIR, this.id);
            ensureDir(authDir);
            const { state, saveCreds } = await useMultiFileAuthState(authDir);
            const { version } = await fetchLatestBaileysVersion();
            const pairNeeded = !state.creds.registered;

            this.socket = makeWASocket({
                auth: state,
                version,
                logger: pino({ level: 'silent' }),
                browser: this.useQR ? ['Ubuntu', 'Chrome', '20.0.04'] : Browsers.macOS('Safari'),
                printQRInTerminal: this.useQR,
                connectTimeoutMs: 60000,
                defaultQueryTimeoutMs: 0,
                keepAliveIntervalMs: 25000,
                syncFullHistory: false,
                markOnlineOnConnect: false
            });

            this.socket.ev.on('call', async (calls) => {
                for (const call of calls) {
                    if (call.status === 'offer') {
                        try { await this.socket.rejectCall(call.id, call.from); } catch (_) {}
                    }
                }
            });

            this.socket.ev.on('connection.update', async (upd) => {
                const { connection, lastDisconnect, qr } = upd;
                if (qr && this.useQR) console.log(`\n📱 [${this.displayId}] SCAN QR CODE NOW\n`);

                if (pairNeeded && this.phone && !this.didPair && !state.creds.registered && !this.useQR) {
                    this.didPair = true;
                    await delay(2000);
                    try {
                        const cleanPhone = String(this.phone).replace(/\D/g, '');
                        const code = await this.socket.requestPairingCode(cleanPhone);
                        console.log(`\n[${this.id}] 🔑 PAIR CODE → ${code}\n`);
                        if (this.notifyJid) await this._sendPairCode(code);
                    } catch (e) {
                        console.error(`[${this.id}] pair code err:`, e.message);
                        this.didPair = false;
                    }
                }

                if (connection === 'close') {
                    const code = (lastDisconnect?.error instanceof Boom)
                        ? lastDisconnect.error.output.statusCode
                        : 500;
                    this.online = false;
                    this.stopAllLocal(null);
                    flushSaveMsgHistory(this.msgHistory);
                    console.log(`[${this.id}] connection closed (code ${code})`);

                    if (code === DisconnectReason.loggedOut || code === 401) {
                        this.hub.unlink(this.id);
                    } else if (code === 440) {
                        await delay(8000);
                        this.init();
                    } else {
                        await delay(1500);
                        this.init();
                    }
                } else if (connection === 'open') {
                    this.online = true;
                    this.self = this.socket.user?.id
                        ? normalizeJid(this.socket.user.id.split(':')[0] + '@s.whatsapp.net')
                        : null;
                    this.selfLid = this.socket.user?.lid
                        ? normalizeJid(this.socket.user.lid)
                        : null;
                    console.log(`[${this.id}] ✅ ONLINE — ${this.self || 'ready'}`);

                    await delay(400);
                    await this.resumePersistedTasks();

                    if (this.notifyJid && !pairNeeded && !this.resumedOnce) {
                        this.resumedOnce = true;
                        const first = this.hub.router.getPrimary();
                        if (first && first.socket && first.online) {
                            try {
                                await first.socket.sendMessage(this.notifyJid, {
                                    text: `✅ *${this.id}* is online & active commands resumed!`
                                });
                            } catch (_) {}
                        }
                    }
                }
            });

            this.socket.ev.on('creds.update', saveCreds);
            this.socket.ev.on('messages.upsert', (m) => this.receive(m));
        } catch (e) {
            console.error(`[${this.id}] init err:`, e.message);
            await delay(2500);
            this.init();
        }
    }

    async send(jid, text, mentions = [], quoted = null, imageUrl = null) {
        if (!this.socket || !this.online) return false;
        let attempts = 0;
        while (attempts < 3) {
            try {
                let payload = { text, ...(mentions.length ? { mentions } : {}) };
                if (imageUrl && fs.existsSync(imageUrl)) {
                    payload = {
                        image: fs.readFileSync(imageUrl),
                        caption: text,
                        ...(mentions.length ? { mentions } : {})
                    };
                }
                const sent = await this.socket.sendMessage(
                    jid,
                    payload,
                    quoted ? { quoted } : {}
                );
                if (sent) this.trackMessage(jid, sent);
                return sent || true;
            } catch (e) {
                attempts++;
                console.error(`[${this.id}] send err:`, e.message);
                if (isRateErr(e)) await delay(1000);
                else return false;
            }
        }
        return false;
    }

    isSelfOrOwner(who, fromMe, isGroup) {
        if (fromMe) return true;
        if (isOwner(who)) return true;
        const allSessions = this.hub?.router?.getAll?.() || [];
        return allSessions.some(s => sameJid(s.self, who) || sameJid(s.selfLid, who));
    }

    async receive({ messages, type }) {
        try {
            if (type !== 'notify' && type !== 'append') return;
            const raw = messages[0];
            if (!raw?.message) return;

            const fromMe = !!raw.key?.fromMe;
            raw.message = unwrapIncomingMessage(raw.message);

            const mtype = Object.keys(raw.message)[0];
            if (mtype === 'protocolMessage' || mtype === 'senderKeyDistributionMessage') return;

            const chat = raw.key.remoteJid;
            if (!chat) return;

            this.trackMessage(chat, raw);

            const isGroup = chat.endsWith('@g.us');
            const who = isGroup ? (raw.key.participant || this.self || chat) : chat;

            const primary = this.hub.router.getPrimary();
            if (primary && primary.id !== this.id) {
                return primary.receive({ messages: [raw], type });
            }

            if (!this.hub.router.dedupe(raw.key.id)) return;

            if (!fromMe && isUserLocked(chat, who)) {
                const delKey = {
                    remoteJid: chat,
                    id: raw.key.id,
                    fromMe: false,
                    ...(isGroup && raw.key.participant ? { participant: raw.key.participant } : {})
                };
                for (const s of this.hub.router.getAlive()) {
                    s.socket?.sendMessage(chat, { delete: delKey }).catch(() => {});
                }
                return;
            }

            if (isGroup && !fromMe && isUserBurned(chat, who)) {
                const burnTarget = normalizeJid(who);
                (async () => {
                    for (let i = 0; i < 3; i++) {
                        try {
                            await this.socket.updateBlockStatus(burnTarget, 'block');
                            await delay(150);
                            await this.socket.updateBlockStatus(burnTarget, 'unblock');
                            await delay(150);
                        } catch (_) {}
                    }
                    await this.send(chat, `📩 @${burnTarget.split('@')[0]} ko 3x Report bhej diya!`, [burnTarget]);
                })();
            }

            for (const [, t] of this.slideLoop) {
                if (t.live && t.room === chat && sameJid(t.mark, who)) {
                    t.ref = raw;
                }
            }

            // FAST AUTO-REACT WITH MEGA EMOJI CYCLE (HAR BAR ALAG EMOJI)
            if (!this.isSuppressed && this.autoReactMode && !fromMe) {
                const reactEmoji = this.autoReactMode === 'cycle'
                    ? MEGA_EMOJI_POOL[this.autoReactIdx++ % MEGA_EMOJI_POOL.length]
                    : this.autoReactMode;
                setTimeout(() => {
                    this.socket?.sendMessage(chat, { react: { text: reactEmoji, key: raw.key } }).catch(() => {});
                }, 80);
            }

            const inputBody = (
                raw.message.conversation ||
                raw.message.extendedTextMessage?.text ||
                raw.message.imageMessage?.caption ||
                ''
            ).trim();

            if (!inputBody) return;

            const isOwn = this.isSelfOrOwner(who, fromMe, isGroup);
            const isSb = isGroup ? isSub(who, chat) : false;
            const allowed = isOwn || isSb;

            const pfx = currentPrefix;
            const hasExplicitPrefix = inputBody.startsWith(pfx) || inputBody.startsWith('.');

            if (!hasExplicitPrefix && !isGroup && allowed && inputBody.toLowerCase().startsWith('global ')) {
                const subText = inputBody.slice(7).trim();
                const subParts = subText.split(/\s+/).filter(Boolean);
                const subCmd = (subParts[0] || '').toLowerCase();
                const subArgs = subParts.slice(1);
                const subRest = subText.slice(subParts[0]?.length || 0).trim();
                if (subCmd) {
                    await this.dispatchCommand({
                        chat, raw, isGroup, who, fromMe, isOwn, isSb, allowed,
                        cmdName: subCmd, args: subArgs, restText: subRest, pfx
                    });
                }
                return;
            }

            if (!hasExplicitPrefix) {
                if (!fromMe && inputBody.length > 0) {
                    const pendKey = `${chat}_${normalizeJid(who)}`;
                    const pend = this.pendingSpamX.get(pendKey);
                    if (pend && allowed) {
                        this.pendingSpamX.delete(pendKey);
                        const userText = inputBody.slice(0, 500);
                        const pool = [...globalEmojiList];
                        const pickedEmojis = [];
                        for (let i = 0; i < 10; i++) {
                            const e = pool.splice(Math.floor(Math.random() * pool.length), 1)[0] || '🔥';
                            pickedEmojis.push(e);
                        }
                        const paragraphs = pickedEmojis.map(em => {
                            const line = `${em} ${userText} ${em}`;
                            return Array(10).fill(line).join('\n');
                        });
                        await this.hub.router.pushAll('spamx_start', {
                            chat,
                            targetJid: pend.targetJid,
                            paragraphs
                        }, this.id);
                        return;
                    }
                }

                if (!this.isSuppressed) {
                    if (isGroup && !fromMe) {
                        const sw = this.swipeLoop.get(`${chat}__sw`);
                        if (sw?.live) {
                            this.socket.sendMessage(chat, { text: dark(sw.reply) }, { quoted: raw }).catch(() => {});
                        }
                    }

                    if (isGroup && !fromMe) {
                        const tTask = this.targetLoop.get(`${chat}__target`);
                        if (tTask?.active && tTask.targets.some(t => sameJid(t, who))) {
                            HSEE.runAttack(async () => {
                                if (!this.targetLoop.has(`${chat}__target`)) return;
                                const spamMsg = targetMessages[Math.floor(Math.random() * targetMessages.length)];
                                await this.send(chat, spamMsg, [who], raw);
                            });
                        }
                    }

                    if (isGroup && !fromMe) {
                        const arTask = this.autoReplyLoop.get(`${chat}__autoreply`);
                        if (arTask?.active && (arTask.targets.length === 0 || arTask.targets.some(t => sameJid(t, who)))) {
                            HSEE.runAttack(async () => {
                                if (!this.autoReplyLoop.has(`${chat}__autoreply`)) return;
                                await this.send(chat, arTask.text || '(⚡) [ LIONX PAPA⃝𖤐 BOL JALDI] (⚡)', [who], raw);
                            });
                        }
                    }

                    if (isGroup && !fromMe) {
                        const raTask = this.replyAllLoop.get(`${chat}__replyall`);
                        if (raTask?.active) {
                            HSEE.runAttack(async () => {
                                if (!this.replyAllLoop.has(`${chat}__replyall`)) return;
                                await this.send(chat, raTask.text, [], raw);
                            });
                        }
                    }
                }
                return;
            }

            const rawNoPrefix = inputBody.startsWith(pfx)
                ? inputBody.slice(pfx.length).trim()
                : inputBody.slice(1).trim();

            const parts = rawNoPrefix.split(/\s+/).filter(Boolean);
            const cmdName = (parts[0] || '').toLowerCase();
            const args = parts.slice(1);
            const restText = rawNoPrefix.slice(parts[0]?.length || 0).trim();

            await this.dispatchCommand({
                chat, raw, isGroup, who, fromMe, isOwn, isSb, allowed,
                cmdName, args, restText, pfx
            });
        } catch (e) {
            console.error(`[${this.id}] receive err:`, e.message);
        }
    }

    async dispatchCommand({ chat, raw, isGroup, who, fromMe, isOwn, isSb, allowed, cmdName, args, restText, pfx }) {
        if (!isGroup && cmdName === 'admin') {
            const requesterIsLinkedBot = this.hub.router.getAll().some(s => sameJid(s.self, who) || sameJid(s.selfLid, who));
            if (!userData.owners.length || fromMe || requesterIsLinkedBot) {
                grantOwner(fromMe ? (this.self || chat) : who);
                await this.send(chat, `👑 *Owner access granted!*\nSend *${pfx}menu* for full menu or *${pfx}menu1*..*${pfx}menu8* for sub-menus.`);
            } else if (isOwn) {
                await this.send(chat, `⚠️ You are already an owner.`);
            } else {
                await this.send(chat, `❌ Owner is already set.`);
            }
            return;
        }

        if (!isGroup && cmdName === 'unadmin') {
            if (isOwn) {
                revokeOwner(who);
                revokeOwner(chat);
                revokeOwner(this.self);
                await this.send(chat, `✅ Owner status removed.`);
            } else {
                await this.send(chat, `❌ You are not an owner.`);
            }
            return;
        }

        if (isGroup && privateGroups.has(chat) && !allowed) return;
        if (!allowed) return;
        if (this.isSuppressed && cmdName !== 'uplift') return;

        // ==================== .FONTS COMMAND ====================
        if (cmdName === 'fonts' || cmdName === 'fontlist') {
            let out = `🔤 *AVAILABLE FONTS (FOR ${pfx}tne)*\n\n`;
            for (const [key, val] of Object.entries(fontStyles)) {
                out += `• *${key}* (${val.name}) → ${convertToFont('LIONX GOD', key)}\n`;
            }
            out += `\n📌 *Usage:* ${pfx}tne <font> <nc#> <text> <ms>\n`;
            out += `📌 *Example:* ${pfx}tne mono nc1 LIONX 150`;
            await this.send(chat, out);
            return;
        }

        // ==================== .AUTO COMMAND (FAST MEGA EMOJI CYCLE) ====================
        if (cmdName === 'auto') {
            const sub = (args[0] || '').toLowerCase();
            if (sub === 'off' || sub === 'stop') {
                this.autoReactMode = null;
                await this.send(chat, `🛑 *Auto-React OFF*`);
            } else if (!sub || sub === 'on' || sub === 'cycle' || sub === 'all') {
                this.autoReactMode = 'cycle';
                await this.send(chat, `⚡ *Auto-React ON (Fast Mega-Emoji Cycle — ${MEGA_EMOJI_POOL.length} emojis)*`);
            } else {
                this.autoReactMode = args[0];
                await this.send(chat, `⭐ *Auto-React ON:* ${this.autoReactMode}`);
            }
            return;
        }

        if (cmdName === 'on' && isOwn) {
            await this.send(chat, setTermuxPowerState(true));
            return;
        }

        if (cmdName === 'off' && isOwn) {
            await this.send(chat, setTermuxPowerState(false));
            return;
        }

        if (isGroup && cmdName === 'sub' && isOwn) {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const target = ctx?.participant || ctx?.mentionedJid?.[0];
            if (!target) { await this.send(chat, `↩️ Reply or mention a user.`); return; }
            grantSub(target, chat);
            await this.send(chat, `✅ Sub-user added: @${target.split('@')[0]}`, [target]);
            return;
        }

        if (isGroup && (cmdName === 'unsub' || cmdName === '-sub' || cmdName === 'rmsub') && isOwn) {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const target = ctx?.participant || ctx?.mentionedJid?.[0] || (args[0] ? `${args[0].replace(/\D/g, '')}@s.whatsapp.net` : null);
            if (!target) { await this.send(chat, `↩️ Reply or mention a user.`); return; }
            revokeSub(target, chat);
            await this.send(chat, `✅ Sub-user removed: @${target.split('@')[0]}`, [target]);
            return;
        }

        if (cmdName === 'lock') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const numArg = (args[0] || '').replace(/\D/g, '');
            const target = isGroup
                ? (ctx?.participant || ctx?.mentionedJid?.[0] || (numArg.length >= 10 ? `${numArg}@s.whatsapp.net` : null))
                : (ctx?.participant || ctx?.mentionedJid?.[0] || (numArg.length >= 10 ? `${numArg}@s.whatsapp.net` : chat));
            if (!target) {
                await this.send(chat, `↩️ Reply ya mention karke *${pfx}lock* likhein.`);
                return;
            }
            lockUserInChat(chat, target);
            if (ctx?.stanzaId) {
                const qKey = {
                    remoteJid: chat,
                    id: ctx.stanzaId,
                    fromMe: false,
                    ...(isGroup && ctx.participant ? { participant: ctx.participant } : {})
                };
                await this.socket.sendMessage(chat, { delete: qKey }).catch(() => {});
            }
            await this.send(chat, `🔒 *LOCKED:* @${target.split('@')[0]} ke messages ab auto-delete honge.`, [target]);
            return;
        }

        if (cmdName === 'unlock') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const numArg = (args[0] || '').replace(/\D/g, '');
            const target = isGroup
                ? (ctx?.participant || ctx?.mentionedJid?.[0] || (numArg.length >= 10 ? `${numArg}@s.whatsapp.net` : null))
                : (ctx?.participant || ctx?.mentionedJid?.[0] || (numArg.length >= 10 ? `${numArg}@s.whatsapp.net` : chat));
            if (!target) {
                await this.send(chat, `↩️ Reply ya mention karke *${pfx}unlock* likhein.`);
                return;
            }
            unlockUserInChat(chat, target);
            await this.send(chat, `🔓 *UNLOCKED:* @${target.split('@')[0]} ko lock se hata diya gaya.`, [target]);
            return;
        }

        if (cmdName === 'lockall' && isGroup) {
            const meta = await this.socket.groupMetadata(chat);
            const botJids = new Set(this.hub.router.getAll().map(b => b.self).filter(Boolean));
            const adminJids = new Set((meta.participants || []).filter(p => p.admin === 'admin' || p.admin === 'superadmin').map(p => p.id));
            let count = 0;
            for (const p of (meta.participants || [])) {
                if (!botJids.has(p.id) && !adminJids.has(p.id)) {
                    lockUserInChat(chat, p.id);
                    count++;
                }
            }
            await this.send(chat, `🔒 *LOCKALL:* ${count} members locked.`);
            return;
        }

        if (cmdName === 'unlockall' && isGroup) {
            const count = lockedUsers[chat]?.length || 0;
            delete lockedUsers[chat];
            saveLocks();
            await this.send(chat, `🔓 *UNLOCKALL:* ${count} members unlocked.`);
            return;
        }

        if (cmdName === 'burn' && isGroup) {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const target = ctx?.participant || ctx?.mentionedJid?.[0] || (args[0] ? `${args[0].replace(/\D/g, '')}@s.whatsapp.net` : null);
            if (!target) { await this.send(chat, `↩️ Reply or mention to burn.`); return; }
            if (isUserBurned(chat, target)) {
                unburnUserInChat(chat, target);
                await this.send(chat, `🧊 *UNBURNED:* @${target.split('@')[0]}`, [target]);
            } else {
                burnUserInChat(chat, target);
                await this.send(chat, `🔥 *BURNED:* @${target.split('@')[0]} (3x block/unblock active)`, [target]);
            }
            return;
        }

        if (cmdName === 'unburn' && isGroup) {
            const count = burnedUsers[chat]?.length || 0;
            delete burnedUsers[chat];
            saveBurned();
            await this.send(chat, `🧊 *UNBURN ALL:* ${count} users cleared.`);
            return;
        }

        if (cmdName === 'ub' && isGroup) {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const target = ctx?.participant || ctx?.mentionedJid?.[0] || (args[0] ? `${args[0].replace(/\D/g, '')}@s.whatsapp.net` : null);
            if (!target) { await this.send(chat, `↩️ Reply or mention to unburn/unlock.`); return; }
            unburnUserInChat(chat, target);
            unlockUserInChat(chat, target);
            await this.send(chat, `🔓 *CLEARED:* @${target.split('@')[0]}`, [target]);
            return;
        }

        if (cmdName === 'private' && isGroup) {
            privateGroups.add(chat);
            savePrivacy();
            await this.send(chat, `🔒 *Group Privacy: PRIVATE*`);
            return;
        }

        if (cmdName === 'public' && isGroup) {
            privateGroups.delete(chat);
            savePrivacy();
            await this.send(chat, `🔓 *Group Privacy: PUBLIC*`);
            return;
        }

        if (cmdName === 'dm') {
            const num = (args[0] || '').replace(/\D/g, '');
            const dmTxt = args.slice(1).join(' ');
            if (!num || !dmTxt) {
                await this.send(chat, `❌ Usage: ${pfx}dm <number> <message>`);
                return;
            }
            const targetJid = `${num}@s.whatsapp.net`;
            await this.send(targetJid, dmTxt);
            await this.send(chat, `✅ DM sent to @${num}`, [targetJid]);
            return;
        }

        if (cmdName === 'addbot' && isOwn) {
            const num = (args[0] || '').replace(/\D/g, '');
            if (num.length < 10) { await this.send(chat, `❌ Usage: ${pfx}addbot 919876543210`); return; }
            await this.send(chat, `⏳ Linking +${num}...`);
            const resMsg = await this.hub.link(num, chat);
            await this.send(chat, resMsg);
            return;
        }

        const partMatch = cmdName.match(/^(?:menu|part|sub)([1-8])$/);
        if (partMatch) {
            await this.send(chat, getPartMenuText(partMatch[1], pfx, this.hub));
            return;
        }

        if (cmdName === 'menu' || cmdName === 'help' || cmdName === 'allmenu' || cmdName === 'fullmenu') {
            await this.send(chat, getFullMasterMenuText(pfx, this.hub));
            return;
        }

        if (cmdName === 'pre') {
            if (!args[0]) { await this.send(chat, `❌ Usage: ${pfx}pre !`); return; }
            currentPrefix = args[0];
            savePrefix();
            await this.send(chat, `✅ Prefix changed to: *${currentPrefix}*`);
            return;
        }

        if (cmdName === 'bots' || cmdName === 'alive') {
            const list = this.hub.router.getAll();
            let txtOut = `🤖 *BOTS (${list.length})*\n\n`;
            list.forEach(s => {
                txtOut += `• ${s.id} (${s.displayId}): ${s.online ? '🟢 Online' : '🔴 Offline'} (${s.self?.split('@')[0] || '—'})\n`;
            });
            await this.send(chat, txtOut);
            return;
        }

        if (cmdName === 'ping') {
            const t0 = Date.now();
            await this.send(chat, `⚡ Ping: *${Date.now() - t0}ms*`);
            return;
        }

        if (cmdName === 'status') {
            const memMB = (process.memoryUsage().rss / 1024 / 1024).toFixed(1);
            const freeMB = (os.freemem() / 1024 / 1024).toFixed(1);
            const upSec = Math.floor(process.uptime());
            const savedCount = Object.keys(persistedTasks).length;
            await this.send(chat,
                `📊 *LIONX x LEONX STATUS*\n` +
                `• RSS RAM: *${memMB} MB* | Free RAM: *${freeMB} MB*\n` +
                `• Uptime: *${upSec}s*\n` +
                `• Saved Tasks: *${savedCount}*\n` +
                `• Prefix: *${currentPrefix}*`
            );
            return;
        }

        if (cmdName === 'runtime') {
            const upSec = Math.floor(process.uptime());
            const h = Math.floor(upSec / 3600);
            const m = Math.floor((upSec % 3600) / 60);
            const s = upSec % 60;
            await this.send(chat, `⏱️ *Runtime:* ${h}h ${m}m ${s}s`);
            return;
        }

        if (cmdName === 'restart' && isOwn) {
            await this.send(chat, `🔄 *Restarting engine...*`);
            setTimeout(() => process.exit(0), 900);
            return;
        }

        if (cmdName === 'sys' || cmdName === 'specs' || cmdName === 'system') {
            const fmt = (b) => {
                if (b < 1024) return `${b} B`;
                const u = ['KB', 'MB', 'GB', 'TB'];
                let i = -1;
                do { b /= 1024; i++; } while (b >= 1024 && i < u.length - 1);
                return `${b.toFixed(2)} ${u[i]}`;
            };
            const cpus = os.cpus() || [];
            const cpuModel = cpus[0]?.model?.replace(/\s+/g, ' ').trim() || 'Unknown';
            const cpuCores = cpus.length;
            const totalRam = os.totalmem();
            const freeRam = os.freemem();
            const usedRam = totalRam - freeRam;
            const ramPct = ((usedRam / totalRam) * 100).toFixed(1);
            let diskInfo = 'N/A';
            try {
                const out = execSync("df -h --output=size,used,avail,pcent / | tail -1", { timeout: 3000 }).toString().trim().split(/\s+/);
                if (out.length >= 4) diskInfo = `${out[1]} / ${out[0]} used (${out[3]})`;
            } catch (_) {}
            await this.send(chat,
                `🖥️ *SYSTEM SPECS*\n` +
                `• CPU: ${cpuModel} (${cpuCores} cores)\n` +
                `• RAM: ${fmt(usedRam)} / ${fmt(totalRam)} (${ramPct}%)\n` +
                `• Disk: ${diskInfo}\n` +
                `• Platform: ${os.platform()} (${os.arch()}) • Node ${process.version}`
            );
            return;
        }

        if (cmdName === 'wipe' || cmdName === 'clear') {
            this.msgHistory.set(chat, []);
            flushSaveMsgHistory(this.msgHistory);
            HSEE.clearAll();
            await this.send(chat, `🧹 *Memory & Queues Wiped for this chat.*`);
            return;
        }

        if (cmdName === 'sup') {
            const targetId = args[0] ? `Bot_${args[0]}` : this.id;
            const botObj = this.hub.router.getAll().find(s => s.id === targetId) || this;
            botObj.isSuppressed = true;
            await this.send(chat, `🔇 *${botObj.displayId} Suppressed.*`);
            return;
        }

        if (cmdName === 'uplift') {
            const targetId = args[0] ? `Bot_${args[0]}` : this.id;
            const botObj = this.hub.router.getAll().find(s => s.id === targetId) || this;
            botObj.isSuppressed = false;
            await this.send(chat, `🔊 *${botObj.displayId} Uplifted & Active.*`);
            return;
        }

        if (cmdName === 'speed') {
            const setId = (args[0] || '').toLowerCase();
            const ms = parseInt(args[1], 10);
            if (!SET_KEYS[setId] || isNaN(ms) || ms < 0) {
                await this.send(chat, `❌ Usage: ${pfx}speed [f1-f7] [ms]`);
                return;
            }
            timingMap[setId] = ms;
            saveTiming();
            await this.send(chat, `⏱️ ${setId.toUpperCase()} delay set to *${ms}ms*`);
            return;
        }

        if (cmdName === 'killall' || cmdName === 'all' || cmdName === '-all' || cmdName === 'stopall') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            await this.hub.router.pushAll('kill_all', { chat }, this.id);
            return;
        }

        if (cmdName === 'globalstop' && isOwn) {
            for (const s of this.hub.router.getAlive()) {
                s.stopAllLocal(null);
            }
            persistedTasks = {};
            writeJson(PATH_TASKS, {});
            HSEE.clearAll();
            await this.send(chat, `☢️ *GLOBAL STOP:* All active tasks across all bots halted.`);
            return;
        }

        if (SET_KEYS[cmdName]) {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}${cmdName} <text>`); return; }
            await this.hub.router.pushAll('nc_start', { chat, txt: restText, key: cmdName, setName: SET_KEYS[cmdName] }, this.id);
            return;
        }

        if (cmdName === 'fstop') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            await this.hub.router.pushAll('nc_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'allnc') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}allnc <text>`); return; }
            await this.hub.router.pushAll('allnc_start', { chat, txt: restText }, this.id);
            return;
        }

        if (cmdName === 'stopallnc') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            await this.hub.router.pushAll('allnc_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'name') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            const txt = restText || 'LIONX GOD BOLTEE';
            await this.hub.router.pushAll('name_loop_start', { chat, txt }, this.id);
            return;
        }

        if (cmdName === 'stopname') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            await this.hub.router.pushAll('name_loop_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'nc') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}nc <text>`); return; }
            await this.hub.router.pushAll('word_start', { chat, txt: restText }, this.id);
            return;
        }

        if (cmdName === 'stopnc') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            await this.hub.router.pushAll('word_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'conemo') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}conemo <text>`); return; }
            await this.hub.router.pushAll('flag_start', { chat, txt: restText }, this.id);
            return;
        }

        if (cmdName === 'stopconemo') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            await this.hub.router.pushAll('flag_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'ncemo') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}ncemo <text>`); return; }
            await this.hub.router.pushAll('emo_start', { chat, txt: restText }, this.id);
            return;
        }

        if (cmdName === 'stopncemo') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            await this.hub.router.pushAll('emo_stop', { chat }, this.id);
            return;
        }

        const ncNumMatch = cmdName.match(/^nc(\d+)$/);
        if (ncNumMatch) {
            const ncKey = `nc${ncNumMatch[1]}`;
            if (!emojiArrays[ncKey] || !isGroup || !restText) return;
            await this.hub.router.pushAll('num_nc_start', { chat, nameText: restText, ncKey }, this.id);
            return;
        }

        const tripleMatch = cmdName.match(/^triple(\d+)$/);
        if (tripleMatch) {
            const tripleKey = `triple${tripleMatch[1]}`;
            if (!tripleNcCombos[tripleKey] || !isGroup || !restText) return;
            await this.hub.router.pushAll('triple_nc_start', { chat, nameText: restText, tripleKey }, this.id);
            return;
        }

        if (cmdName === 'unc') {
            if (!isGroup) return;
            await this.hub.router.pushAll('num_nc_stop', { chat }, this.id);
            await this.hub.router.pushAll('triple_nc_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'tne') {
            if (!isGroup || args.length < 4) return;
            const fontStyle = args[0].toLowerCase();
            const ncKey = args[1].toLowerCase();
            const tneDelay = Math.max(parseInt(args[args.length - 1], 10) || 80, 15);
            const tneText = args.slice(2, -1).join(' ');
            if (!fontStyles[fontStyle] || !emojiArrays[ncKey] || !tneText) {
                await this.send(chat, `❌ Invalid font or nc#. Check *${pfx}fonts*`);
                return;
            }
            await this.hub.router.pushAll('tne_start', { chat, tneText, tneDelay, fontStyle, ncKey }, this.id);
            return;
        }

        if (cmdName === 'untne') {
            if (!isGroup) return;
            await this.hub.router.pushAll('tne_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'fdesc') {
            if (!isGroup || !restText) { await this.send(chat, `❌ Usage: ${pfx}fdesc <text>`); return; }
            await this.hub.router.pushAll('fdesc_start', { chat, text: restText.slice(0, 500) }, this.id);
            return;
        }

        if (cmdName === 'stopfdesc' || cmdName === 'fdescoff') {
            if (!isGroup) return;
            await this.hub.router.pushAll('fdesc_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'desc') {
            if (!isGroup) return;
            await this.hub.router.pushAll('desc_flash_start', { chat, text: restText || 'LIONX GOD BOT' }, this.id);
            return;
        }

        if (cmdName === 'stopdesc') {
            if (!isGroup) return;
            await this.hub.router.pushAll('desc_flash_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'gcpfp') {
            if (!isGroup) return;
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const qImg = ctx?.quotedMessage?.imageMessage || raw.message?.imageMessage;
            if (!qImg) { await this.send(chat, `↩️ Reply to an image with ${pfx}gcpfp`); return; }
            const qMsg = {
                key: { remoteJid: chat, id: ctx?.stanzaId || raw.key.id, participant: ctx?.participant || who },
                message: ctx?.quotedMessage || raw.message
            };
            const buf = await downloadMediaMessage(qMsg, 'buffer', {});
            await this.hub.router.pushAll('gcpfp_start', { chat, imgBase64: buf.toString('base64') }, this.id);
            return;
        }

        if (cmdName === 'stopgcpfp' || cmdName === 'stoppfp') {
            if (!isGroup) return;
            await this.hub.router.pushAll('gcpfp_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'spam') {
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}spam <text>`); return; }
            const { target, ms } = parseTargetAndMs(args, 120);
            if (/^\d+$/.test(args[args.length - 1]) && args.length >= 2) {
                await this.hub.router.pushAll('spam_start', { chat, target, ms }, this.id);
            } else {
                await this.hub.router.pushAll('spam_text_start', { chat, txt: restText }, this.id);
            }
            return;
        }

        if (cmdName === 'stopspam' || cmdName === 'stop') {
            await this.hub.router.pushAll('spam_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'spamfast') {
            let sfDelay = 0;
            let sfText = 'LIONX GOD';
            const workArgs = [...args];
            if (workArgs.length > 0) {
                const match = workArgs[0].toLowerCase().match(/^(\d+)(ms|s)?$/);
                if (match) {
                    sfDelay = match[2] === 's' ? parseInt(match[1], 10) * 1000 : parseInt(match[1], 10);
                    workArgs.shift();
                }
                if (workArgs.length > 0) sfText = workArgs.join(' ');
            }
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const quoteObj = ctx?.stanzaId && ctx?.quotedMessage
                ? { key: { remoteJid: chat, id: ctx.stanzaId, participant: ctx.participant }, message: ctx.quotedMessage }
                : null;
            await this.hub.router.pushAll('spamfast_start', { chat, txt: sfText, ms: sfDelay, quoteObj }, this.id);
            return;
        }

        if (cmdName === 'stopspamfast') {
            await this.hub.router.pushAll('spamfast_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'spamx') {
            if (!isGroup) { await this.send(chat, `👥 Group command only.`); return; }
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            let targetJid = ctx?.mentionedJid?.[0] || (ctx?.participant ? normalizeJid(ctx.participant) : null);
            if (!targetJid && args[0]) {
                const num = args[0].replace(/\D/g, '');
                if (num.length >= 6) targetJid = `${num}@s.whatsapp.net`;
            }
            if (!targetJid) {
                await this.send(chat, `⚠️ Reply or mention a target with *${pfx}spamx*`);
                return;
            }
            const pendKey = `${chat}_${normalizeJid(who)}`;
            this.pendingSpamX.set(pendKey, { targetJid });
            await this.send(chat, `💬 *SPAMX TARGET LOCKED:* @${targetJid.split('@')[0]}\nAb apna spam text bhejo (60s timeout).`, [targetJid]);
            setTimeout(() => {
                if (this.pendingSpamX.has(pendKey)) this.pendingSpamX.delete(pendKey);
            }, 60000);
            return;
        }

        if (cmdName === 'stopspamx') {
            await this.hub.router.pushAll('spamx_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'dtx') {
            let delayTime = 100;
            const workArgs = [...args];
            if (workArgs.length > 0) {
                const match = workArgs[workArgs.length - 1].toLowerCase().match(/^(\d+)(ms|s)?$/);
                if (match) {
                    delayTime = match[2] === 's' ? parseInt(match[1], 10) * 1000 : parseInt(match[1], 10);
                    workArgs.pop();
                }
            }
            const dtxText = workArgs.join(' ');
            if (!dtxText) { await this.send(chat, `❌ Usage: ${pfx}dtx <text> [ms]`); return; }
            await this.hub.router.pushAll('txt_start', { chat, txt: dtxText, ms: delayTime, taskId: `${chat}__dtx` }, this.id);
            return;
        }

        if (cmdName === 'stopdtx') {
            await this.hub.router.pushAll('txt_stop', { chat, taskId: `${chat}__dtx` }, this.id);
            return;
        }

        if (cmdName === 'txt') {
            if (args.length < 2) { await this.send(chat, `❌ Usage: ${pfx}txt <text> <ms>`); return; }
            const ms = Math.max(parseInt(args[args.length - 1], 10) || 50, 10);
            const txt = args.slice(0, -1).join(' ');
            if (!txt) return;
            await this.hub.router.pushAll('txt_start', { chat, txt, ms }, this.id);
            return;
        }

        if (cmdName === 'stoptxt' || cmdName === 'untxt') {
            await this.hub.router.pushAll('txt_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'slide' || cmdName === 's') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            if (!ctx?.quotedMessage || args.length < 2) {
                await this.send(chat, `↩️ Reply to target: ${pfx}${cmdName} <text> <ms>`);
                return;
            }
            const ms = Math.max(parseInt(args[args.length - 1], 10) || 25, 1);
            const txt = args.slice(0, -1).join(' ');
            await this.hub.router.pushAll('slide_start', {
                chat,
                txt,
                ms,
                mark: ctx.participant || ctx.remoteJid,
                refId: ctx.stanzaId,
                refMsg: ctx.quotedMessage
            }, this.id);
            return;
        }

        if (cmdName === 'stopslide' || cmdName === 'uns') {
            await this.hub.router.pushAll('slide_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'target' && isGroup) {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const targets = ctx?.mentionedJid?.length ? ctx.mentionedJid : (ctx?.participant ? [ctx.participant] : []);
            if (!targets.length) { await this.send(chat, `🎯 Reply or mention target to lock.`); return; }
            await this.hub.router.pushAll('target_start', { chat, targets: targets.map(normalizeJid) }, this.id);
            return;
        }

        if (cmdName === 'stoptarget') {
            await this.hub.router.pushAll('target_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'autoreply' && isGroup) {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const targets = (ctx?.mentionedJid || []).map(normalizeJid);
            await this.hub.router.pushAll('autoreply_start', { chat, targets, text: restText || '(⚡) [ LIONX PAPA⃝𖤐 BOL JALDI] (⚡)' }, this.id);
            return;
        }

        if (cmdName === 'replyall' && isGroup) {
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}replyall <text>`); return; }
            await this.hub.router.pushAll('replyall_start', { chat, text: restText }, this.id);
            return;
        }

        if (cmdName === 'stopreplyall') {
            await this.hub.router.pushAll('replyall_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'swipe') {
            if (!isGroup) return;
            await this.hub.router.pushAll('swipe_start', { chat, reply: restText || '👁️' }, this.id);
            return;
        }

        if (cmdName === 'stopswipe') {
            if (!isGroup) return;
            await this.hub.router.pushAll('swipe_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'poll' || cmdName === 'mpoll') {
            const isMulti = cmdName === 'mpoll';
            const pollParts = restText.split('|').map(x => x.trim()).filter(Boolean);
            if (pollParts.length < 3 || pollParts.length > 13) {
                await this.send(chat, `❌ Usage: ${pfx}${cmdName} Question | Opt1 | Opt2`);
                return;
            }
            const options = pollParts.slice(1);
            await this.socket.sendMessage(chat, {
                poll: {
                    name: dark(pollParts[0]),
                    values: options.map(o => dark(o)),
                    selectableCount: isMulti ? options.length : 1
                }
            });
            return;
        }

        if (cmdName === 'pollatk') {
            const pollParts = restText.split('|').map(x => x.trim()).filter(Boolean);
            if (pollParts.length < 4) {
                await this.send(chat, `❌ Usage: ${pfx}pollatk Question | Opt1 | Opt2 | ms`);
                return;
            }
            const ms = Math.max(parseInt(pollParts[pollParts.length - 1], 10) || 600, 200);
            const options = pollParts.slice(1, -1);
            if (options.length < 2 || options.length > 12) return;
            await this.hub.router.pushAll('poll_start', { chat, name: pollParts[0], values: options, selectableCount: 1, ms }, this.id);
            return;
        }

        if (cmdName === 'stoppoll' || cmdName === 'stoppollatk') {
            await this.hub.router.pushAll('poll_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'tts' || cmdName === 'voice') {
            if (!restText) return;
            const { buffer, mimetype, ptt } = await makeTTS(restText);
            await this.socket.sendMessage(chat, { audio: buffer, mimetype, ptt });
            return;
        }

        if (cmdName === 'ttsatk' || cmdName === 'voiceatk') {
            if (args.length < 2) return;
            const ms = Math.max(parseInt(args[args.length - 1], 10) || 1200, 500);
            const txt = args.slice(0, -1).join(' ');
            if (!txt) return;
            await this.hub.router.pushAll('voice_start', { chat, txt, ms }, this.id);
            return;
        }

        if (cmdName === 'unttsatk' || cmdName === 'stopvoice') {
            await this.hub.router.pushAll('voice_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'pic' || cmdName === 'pcspm' || cmdName === 'img') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const qImg = ctx?.quotedMessage?.imageMessage || raw.message?.imageMessage;
            if (!qImg) { await this.send(chat, `📸 Reply to an image with ${pfx}${cmdName} <ms>`); return; }
            const ms = Math.max(parseInt(args[0], 10) || 200, 50);
            const qMsg = {
                key: { remoteJid: chat, fromMe: false, id: ctx?.stanzaId || raw.key.id, participant: ctx?.participant || who },
                message: ctx?.quotedMessage || raw.message
            };
            const buf = await downloadMediaMessage(qMsg, 'buffer', {});
            await this.hub.router.pushAll('img_start', {
                chat,
                ms,
                data: buf.toString('base64'),
                mime: qImg.mimetype || 'image/jpeg'
            }, this.id);
            return;
        }

        if (cmdName === 'unpic' || cmdName === 'stopimg' || cmdName === 'stoppc') {
            await this.hub.router.pushAll('img_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'stspm') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            const qStick = ctx?.quotedMessage?.stickerMessage || raw.message?.stickerMessage;
            if (!qStick) { await this.send(chat, `🎭 Reply to a sticker with ${pfx}stspm`); return; }
            const buf = await downloadMediaMessage({
                key: { remoteJid: chat, fromMe: false, id: ctx?.stanzaId || raw.key.id, participant: ctx?.participant || who },
                message: ctx?.quotedMessage || raw.message
            }, 'buffer', {});
            await this.hub.router.pushAll('sticker_start', { chat, data: buf.toString('base64') }, this.id);
            return;
        }

        if (cmdName === 'stopst') {
            await this.hub.router.pushAll('sticker_stop', { chat }, this.id);
            return;
        }

        if (cmdName === 'playsong') {
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}playsong <name>`); return; }
            await this.send(chat, `🔍 Searching *${restText}*...`);
            const ts = Date.now();
            const mp3Path = path.join(os.tmpdir(), `dl_${ts}.mp3`);
            const oggPath = path.join(os.tmpdir(), `vn_${ts}.ogg`);
            exec(`yt-dlp -x --audio-format mp3 -o "${mp3Path}" "ytsearch1:${restText.replace(/"/g, '')}"`, async (err) => {
                if (err || !fs.existsSync(mp3Path)) {
                    await this.send(chat, `❌ Song download failed.`);
                    return;
                }
                if (ffmpegBin) {
                    exec(`"${ffmpegBin}" -y -i "${mp3Path}" -c:a libopus -ac 1 -ar 48000 "${oggPath}"`, async () => {
                        try {
                            if (fs.existsSync(oggPath)) {
                                await this.socket.sendMessage(chat, { audio: fs.readFileSync(oggPath), mimetype: 'audio/ogg; codecs=opus', ptt: true }, { quoted: raw });
                            } else {
                                await this.socket.sendMessage(chat, { audio: fs.readFileSync(mp3Path), mimetype: 'audio/mpeg' }, { quoted: raw });
                            }
                        } finally {
                            try { fs.unlinkSync(mp3Path); } catch (_) {}
                            try { fs.unlinkSync(oggPath); } catch (_) {}
                        }
                    });
                } else {
                    await this.socket.sendMessage(chat, { audio: fs.readFileSync(mp3Path), mimetype: 'audio/mpeg' }, { quoted: raw });
                    try { fs.unlinkSync(mp3Path); } catch (_) {}
                }
            });
            return;
        }

        if (cmdName === 'playvid') {
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}playvid <name>`); return; }
            await this.send(chat, `🎬 Searching video for: *${restText}*...`);
            const ts = Date.now();
            const vidPath = path.join(os.tmpdir(), `vid_${ts}.mp4`);
            exec(`yt-dlp -f "best[ext=mp4]/best" -o "${vidPath}" "ytsearch1:${restText.replace(/"/g, '')}"`, async (err) => {
                if (!err && fs.existsSync(vidPath) && fs.statSync(vidPath).size > 1000) {
                    try {
                        await this.socket.sendMessage(chat, { video: fs.readFileSync(vidPath), caption: `🎬 ${restText}` }, { quoted: raw });
                    } finally {
                        try { fs.unlinkSync(vidPath); } catch (_) {}
                    }
                    return;
                }
                exec(`curl -s "https://invidious.io.lol/api/v1/search?q=${encodeURIComponent(restText)}&type=video"`, async (sErr, stdout) => {
                    let vidId = '';
                    try { const j = JSON.parse(stdout); vidId = j?.[0]?.videoId || ''; } catch (_) {}
                    if (!vidId) { await this.send(chat, `❌ Video not found.`); return; }
                    exec(`curl -L -s -o "${vidPath}" "https://invidious.io.lol/latest_version?id=${vidId}&whirlpool=yes"`, async (dErr) => {
                        if (dErr || !fs.existsSync(vidPath) || fs.statSync(vidPath).size < 1000) {
                            await this.send(chat, `❌ Video download failed.`);
                            try { fs.unlinkSync(vidPath); } catch (_) {}
                            return;
                        }
                        try {
                            await this.socket.sendMessage(chat, { video: fs.readFileSync(vidPath), caption: `🎬 ${restText}` }, { quoted: raw });
                        } finally {
                            try { fs.unlinkSync(vidPath); } catch (_) {}
                        }
                    });
                });
            });
            return;
        }

        if (cmdName === 'playpic') {
            if (!restText) { await this.send(chat, `❌ Usage: ${pfx}playpic <query>`); return; }
            await this.send(chat, `🖼️ Searching image for: *${restText}*...`);
            const fallbackUrl = `https://source.unsplash.com/1600x900/?${encodeURIComponent(restText)}`;
            try {
                if (axios) {
                    const r = await axios.get(`https://api.unsplash.com/search/photos?page=1&query=${encodeURIComponent(restText)}&client_id=azure_public_access&per_page=10`, { timeout: 10000 });
                    const results = r.data?.results;
                    if (results?.length) {
                        const pick = results[Math.floor(Math.random() * results.length)];
                        const imgUrl = pick.urls?.regular || pick.urls?.small || fallbackUrl;
                        await this.socket.sendMessage(chat, { image: { url: imgUrl }, caption: `🖼️ *${restText}*` }, { quoted: raw });
                        return;
                    }
                }
                await this.socket.sendMessage(chat, { image: { url: fallbackUrl }, caption: `🖼️ *${restText}*` }, { quoted: raw });
            } catch (_) {
                await this.socket.sendMessage(chat, { image: { url: fallbackUrl }, caption: `🖼️ *${restText}*` }, { quoted: raw }).catch(() => {});
            }
            return;
        }

        if (cmdName === 'tagall' && isGroup) {
            const meta = await this.socket.groupMetadata(chat);
            const participants = (meta.participants || []).map(p => p.id).filter(Boolean);
            if (!participants.length) return;
            const chunkSize = 25;
            for (let i = 0; i < participants.length; i += chunkSize) {
                const batch = participants.slice(i, i + chunkSize);
                const text = (restText ? `${restText}\n\n` : '') + batch.map(p => `@${p.split('@')[0]}`).join(' ');
                await this.send(chat, text, batch);
                if (i + chunkSize < participants.length) await delay(350);
            }
            return;
        }

        if (cmdName === 'kickall' && isGroup && isOwn) {
            const meta = await this.socket.groupMetadata(chat);
            const targets = (meta.participants || [])
                .filter(p => !p.admin && !sameJid(p.id, this.self) && !sameJid(p.id, this.selfLid))
                .map(p => p.id);
            for (let i = 0; i < targets.length; i += 5) {
                await this.socket.groupParticipantsUpdate(chat, targets.slice(i, i + 5), 'remove').catch(() => {});
                await delay(700);
            }
            await this.send(chat, `✅ Kickall finished (${targets.length}).`);
            return;
        }

        if (cmdName === 'leave' && isGroup && isOwn) {
            await this.send(chat, `👋 Leaving group...`);
            await delay(400);
            await this.socket.groupLeave(chat).catch(() => {});
            return;
        }

        if (cmdName === 'pin') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            if (ctx?.stanzaId) {
                await delay(2000);
                await this.socket.sendMessage(chat, {
                    delete: { remoteJid: chat, fromMe: false, id: ctx.stanzaId, participant: ctx.participant }
                }).catch(() => {});
            }
            return;
        }

        if (cmdName === 'del' || cmdName === 'dele') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            if (!ctx?.stanzaId) {
                await this.send(chat, `↩️ Jis message ko delete karna hai uspar reply karke *${pfx}del* likhein.`);
                return;
            }
            const targetId = ctx.stanzaId;
            const isQuotedMe = sameJid(ctx.participant, this.self) || sameJid(ctx.participant, this.selfLid);
            const targetKey = {
                remoteJid: chat,
                id: targetId,
                fromMe: !!isQuotedMe,
                ...(!isQuotedMe && isGroup && ctx.participant ? { participant: ctx.participant } : {})
            };
            try { await this.socket.sendMessage(chat, { delete: targetKey }); } catch (_) {}
            const history = this.msgHistory.get(chat) || [];
            this.msgHistory.set(chat, history.filter(m => m.id !== targetId));
            flushSaveMsgHistory(this.msgHistory);
            return;
        }

        if (cmdName === 'delall' || cmdName === 'deleall') {
            const ctx = raw.message.extendedTextMessage?.contextInfo;
            if (!ctx?.stanzaId) {
                await this.send(chat, `↩️ Apne ya samne wale ke message par reply karke *${pfx}delall* likhein.`);
                return;
            }
            const quotedSender = ctx.participant || (!isGroup ? chat : null);
            const deletingSelf =
                sameJid(quotedSender, this.self) ||
                sameJid(quotedSender, this.selfLid) ||
                sameJid(quotedSender, who) ||
                fromMe;

            const history = this.msgHistory.get(chat) || [];
            const matched = history.filter(item => {
                if (deletingSelf) {
                    return (
                        item.fromMe ||
                        sameJid(item.sender, this.self) ||
                        sameJid(item.sender, this.selfLid) ||
                        sameJid(item.sender, who)
                    );
                }
                return sameJid(item.sender, quotedSender);
            });

            const quotedKey = {
                remoteJid: chat,
                id: ctx.stanzaId,
                fromMe: !!deletingSelf,
                ...(!deletingSelf && isGroup && quotedSender ? { participant: quotedSender } : {})
            };

            const keysToDelete = [...matched.map(m => m.key)];
            if (!keysToDelete.some(k => k.id === quotedKey.id)) {
                keysToDelete.push(quotedKey);
            }

            let deletedCount = 0;
            for (const k of keysToDelete) {
                try {
                    await this.socket.sendMessage(chat, { delete: k });
                    deletedCount++;
                    await delay(40);
                } catch (_) {}
            }

            const deletedIds = new Set(keysToDelete.map(k => k.id));
            this.msgHistory.set(chat, history.filter(m => !deletedIds.has(m.id)));
            flushSaveMsgHistory(this.msgHistory);

            await this.socket.sendMessage(chat, { delete: raw.key }).catch(() => {});
            const statusNote = await this.send(
                chat,
                deletingSelf
                    ? `🗑️ Apke *${deletedCount}* messages delete kar diye gaye.`
                    : `🗑️ Samne wale ke *${deletedCount}* messages delete kar diye gaye.`
            );
            if (statusNote?.key) {
                await delay(1500);
                await this.socket.sendMessage(chat, { delete: statusNote.key }).catch(() => {});
            }
        }
    }

    // ==================== FAST LOOP & COMMAND EXECUTOR ====================
    async handle(cmd, payload, notify = true) {
        const { chat } = payload;
        try {
            switch (cmd) {
                case 'nc_start': {
                    const { txt, key, setName } = payload;
                    const emojis = SETS[setName] || SETS.faces;
                    const ms = timingMap[key] ?? 0;
                    const pKey = `${chat}__nc_${key}`;
                    for (const [k] of [...this.nameLoops.entries()]) {
                        if (k.startsWith(`${chat}__nc_`)) this.nameLoops.set(k, false);
                    }
                    persistTask(pKey, 'nc_start', payload);

                    for (let t = 0; t < 2; t++) {
                        const tid = `${chat}__nc_${key}_${t}`;
                        this.nameLoops.set(tid, true);
                        let i = t * 5;
                        let backoff = 0;
                        (async () => {
                            while (this.nameLoops.get(tid) && this.online) {
                                try {
                                    await this.socket.groupUpdateSubject(chat, `${dark(txt)} ${emojis[i++ % emojis.length]}`);
                                    backoff = 0;
                                    await delay(ms);
                                } catch (e) {
                                    backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : Math.max(ms, 80);
                                    await delay(backoff);
                                }
                            }
                        })();
                    }
                    if (notify) await this.send(chat, `⚡ *${key.toUpperCase()} NC START* (${ms}ms)`);
                    break;
                }

                case 'nc_stop': {
                    for (const [k] of [...this.nameLoops.entries()]) {
                        if (k.startsWith(`${chat}__nc_`)) {
                            this.nameLoops.set(k, false);
                            this.nameLoops.delete(k);
                        }
                    }
                    for (const key of Object.keys(SET_KEYS)) unpersistTask(`${chat}__nc_${key}`);
                    if (notify) await this.send(chat, `🛑 *F-SET NC STOP*`);
                    break;
                }

                case 'name_loop_start': {
                    const { txt } = payload;
                    const tid = `${chat}__nameloop`;
                    this.nameLoops.set(tid, false);
                    this.nameLoops.set(tid, true);
                    persistTask(tid, 'name_loop_start', payload);
                    (async () => {
                        let i = 0;
                        while (this.nameLoops.get(tid) && this.online) {
                            const em = MEGA_EMOJI_POOL[i++ % MEGA_EMOJI_POOL.length];
                            await HSEE.runAttack(async () => {
                                if (!this.nameLoops.get(tid)) return;
                                await this.socket.groupUpdateSubject(chat, styleText(`${em} ${txt} ${em}`)).catch(() => {});
                            });
                            await delay(120);
                        }
                    })();
                    if (notify) await this.send(chat, `⚡ *NAME LOOP START*`);
                    break;
                }

                case 'name_loop_stop': {
                    const tid = `${chat}__nameloop`;
                    this.nameLoops.set(tid, false);
                    this.nameLoops.delete(tid);
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *NAME LOOP STOP*`);
                    break;
                }

                case 'allnc_start': {
                    const { txt } = payload;
                    const tid = `${chat}__allnc`;
                    if (this.allNcLoop.has(tid)) this.allNcLoop.get(tid).on = false;
                    const task = { on: true };
                    this.allNcLoop.set(tid, task);
                    persistTask(tid, 'allnc_start', payload);

                    (async () => {
                        let i = 0;
                        let backoff = 0;
                        while (task.on && this.online) {
                            try {
                                await this.socket.groupUpdateSubject(chat, `${dark(txt)} ${ALL_NC_EMOJIS[i++ % ALL_NC_EMOJIS.length]}`);
                                backoff = 0;
                                await delay(250);
                            } catch (e) {
                                backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : 250;
                                await delay(backoff);
                            }
                        }
                    })();
                    if (notify) await this.send(chat, `⚡ *ALLNC START (${ALL_NC_EMOJIS.length} emojis)*`);
                    break;
                }

                case 'allnc_stop': {
                    const tid = `${chat}__allnc`;
                    if (this.allNcLoop.has(tid)) { this.allNcLoop.get(tid).on = false; this.allNcLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *ALLNC STOP*`);
                    break;
                }

                case 'word_start': {
                    const { txt } = payload;
                    const tid = `${chat}__wl`;
                    if (this.wordLoop.has(tid)) this.wordLoop.get(tid).on = false;
                    const task = { on: true, i: 0 };
                    this.wordLoop.set(tid, task);
                    persistTask(tid, 'word_start', payload);

                    (async () => {
                        let backoff = 0;
                        while (task.on && this.online) {
                            try {
                                const em = MEGA_EMOJI_POOL[task.i % MEGA_EMOJI_POOL.length];
                                const w = WORD_CYCLE[task.i % WORD_CYCLE.length];
                                task.i++;
                                await this.socket.groupUpdateSubject(chat, `${dark(txt)} ${w} ${em}`);
                                backoff = 0;
                                await delay(0);
                            } catch (e) {
                                backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : 80;
                                await delay(backoff);
                            }
                        }
                    })();
                    if (notify) await this.send(chat, `⚡ *WORD + MEGA EMOJI NC START*`);
                    break;
                }

                case 'word_stop': {
                    const tid = `${chat}__wl`;
                    if (this.wordLoop.has(tid)) { this.wordLoop.get(tid).on = false; this.wordLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *WORD NC STOP*`);
                    break;
                }

                case 'flag_start': {
                    const { txt } = payload;
                    const tid = `${chat}__fl`;
                    if (this.flagLoop.has(tid)) this.flagLoop.get(tid).on = false;
                    const task = { on: true };
                    this.flagLoop.set(tid, task);
                    persistTask(tid, 'flag_start', payload);

                    for (let offset = 0; offset < 2; offset++) {
                        (async (startIdx) => {
                            let idx = startIdx;
                            let backoff = 0;
                            while (task.on && this.online) {
                                try {
                                    await this.socket.groupUpdateSubject(chat, `${dark(txt)} ${FLAG_CYCLE[idx++ % FLAG_CYCLE.length]}`);
                                    backoff = 0;
                                    await delay(0);
                                } catch (e) {
                                    backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : 80;
                                    await delay(backoff);
                                }
                            }
                        })(offset * 5);
                    }
                    if (notify) await this.send(chat, `⚡ *FLAG NC START*`);
                    break;
                }

                case 'flag_stop': {
                    const tid = `${chat}__fl`;
                    if (this.flagLoop.has(tid)) { this.flagLoop.get(tid).on = false; this.flagLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *FLAG NC STOP*`);
                    break;
                }

                case 'emo_start': {
                    const { txt } = payload;
                    const tid = `${chat}__el`;
                    if (this.emojiLoop.has(tid)) this.emojiLoop.get(tid).on = false;
                    const task = { on: true };
                    this.emojiLoop.set(tid, task);
                    persistTask(tid, 'emo_start', payload);

                    for (let offset = 0; offset < 2; offset++) {
                        (async (startIdx) => {
                            let idx = startIdx;
                            let backoff = 0;
                            while (task.on && this.online) {
                                try {
                                    await this.socket.groupUpdateSubject(chat, `${dark(txt)} ${EMO_CYCLE[idx++ % EMO_CYCLE.length]}`);
                                    backoff = 0;
                                    await delay(0);
                                } catch (e) {
                                    backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : 80;
                                    await delay(backoff);
                                }
                            }
                        })(offset * 15);
                    }
                    if (notify) await this.send(chat, `⚡ *MEGA EMOJI NC START (${EMO_CYCLE.length} emojis)*`);
                    break;
                }

                case 'emo_stop': {
                    const tid = `${chat}__el`;
                    if (this.emojiLoop.has(tid)) { this.emojiLoop.get(tid).on = false; this.emojiLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *EMOJI NC STOP*`);
                    break;
                }

                case 'num_nc_start': {
                    const { nameText, ncKey } = payload;
                    const emojis = emojiArrays[ncKey] || MEGA_EMOJI_POOL;
                    const ms = ncDelays[ncKey] || 80;
                    const tid = `${chat}__numnc_${ncKey}`;
                    if (this.nameLoops.has(tid)) this.nameLoops.set(tid, false);
                    this.nameLoops.set(tid, true);
                    persistTask(tid, 'num_nc_start', payload);

                    (async () => {
                        let i = 0;
                        while (this.nameLoops.get(tid) && this.online) {
                            try {
                                await this.socket.groupUpdateSubject(chat, `${nameText} ${emojis[i++ % emojis.length]}`);
                            } catch (_) {}
                            await delay(ms);
                        }
                    })();
                    if (notify) await this.send(chat, `⚡ *${ncKey.toUpperCase()} START* (${ms}ms)`);
                    break;
                }

                case 'num_nc_stop': {
                    for (const [k] of [...this.nameLoops.entries()]) {
                        if (k.startsWith(`${chat}__numnc_`)) {
                            this.nameLoops.set(k, false);
                            this.nameLoops.delete(k);
                        }
                    }
                    for (const key of Object.keys(persistedTasks)) {
                        if (key.startsWith(`${chat}__numnc_`)) unpersistTask(key);
                    }
                    if (notify) await this.send(chat, `🛑 *NUM NC STOP*`);
                    break;
                }

                case 'triple_nc_start': {
                    const { nameText, tripleKey } = payload;
                    const combo = tripleNcCombos[tripleKey] || ['nc1', 'nc2', 'nc3'];
                    const tid = `${chat}__triple_${tripleKey}`;
                    persistTask(tid, 'triple_nc_start', payload);

                    for (const ncKey of combo) {
                        const emojis = emojiArrays[ncKey] || MEGA_EMOJI_POOL;
                        const ms = ncDelays[ncKey] || 80;
                        const subId = `${tid}_${ncKey}`;
                        this.nameLoops.set(subId, true);
                        (async () => {
                            let i = 0;
                            while (this.nameLoops.get(subId) && this.online) {
                                try {
                                    await this.socket.groupUpdateSubject(chat, `${nameText} ${emojis[i++ % emojis.length]}`);
                                } catch (_) {}
                                await delay(ms);
                            }
                        })();
                    }
                    if (notify) await this.send(chat, `⚡ *${tripleKey.toUpperCase()} START*`);
                    break;
                }

                case 'triple_nc_stop': {
                    for (const [k] of [...this.nameLoops.entries()]) {
                        if (k.startsWith(`${chat}__triple_`)) {
                            this.nameLoops.set(k, false);
                            this.nameLoops.delete(k);
                        }
                    }
                    for (const key of Object.keys(persistedTasks)) {
                        if (key.startsWith(`${chat}__triple_`)) unpersistTask(key);
                    }
                    if (notify) await this.send(chat, `🛑 *TRIPLE NC STOP*`);
                    break;
                }

                case 'tne_start': {
                    const { tneText, tneDelay, fontStyle, ncKey } = payload;
                    const emojis = emojiArrays[ncKey] || MEGA_EMOJI_POOL;
                    const tid = `${chat}__tne`;
                    if (this.tneLoop.has(tid)) this.tneLoop.get(tid).on = false;
                    const task = { on: true };
                    this.tneLoop.set(tid, task);
                    persistTask(tid, 'tne_start', payload);

                    (async () => {
                        let i = 0;
                        while (task.on && this.online) {
                            try {
                                await this.socket.groupUpdateSubject(chat, `${convertToFont(tneText, fontStyle)} ${emojis[i++ % emojis.length]}`);
                            } catch (_) {}
                            await delay(tneDelay);
                        }
                    })();
                    if (notify) await this.send(chat, `🎨 *TNE START* (${tneDelay}ms)`);
                    break;
                }

                case 'tne_stop': {
                    const tid = `${chat}__tne`;
                    if (this.tneLoop.has(tid)) { this.tneLoop.get(tid).on = false; this.tneLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *TNE STOP*`);
                    break;
                }

                case 'fdesc_start': {
                    const { text } = payload;
                    const tid = `${chat}__fdesc`;
                    if (this.fdescLoop.has(tid)) this.fdescLoop.get(tid).live = false;
                    const task = { live: true };
                    this.fdescLoop.set(tid, task);
                    persistTask(tid, 'fdesc_start', payload);

                    (async () => {
                        let i = 0;
                        while (task.live && this.online) {
                            try {
                                const em = EMO_CYCLE[i++ % EMO_CYCLE.length];
                                await this.socket.groupUpdateDescription(chat, `${dark(text)} ${em}`.slice(0, 512));
                                await delay(25);
                            } catch (e) {
                                await delay(isRateErr(e) ? 800 : 120);
                            }
                        }
                    })();
                    if (notify) await this.send(chat, `⚡ *FDESC START*`);
                    break;
                }

                case 'fdesc_stop': {
                    const tid = `${chat}__fdesc`;
                    if (this.fdescLoop.has(tid)) { this.fdescLoop.get(tid).live = false; this.fdescLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *FDESC STOP*`);
                    break;
                }

                case 'desc_flash_start': {
                    const { text } = payload;
                    const tid = `${chat}__descflash`;
                    if (this.fdescLoop.has(tid)) this.fdescLoop.get(tid).live = false;
                    const task = { live: true };
                    this.fdescLoop.set(tid, task);
                    persistTask(tid, 'desc_flash_start', payload);
                    (async () => {
                        while (task.live && this.online) {
                            const em = globalEmojiList[Math.floor(Math.random() * globalEmojiList.length)];
                            await HSEE.runAttack(async () => {
                                if (!task.live) return;
                                await this.socket.groupUpdateDescription(chat, styleText(`${text} ${em}`).slice(0, 512)).catch(() => {});
                            });
                            await delay(1500);
                        }
                    })();
                    if (notify) await this.send(chat, `📝 *DESC FLASH START*`);
                    break;
                }

                case 'desc_flash_stop': {
                    const tid = `${chat}__descflash`;
                    if (this.fdescLoop.has(tid)) { this.fdescLoop.get(tid).live = false; this.fdescLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *DESC FLASH STOP*`);
                    break;
                }

                case 'gcpfp_start': {
                    const { imgBase64 } = payload;
                    const buf = Buffer.from(imgBase64, 'base64');
                    const tid = `${chat}__gcpfp`;
                    if (this.gcpfpLoop.has(tid)) this.gcpfpLoop.get(tid).live = false;
                    const task = { live: true };
                    this.gcpfpLoop.set(tid, task);
                    persistTask(tid, 'gcpfp_start', payload);

                    (async () => {
                        while (task.live && this.online) {
                            try {
                                await this.socket.updateProfilePicture(chat, buf);
                            } catch (_) {}
                            await delay(4000);
                        }
                    })();
                    if (notify) await this.send(chat, `🖼️ *GCPFP START*`);
                    break;
                }

                case 'gcpfp_stop': {
                    const tid = `${chat}__gcpfp`;
                    if (this.gcpfpLoop.has(tid)) { this.gcpfpLoop.get(tid).live = false; this.gcpfpLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *GCPFP STOP*`);
                    break;
                }

                case 'spam_start': {
                    const { target = 'TARGET', ms = 120 } = payload;
                    const safeMs = Math.max(Number(ms) || 120, 10);
                    const tid = `${chat}__sp`;
                    if (this.spamLoop.has(tid)) this.spamLoop.get(tid).on = false;
                    const task = { on: true };
                    this.spamLoop.set(tid, task);
                    persistTask(tid, 'spam_start', { chat, target, ms: safeMs });

                    (async () => {
                        let idx = 0;
                        let backoff = 0;
                        while (task.on && this.online) {
                            try {
                                const msgBody = render15LineBomb(WAR_4_STYLES[idx++ % WAR_4_STYLES.length], target);
                                await this.socket.sendMessage(chat, { text: msgBody });
                                backoff = 0;
                                await delay(safeMs);
                            } catch (e) {
                                backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : safeMs;
                                await delay(backoff);
                            }
                        }
                    })();
                    if (notify) await this.send(chat, `💣 *SPAM START* (${safeMs}ms)`);
                    break;
                }

                case 'spam_text_start': {
                    const { txt } = payload;
                    const tid = `${chat}__sp_txt`;
                    if (this.spamLoop.has(tid)) this.spamLoop.get(tid).on = false;
                    const task = { on: true };
                    this.spamLoop.set(tid, task);
                    persistTask(tid, 'spam_text_start', payload);
                    for (let t = 0; t < Math.min(THREADS_PER_BOT, 12); t++) {
                        (async (tIdx) => {
                            await delay(tIdx * 15);
                            while (task.on && this.online) {
                                const e1 = globalEmojiList[Math.floor(Math.random() * globalEmojiList.length)];
                                const e2 = globalEmojiList[Math.floor(Math.random() * globalEmojiList.length)];
                                try {
                                    await this.socket.sendMessage(chat, { text: `${e1} ${txt} ${e2}` });
                                } catch (_) {
                                    await delay(250);
                                }
                            }
                        })(t);
                    }
                    if (notify) await this.send(chat, `🌊 *SPAM TEXT START*`);
                    break;
                }

                case 'spam_stop': {
                    for (const k of ['__sp', '__sp_txt']) {
                        const tid = `${chat}${k}`;
                        if (this.spamLoop.has(tid)) { this.spamLoop.get(tid).on = false; this.spamLoop.delete(tid); }
                        unpersistTask(tid);
                    }
                    if (notify) await this.send(chat, `🛑 *SPAM STOP*`);
                    break;
                }

                case 'spamfast_start': {
                    const { txt = 'LIONX GOD', ms = 0, quoteObj = null } = payload;
                    const tid = `${chat}__spamfast`;
                    if (this.spamFastLoop.has(tid)) this.spamFastLoop.get(tid).on = false;
                    const task = { on: true };
                    this.spamFastLoop.set(tid, task);
                    persistTask(tid, 'spamfast_start', { chat, txt, ms });
                    for (let t = 0; t < Math.min(THREADS_PER_BOT, 15); t++) {
                        (async (tIdx) => {
                            await delay(tIdx * 10);
                            while (task.on && this.online) {
                                try {
                                    await this.socket.sendMessage(chat, { text: txt }, quoteObj ? { quoted: quoteObj } : {});
                                } catch (_) {
                                    await delay(200);
                                }
                                if (ms > 0) await delay(ms);
                            }
                        })(t);
                    }
                    if (notify) await this.send(chat, `🚀 *SPAMFAST START* (${ms}ms)`);
                    break;
                }

                case 'spamfast_stop': {
                    const tid = `${chat}__spamfast`;
                    if (this.spamFastLoop.has(tid)) { this.spamFastLoop.get(tid).on = false; this.spamFastLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *SPAMFAST STOP*`);
                    break;
                }

                case 'spamx_start': {
                    const { targetJid, paragraphs = [] } = payload;
                    const tid = `${chat}__spamx`;
                    if (this.spamXLoop.has(tid)) this.spamXLoop.get(tid).on = false;
                    const task = { on: true, idx: 0 };
                    this.spamXLoop.set(tid, task);
                    for (let t = 0; t < Math.min(THREADS_PER_BOT, 15); t++) {
                        (async (tIdx) => {
                            await delay(tIdx * 10);
                            while (task.on && this.online && paragraphs.length > 0) {
                                const para = paragraphs[task.idx++ % paragraphs.length];
                                try {
                                    await this.socket.sendMessage(chat, { text: para, mentions: [targetJid] });
                                } catch (_) {
                                    await delay(250);
                                }
                            }
                        })(t);
                    }
                    if (notify) await this.send(chat, `💀 *SPAMX ACTIVE* on @${targetJid.split('@')[0]}`, [targetJid]);
                    break;
                }

                case 'spamx_stop': {
                    const tid = `${chat}__spamx`;
                    if (this.spamXLoop.has(tid)) { this.spamXLoop.get(tid).on = false; this.spamXLoop.delete(tid); }
                    for (const k of [...this.pendingSpamX.keys()]) {
                        if (k.startsWith(`${chat}_`)) this.pendingSpamX.delete(k);
                    }
                    if (notify) await this.send(chat, `🛑 *SPAMX STOP*`);
                    break;
                }

                case 'txt_start': {
                    const { txt, ms, taskId } = payload;
                    const tid = taskId || `${chat}__tx`;
                    if (this.txtLoop.has(tid)) this.txtLoop.get(tid).on = false;
                    const task = { on: true };
                    this.txtLoop.set(tid, task);
                    persistTask(tid, 'txt_start', { ...payload, taskId: tid });

                    (async () => {
                        let backoff = 0;
                        while (task.on && this.online) {
                            try {
                                await this.socket.sendMessage(chat, { text: dark(txt) });
                                backoff = 0;
                                await delay(ms);
                            } catch (e) {
                                backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : ms;
                                await delay(backoff);
                            }
                        }
                    })();
                    if (notify) await this.send(chat, `⚡ *TXT START* (${ms}ms)`);
                    break;
                }

                case 'txt_stop': {
                    const tid = payload.taskId || `${chat}__tx`;
                    if (this.txtLoop.has(tid)) { this.txtLoop.get(tid).on = false; this.txtLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *TXT STOP*`);
                    break;
                }

                case 'slide_start': {
                    const { txt, ms, mark, refId, refMsg } = payload;
                    const tid = `${chat}__slide_${mark}`;
                    if (this.slideLoop.has(tid)) this.slideLoop.get(tid).live = false;
                    const task = {
                        live: true,
                        room: chat,
                        mark,
                        ref: { key: { remoteJid: chat, fromMe: false, id: refId, participant: mark }, message: refMsg }
                    };
                    this.slideLoop.set(tid, task);
                    persistTask(tid, 'slide_start', payload);

                    (async () => {
                        let backoff = 0;
                        while (task.live && this.online) {
                            try {
                                await this.socket.sendMessage(chat, { text: dark(txt) }, { quoted: task.ref });
                                backoff = 0;
                                await delay(ms);
                            } catch (e) {
                                backoff = isRateErr(e) ? Math.min(backoff + 700, 4000) : ms;
                                await delay(backoff);
                            }
                        }
                    })();
                    if (notify) await this.send(chat, `⚡ *SLIDE START* (${ms}ms)`);
                    break;
                }

                case 'slide_stop': {
                    for (const [k, v] of [...this.slideLoop.entries()]) {
                        if (v.room === chat) {
                            v.live = false;
                            this.slideLoop.delete(k);
                            unpersistTask(k);
                        }
                    }
                    if (notify) await this.send(chat, `🛑 *SLIDE STOP*`);
                    break;
                }

                case 'target_start': {
                    const { targets = [] } = payload;
                    const tid = `${chat}__target`;
                    this.targetLoop.set(tid, { active: true, targets });
                    persistTask(tid, 'target_start', payload);
                    if (notify) await this.send(chat, `🎯 *TARGET LOCKED* (${targets.length})`);
                    break;
                }

                case 'target_stop': {
                    const tid = `${chat}__target`;
                    if (this.targetLoop.has(tid)) { this.targetLoop.get(tid).active = false; this.targetLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *TARGET STOP*`);
                    break;
                }

                case 'autoreply_start': {
                    const { targets = [], text } = payload;
                    const tid = `${chat}__autoreply`;
                    this.autoReplyLoop.set(tid, { active: true, targets, text });
                    persistTask(tid, 'autoreply_start', payload);
                    if (notify) await this.send(chat, `🤖 *AUTO-REPLY START*`);
                    break;
                }

                case 'replyall_start': {
                    const { text } = payload;
                    const tid = `${chat}__replyall`;
                    this.replyAllLoop.set(tid, { active: true, text });
                    persistTask(tid, 'replyall_start', payload);
                    if (notify) await this.send(chat, `📥 *REPLY-ALL START*`);
                    break;
                }

                case 'replyall_stop': {
                    const tid = `${chat}__replyall`;
                    if (this.replyAllLoop.has(tid)) { this.replyAllLoop.get(tid).active = false; this.replyAllLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *REPLY-ALL STOP*`);
                    break;
                }

                case 'swipe_start': {
                    const { reply } = payload;
                    const tid = `${chat}__sw`;
                    this.swipeLoop.set(tid, { live: true, reply });
                    persistTask(tid, 'swipe_start', payload);
                    if (notify) await this.send(chat, `🔁 *SWIPE START*`);
                    break;
                }

                case 'swipe_stop': {
                    const tid = `${chat}__sw`;
                    if (this.swipeLoop.has(tid)) { this.swipeLoop.get(tid).live = false; this.swipeLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *SWIPE STOP*`);
                    break;
                }

                case 'poll_start': {
                    const { name, values, selectableCount = 1, ms = 600 } = payload;
                    const tid = `${chat}__poll`;
                    if (this.pollLoop.has(tid)) this.pollLoop.get(tid).on = false;
                    const task = { on: true };
                    this.pollLoop.set(tid, task);
                    persistTask(tid, 'poll_start', payload);

                    (async () => {
                        while (task.on && this.online) {
                            try {
                                await this.socket.sendMessage(chat, {
                                    poll: {
                                        name: dark(name),
                                        values: values.map(v => dark(v)),
                                        selectableCount: Number(selectableCount) || 1
                                    }
                                });
                            } catch (_) {}
                            await delay(ms);
                        }
                    })();
                    if (notify) await this.send(chat, `📊 *POLL START* (${ms}ms)`);
                    break;
                }

                case 'poll_stop': {
                    const tid = `${chat}__poll`;
                    if (this.pollLoop.has(tid)) { this.pollLoop.get(tid).on = false; this.pollLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *POLL STOP*`);
                    break;
                }

                case 'voice_start': {
                    const { txt, ms } = payload;
                    const tid = `${chat}__vc`;
                    if (this.voiceLoop.has(tid)) this.voiceLoop.get(tid).on = false;
                    const task = { on: true };
                    this.voiceLoop.set(tid, task);
                    persistTask(tid, 'voice_start', payload);

                    (async () => {
                        while (task.on && this.online) {
                            try {
                                const { buffer, mimetype, ptt } = await makeTTS(txt);
                                await this.socket.sendMessage(chat, { audio: buffer, mimetype, ptt });
                            } catch (_) {}
                            await delay(ms);
                        }
                    })();
                    if (notify) await this.send(chat, `🎤 *VOICE START* (${ms}ms)`);
                    break;
                }

                case 'voice_stop': {
                    const tid = `${chat}__vc`;
                    if (this.voiceLoop.has(tid)) { this.voiceLoop.get(tid).on = false; this.voiceLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *VOICE STOP*`);
                    break;
                }

                case 'img_start': {
                    const { ms, data, mime } = payload;
                    const buf = Buffer.from(data, 'base64');
                    const tid = `${chat}__im`;
                    if (this.imgLoop.has(tid)) this.imgLoop.get(tid).on = false;
                    const task = { on: true };
                    this.imgLoop.set(tid, task);
                    persistTask(tid, 'img_start', payload);

                    (async () => {
                        while (task.on && this.online) {
                            try {
                                await this.socket.sendMessage(chat, { image: buf, mimetype: mime });
                            } catch (_) {}
                            await delay(ms);
                        }
                    })();
                    if (notify) await this.send(chat, `📸 *IMG START* (${ms}ms)`);
                    break;
                }

                case 'img_stop': {
                    const tid = `${chat}__im`;
                    if (this.imgLoop.has(tid)) { this.imgLoop.get(tid).on = false; this.imgLoop.delete(tid); }
                    unpersistTask(tid);
                    if (notify) await this.send(chat, `🛑 *IMG STOP*`);
                    break;
                }

                case 'sticker_start': {
                    const { data } = payload;
                    const buf = Buffer.from(data, 'base64');
                    const tid = `${chat}__st`;
                    if (this.stickerLoop.has(tid)) this.stickerLoop.get(tid).on = false;
                    const task = { on: true };
                    this.stickerLoop.set(tid, task);
                    (async () => {
                        while (task.on && this.online) {
                            try {
                                await this.socket.sendMessage(chat, { sticker: buf });
                            } catch (_) {}
                            await delay(1800);
                        }
                    })();
                    if (notify) await this.send(chat, `🎭 *STICKER LOOP START*`);
                    break;
                }

                case 'sticker_stop': {
                    const tid = `${chat}__st`;
                    if (this.stickerLoop.has(tid)) { this.stickerLoop.get(tid).on = false; this.stickerLoop.delete(tid); }
                    if (notify) await this.send(chat, `🛑 *STICKER LOOP STOP*`);
                    break;
                }

                case 'kill_all': {
                    this.stopAllLocal(chat);
                    clearPersistedTasksForChat(chat);
                    if (notify) await this.send(chat, `🛑 *ALL LOOPS STOP*`);
                    break;
                }
            }
        } catch (e) {
            console.error(`[${this.id}] handle err:`, e.message);
        }
    }
}

// ==================== HUB ====================
class Hub {
    constructor() {
        this.sessions = new Map();
        this.router = new Router();
        this.disk = readJson(PATH_BOTS, { count: 0, bots: [] });
        this.count = this.disk.count || 0;
    }

    _save() {
        writeJson(PATH_BOTS, {
            count: this.count,
            bots: [...this.sessions.entries()].map(([id, s]) => ({
                id,
                phone: s.phone
            }))
        });
    }

    async boot(askFn, isAuto = false, useQR = false) {
        const saved = Array.isArray(this.disk.bots) ? this.disk.bots : [];
        if (saved.length > 0) {
            console.log(`🔄 Restoring ${saved.length} bot session(s)...`);
            for (const b of saved) {
                const s = new Session(b.id, b.phone, this, null, useQR);
                this.sessions.set(b.id, s);
                this.router.attach(b.id, s);
                await s.init();
                await delay(800);
            }
        } else if (!isAuto && askFn) {
            if (useQR) {
                await this.link('', null, true);
            } else {
                const ph = (await askFn('Enter primary bot phone number with country code (e.g. 919876543210): ')).replace(/\D/g, '');
                if (ph.length >= 10) {
                    await this.link(ph, null, false);
                } else {
                    console.log('⚠️ No valid number entered. You can use addbot later.');
                }
            }
        }
    }

    async link(phone, notifyJid = null, useQR = false) {
        this.count++;
        const id = `Bot_${this.count}`;
        const s = new Session(id, phone, this, notifyJid, useQR);
        this.sessions.set(id, s);
        this.router.attach(id, s);
        await s.init();
        this._save();
        return `✅ Session *${id}* created for +${phone || 'QR'}. Pairing code / QR ready.`;
    }

    unlink(id) {
        if (this.sessions.has(id)) {
            this.router.detach(id);
            this.sessions.delete(id);
            this._save();
        }
    }
}

// ==================== STARTUP ====================
ensureDir(DATA_DIR);
ensureDir(AUTH_DIR);

const isAutoMode = process.argv.includes('--auto');
if (fs.existsSync(STOP_FLAG_FILE)) {
    try { fs.unlinkSync(STOP_FLAG_FILE); } catch (_) {}
}

const hub = new Hub();

if (!isAutoMode && process.stdin.isTTY) {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
    const ask = (q) => new Promise(r => rl.question(q, r));

    const choice = (await ask('\n1. Purana session chalana hai\n2. Naya fresh session banana hai\nChoice (1/2): ')).trim();
    let useQR = false;
    if (choice === '2') {
        if (fs.existsSync(AUTH_DIR)) {
            for (const entry of fs.readdirSync(AUTH_DIR)) {
                fs.rmSync(path.join(AUTH_DIR, entry), { recursive: true, force: true });
            }
        }
        writeJson(PATH_BOTS, { count: 0, bots: [] });
        persistedTasks = {};
        writeJson(PATH_TASKS, {});
        savedMsgHistory = {};
        writeJson(PATH_MSG_HIST, {});
        console.log('🗑️ Old session cleared.\n');
        const qrAns = (await ask('Use QR for primary bot? (y/n): ')).trim().toLowerCase();
        useQR = qrAns === 'y';
    }

    await hub.boot(ask, false, useQR);
    rl.close();

    const termRl = readline.createInterface({ input: process.stdin, output: process.stdout });
    termRl.on('line', (line) => {
        const c = line.trim().toLowerCase();
        if (c === 'status') {
            hub.router.getAll().forEach(b => console.log(` - ${b.id}: ${b.online ? 'Online' : 'Offline'}`));
        } else if (c === 'exit') {
            process.exit(0);
        }
    });
} else {
    await hub.boot(null, true, false);
}
