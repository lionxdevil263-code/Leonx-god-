import { Telegraf } from 'telegraf';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execSync } from 'child_process';

// ==================== ULTRA ANTI-CRASH SYSTEM ====================
process.on('uncaughtException', (err) => {
    console.log(`[ANTI-CRASH] ${err?.message || err}`);
});
process.on('unhandledRejection', (reason) => {
    console.log(`[ANTI-REJECTION] ${reason?.message || reason}`);
});
process.setMaxListeners(0);

// ==================== BOOTSTRAP CONFIG (USER PROVIDED) ====================
const BOOTSTRAP = {
    primaryToken: process.env.BOT_TOKEN || '9085733577:AAGA3pNG1vJ6KYrlH7BBppm-UZmVYVrTL9E',
    defaultOwnerId: Number(process.env.OWNER_ID || 6746030040),
    apiId: Number(process.env.TG_API_ID || 34640941),
    harshApi: process.env.HARSH_API || '8271ede093e2d7ec0d021872448da126'
};

// ==================== STORAGE & JSON HELPERS ====================
const DATA_DIR = path.join(process.cwd(), 'data');
const PATH_USERS = path.join(DATA_DIR, 'users.json');
const PATH_BOTS = path.join(DATA_DIR, 'bots.json');
const PATH_CFG = path.join(DATA_DIR, 'config.json');
const PATH_LOCKS = path.join(DATA_DIR, 'lockedUsers.json');
const PATH_BURNED = path.join(DATA_DIR, 'burnedUsers.json');
const PATH_TIMING = path.join(DATA_DIR, 'timing.json');
const PATH_TASKS = path.join(DATA_DIR, 'activeTasks.json');

fs.mkdirSync(DATA_DIR, { recursive: true });

function readJson(filePath, def) {
    try {
        if (fs.existsSync(filePath)) return JSON.parse(fs.readFileSync(filePath, 'utf8'));
    } catch (_) {}
    return typeof def === 'function' ? def() : JSON.parse(JSON.stringify(def));
}

function writeJson(filePath, data) {
    try {
        const tmp = `${filePath}.tmp`;
        fs.writeFileSync(tmp, JSON.stringify(data, null, 2));
        fs.renameSync(tmp, filePath);
    } catch (e) {
        console.error(`[WRITE-ERR] ${filePath}:`, e.message);
    }
}

let usersStore = readJson(PATH_USERS, { owners: [BOOTSTRAP.defaultOwnerId], subs: {} });
if (!Array.isArray(usersStore.owners)) usersStore.owners = [BOOTSTRAP.defaultOwnerId];
if (!usersStore.owners.includes(BOOTSTRAP.defaultOwnerId)) usersStore.owners.unshift(BOOTSTRAP.defaultOwnerId);
if (!usersStore.subs || typeof usersStore.subs !== 'object') usersStore.subs = {};

let botsStore = readJson(PATH_BOTS, { tokens: [BOOTSTRAP.primaryToken] });
if (!Array.isArray(botsStore.tokens)) botsStore.tokens = [];
if (!botsStore.tokens.includes(BOOTSTRAP.primaryToken)) botsStore.tokens.unshift(BOOTSTRAP.primaryToken);

let cfg = readJson(PATH_CFG, {
    prefix: '.',
    autoReact: true,
    autoReactEmoji: null,
    privateChats: [],
    apiId: BOOTSTRAP.apiId,
    harshApi: BOOTSTRAP.harshApi
});
let lockedUsers = readJson(PATH_LOCKS, {});
let burnedUsers = readJson(PATH_BURNED, {});
let privateChats = new Set(Array.isArray(cfg.privateChats) ? cfg.privateChats : []);
let timingMap = readJson(PATH_TIMING, { f1: 80, f2: 80, f3: 80, f4: 80, f5: 80, f6: 80, f7: 80 });
let persistedTasks = readJson(PATH_TASKS, {});

const saveUsers = () => writeJson(PATH_USERS, usersStore);
const saveBots = () => writeJson(PATH_BOTS, botsStore);
const saveCfg = () => { cfg.privateChats = [...privateChats]; writeJson(PATH_CFG, cfg); };
const saveLocks = () => writeJson(PATH_LOCKS, lockedUsers);
const saveBurned = () => writeJson(PATH_BURNED, burnedUsers);
const saveTiming = () => writeJson(PATH_TIMING, timingMap);
const saveTasks = () => writeJson(PATH_TASKS, persistedTasks);

// ==================== FULL EMOJI BANK (A-Z USER LIST -> NC BANKS) ====================
const RAW_EMOJI_STRING = `
😀 😃 😄 😁 😆 😅 😂 🤣 🥲 🥹 😊 😇 🙂 🙃 😉 😌 😍 🥰 😘 😗 😙 😚 😋 😛 😝 😜 🤪 🤨 🧐 🤓 😎 🥸 🤩 🥳 😏 😒 😞 😔 😟 😕 🙁 ☹️ 😣 😖 😫 😩 🥺 😢 😭 😤 😠 😡 🤬 🤯 😳 🥵 🥶 😱 😨 😰 😥 😓 🤗 🤔 🤭 🫢 🫣 🤫 🤥 😶 😐 😑 😬 🙄 😯 😦 😧 😮 😲 🥱 😴 🤤 😪 😵 🤐 🥴 🤢 🤮 🤧 😷 🤒 🤕 🤑 🤠 😈 👿 👹 👺 💀 ☠️ 👻 👽 👾 🤖 💩 😺 😸 😹 😻 😼 😽 🙀 😿 😾 🫨 🫩 🫠 🫡 🫤 🫥 😶‍🌫️ 😮‍💨 😵‍💫 🙂‍↔️ 🙂‍↕️
👋 🤚 🖐 ✋ 🖖 👌 🤌 🤏 ✌️ 🤞 🤟 🤘 🤙 👈 👉 👆 👇 👍 👎 ✊ 👊 🤛 🤜 👏 🙌 🫶 👐 🤦 💁 🙋 🙇 🤷 💆 💇 🚶 🏃 💃 🕺 👯 🧖 🧗 🏇 ⛷ 🏂 🏌️ 🏄 🚣 🏊 🚴 🚵 🤸 🤼 🤽 🤾 🤹 💅 🤳 💪 🦵 🦶 👂 🦻 👃 🧠 🫀 🫁 🦷 🦴 👀 👁 👅 👄 💋 🩸 🤝 🫱🏻‍🫲🏼 🫱🏼‍🫲🏽 🫱🏽‍🫲🏾 🫱🏾‍🫲🏿 🫶🏻 🫶🏼 🫶🏽 🫶🏾 🫶🏿 🫂 🏻 🏼 🏽 🏾 🏿
👶 👧 🧒 👦 👩 🧑 👨 👵 🧓 👴 👮 🕵️ 💂 🥷 👷 🤴 👸 👳 👲 🧕 🤵 👰 🤰 🫃 🫄 🤱 👼 🎅 🤶 🦸 🦹 🧙 🧚 🧛 🧜 🧝 🧞 🧟 🧌 🧑‍💻 👩‍💻 👨‍💻 🧑‍🔬 👩‍🔬 👨‍🔬 🧑‍🎨 👩‍🎨 👨‍🎨 🧑‍🚀 👩‍🚀 👨‍🚀 🧑‍🚒 👩‍🚒 👨‍🚒 🙋‍♂️ 🙋‍♀️ 🤷‍♂️ 🤷‍♀️ 🤦‍♂️ 🤦‍♀️ 🤦🏿‍♂️ 🤦🏿‍♀️ 🙅‍♂️ 🙅‍♀️ 🙆‍♂️ 🙆‍♀️ 💁‍♂️ 💁‍♀️ 🙇‍♂️ 🙇‍♀️ 🙎‍♂️ 🙎‍♀️ 🙍‍♂️ 🙍‍♀️ 🧖‍♂️ 🧖‍♀️ 🧗‍♂️ 🧗‍♀️ 🏋️‍♂️ 🏋️‍♀️ 🚴‍♂️ 🚴‍♀️ 🚵‍♂️ 🚵‍♀️ 🏃‍♂️ 🏃‍♀️ 🚶‍♂️ 🚶‍♀️ 👨‍👩‍👧 👨‍👩‍👧‍👦 👨‍👩‍👦‍👦 👨‍👩‍👧‍👧 👨‍👨‍👦 👨‍👨‍👧 👨‍👨‍👧‍👦 👨‍👨‍👦‍👦 👨‍👨‍👧‍👧 👩‍👩‍👦 👩‍👩‍👧 👩‍👩‍👧‍👦 👩‍👩‍👦‍👦 👩‍👩‍👧‍👧 👩‍❤️‍👨 👨‍❤️‍👨 👩‍❤️‍👩 👩‍❤️‍💋‍👨 👨‍❤️‍💋‍👨 👩‍❤️‍💋‍👩
🐶 🐱 🐭 🐹 🐰 🦊 🐻 🐼 🐨 🐯 🦁 🐮 🐷 🐽 🐸 🐵 🙈 🙉 🙊 🐒 🐔 🐧 🐦 🐤 🐣 🐥 🦆 🦅 🦉 🦇 🐺 🐗 🐴 🦄 🐝 🐛 🦋 🐌 🐞 🐜 🪲 🪳 🦟 🪰 🪱 🐢 🐍 🦎 🦖 🦕 🐙 🦑 🦐 🦞 🦀 🐡 🐠 🐟 🐬 🐳 🐋 🦈 🐊 🐅 🐆 🦓 🦍 🦧 🦣 🐘 🦛 🦏 🐪 🐫 🦒 🦘 🦬 🐃 🐂 🐄 🐎 🐖 🐏 🐑 🦙 🐐 🦌 🐕 🐩 🦮 🐈 🐓 🦃 🦚 🦜 🦢 🦩 🕊 🐇 🦝 🦨 🦡 🦫 🦦 🦥 🐁 🐀 🦔 🐾 🐉 🐲 🐈‍⬛ 🐕‍🦺 🐻‍❄️ 🐦‍🔥 🪿 🪽 🪼 🪻 🪸 🪷 🪴 🪳 🪲 🪱 🪰 🪮 🪏 🫎 🫍 🫆 🌵 🎄 🌲 🌳 🌴 🌱 🌿 ☘️ 🍀 🎍 🪴 🎋 🍃 🍂 🍁 🪺 🪹 🍄 🐚 🪨
🍏 🍎 🍐 🍊 🍋 🍌 🍉 🍇 🍓 🫐 🍈 🍒 🍑 🥭 🍍 🥥 🥝 🍅 🍆 🥑 🥦 🥬 🥒 🌶 🫑 🌽 🥕 🫒 🧄 🧅 🥔 🍠 🥐 🥯 🍞 🥖 🥨 🧀 🥚 🍳 🧈 🥞 🧇 🥓 🥩 🍗 🍖 🌭 🍔 🍟 🍕 🫓 🥪 🥙 🧆 🌮 🌯 🫔 🥗 🥘 🫕 🥫 🍝 🍜 🍲 🍛 🍣 🍱 🥟 🦪 🍤 🍙 🍚 🍘 🍥 🥠 🥮 🍢 🍡 🍧 🍨 🍦 🥧 🧁 🍰 🎂 🍮 🍭 🍬 🍫 🍿 🍩 🍪 🌰 🥜 🫘 🫛 🫚 🫜 🫝 🫞 🫟 🫙 🫗 ☕ 🫖 🍵 🧃 🥤 🧋 🍶 🍺 🍻 🥂 🍷 🥃 🍸 🍹 🧉 🍾 🧊 🥄 🍴 🍽 🥣 🥡 🥢 🧂 🍋‍🟩 🍄‍🟫
🌍 🌎 🌐 🗺 🧭 🏔 ⛰ 🌋 🗻 🏕 🏖 🏜 🏝 🏞 🏟 🏛 🏗 🧱 🪵 🛖 🏘 🏚 🏠 🏡 🏢 🏣 🏤 🏥 🏦 🏨 🏩 🏪 🏫 🏬 🏭 🏯 🏰 💒 🗼 🗽 ⛪ 🕌 🛕 🕍 ⛩ 🕋 ⛲ ⛺ 🌁 🌃 🏙 🌄 🌅 🌆 🌇 🌉 ♨️ 🎠 🛝 🎡 🎢 💈 🎪 🚂 🚃 🚄 🚅 🚆 🚇 🚈 🚉 🚊 🚝 🚞 🚋 🚌 🚍 🚐 🚑 🚒 🚓 🚔 🚕 🚖 🚗 🚘 🚙 🛻 🚚 🚛 🚜 🏎 🏍 🛵 🦽 🦼 🛺 🚲 🛴 🛹 🛼 🚏 ⛽ 🛢 🚨 🚥 🚦 🛑 🚧 ⚓ 🛟 ⛵ 🛶 🚤 🛳 ⛴ 🛥 🚢 ✈️ 🛩 🛫 🛬 🪂 💺 🚁 🚟 🚠 🚡 🚀 🛸 🛎 🧳 ⌛ ⏳ ⌚ ⏰ ⏱ ⏲ 🕰 🕛 🕐 🕑 🕒 🕓 🕔 🕕 🕖 🕗 🕘 🕙 🕚 🌑 🌒 🌓 🌔 🌕 🌖 🌗 🌘 🌙 🌚 🌛 🌜 🌡 ☀️ 🌝 🌞 🪐 ⭐ 🌟 🌠 🌌 ☁️ ⛅ ⛈ 🌤 🌥 🌦 🌧 🌨 🌩 🌪 🌫 🌬 🌀 🌈 🌂 ☂️ ☔ ⛱ ⚡ ❄️ ☃️ ⛄ ☄️ 🔥 💧 🫧
⚽ 🏀 🏈 ⚾ 🥎 🎾 🏐 🏉 🥏 🎱 🪀 🏓 🏸 🏒 🏑 🥍 🏏 🪃 🥅 ⛳ 🪁 🏹 🎣 🤿 🥊 🥋 🎽 🛷 ⛸ 🥌 🎿 🏋️ 🤼 🤸 ⛹️ 🤺 🤾 🧘 🏊 🤽 🚣 🧗 🚵 🚴 🏆 🥇 🥈 🥉 🏅 🎖 🏵 🎗 🎫 🎟 🎭 🩰 🎨 🎬 🎤 🎧 🎼 🎹 🥁 🪘 🎷 🎺 🎸 🪕 🎻 🎲 🧩 ♟ 🎯 🎮 🎰 🎳 🪩 🪭 🪇 🪈 🪉
📱 📲 💻 ⌨️ 🖥 🖨 🖱 🖲 🕹 🗜 💽 💾 💿 📀 📼 📷 📸 📹 🎥 📽 🎞 📞 ☎️ 📟 📠 📺 📻 🎙 🎚 🎛 📡 🔋 🪫 🔌 💡 🔦 🕯 🪔 🧯 💸 💵 💴 💶 💷 🪙 💰 💳 🧾 💎 ⚖️ 🪜 🔧 🔨 ⚒ 🛠 ⛏ 🪓 🪚 🔩 ⚙️ 🪤 🧲 🔫 💣 🧨 🔪 🗡 ⚔️ 🛡 🚬 ⚰️ 🪦 ⚱️ 🏺 🔮 📿 🧿 🪬 🪪 ⚗️ 🔭 🔬 🕳 🩹 🩺 🩻 🩼 💊 💉 🧬 🦠 🧫 🧪 🧹 🪠 🧺 🧻 🚽 🚰 🚿 🛁 🛀 🧼 🪥 🪒 🧽 🪣 🧴 🔑 🗝 🚪 🪑 🛋 🛏 🛌 🧸 🪆 🖼 🪞 🪟 🛍 🛒 🎁 🎈 🎏 🎀 🪄 🪅 🎉 🎊 🧧 ✉️ 📩 📨 📧 💌 📥 📤 📦 🏷 🪧 📪 📫 📬 📭 📮 📯 📜 📃 📄 📑 📊 📈 📉 🗒 🗓 📆 📅 🗑 📇 🔒 🔓 🔏 🔐 🔍 🔎 📋 📌 📍 📎 🖇 ✂️ 🗂 🗃 🗄 🗳 🗞 📰 📓 📒 📕 📗 📘 📙 📚 📖 🔗 ⛓️ ⛓️‍💥 🖊 🖋 ✒️ 📝 🖍 🖌 📐 📏
🧡 ❤️ 💛 💚 💙 💜 🖤 🤍 🤎 🩷 🩵 🩶 💔 ❤️‍🔥 ❤️‍🩹 ❣️ 💕 💞 💓 💗 💖 💘 💝 💟 ☮️ ✝️ ☪️ 🕉 ☸️ ✡️ 🔯 🕎 ☯️ ☦️ 🛐 ⛎ ♈ ♉ ♊ ♋ ♌ ♍ ♎ ♏ ♐ ♑ ♒ ♓ 🆔 ⚛️ 🉑 ☢️ ☣️ 📴 📳 🈶 🈚 🈸 🈺 🈷️ ✴️ 🆚 💮 🉐 ㊙️ ㊗️ 🈴 🈵 🈹 🈲 🅰️ 🅱️ 🆎 🅾️ 🆑 🆘 ❌ ⭕ 🛑 ⛔ 📛 🚫 💯 💢 ♨️ 🚷 🚯 🚳 🚱 🔞 📵 🚭 ❗ ❕ ❓ ❔ ‼️ ⁉️ 🔱 ⚜️ 〽️ ⚠️ 🚸 🔰 ♻️ 🈯 💹 ❇️ ✳️ ✔️ ☑️ ✖️ ➕ ➖ ➗ ♾️ 💱 💲 ©️ ®️ ™️ #️⃣ *️⃣ 0️⃣ 1️⃣ 2️⃣ 3️⃣ 4️⃣ 5️⃣ 6️⃣ 7️⃣ 8️⃣ 9️⃣ 🔟 🔠 🔡 🔢 🔣 🔤 ⏩ ⏪ ⏫ ⏬ ◀️ ▶️ 🔼 🔽 ➡️ ⬅️ ⬆️ ⬇️ ↗️ ↘️ ↙️ ↖️ ↕️ ↔️ ↪️ ↩️ ⤴️ ⤵️ 🔄 🔃 🔀 🔁 🔂 🔙 🔚 🔛 🔜 🔝 ⏯️ ⏭️ ⏮️ ⏹️ ⏺️ ⏏️ 🎦 🔆 🔅 📶 🛜 ⚕️ 🚮 🟥 🟧 🟨 🟩 🟦 🟪 🟫 ⬛ ⬜ ◼️ ◻️ ▪︎ ▫︎ ◾ ◽ 🔶 🔷 🔸 🔹 🔺 🔻 💠 🔘 🔳 🔲 ♠️ ♥️ ♦️ ♣️ 🃏 🀄 🎴 🔈 🔇 📢 📣 🔔 🔕 🎵 🎶
🏳️ 🏴 🏴‍☠️ 🏁 🚩 🏳️‍🌈 🏳️‍⚧️ 🇺🇳 🇦🇨 🇦🇩 🇦🇪 🇦🇫 🇦🇬 🇦🇮 🇦🇱 🇦🇲 🇦🇴 🇦🇶 🇦🇷 🇦🇸 🇦🇹 🇦🇺 🇦🇼 🇦🇽 🇦🇿 🇧🇦 🇧🇧 🇧🇩 🇧🇪 🇧🇫 🇧🇬 🇧🇭 🇧🇮 🇧🇯 🇧🇱 🇧🇲 🇧🇳 🇧🇴 🇧🇶 🇧🇷 🇧🇸 🇧🇹 🇧🇻 🇧🇼 🇧🇾 🇧🇿 🇨🇦 🇨🇨 🇨🇩 🇨🇫 🇨🇬 🇨🇭 🇨🇮 🇨🇰 🇨🇱 🇨🇲 🇨🇳 🇨🇴 🇨🇵 🇨🇷 🇨🇺 🇨🇻 🇨🇼 🇨🇽 🇨🇾 🇨🇿 🇩🇪 🇩🇬 🇩🇯 🇩🇰 🇩🇲 🇩🇴 🇩🇿 🇪🇦 🇪🇨 🇪🇪 🇪🇬 🇪🇭 🇪🇷 🇪🇸 🇪🇹 🇪🇺 🇫🇮 🇫🇯 🇫🇰 🇫🇲 🇫🇴 🇫🇷 🇬🇦 🇬🇧 🇬🇩 🇬🇪 🇬🇫 🇬🇬 🇬🇭 🇬🇮 🇬🇱 🇬🇲 🇬🇳 🇬🇵 🇬🇶 🇬🇷 🇬🇸 🇬🇹 🇬🇺 🇬🇼 🇬🇾 🇭🇰 🇭🇲 🇭🇳 🇭🇷 🇭🇹 🇭🇺 🇮🇨 🇮🇩 🇮🇪 🇮🇱 🇮🇲 🇮🇳 🇮🇴 🇮🇶 🇮🇷 🇮🇸 🇮🇹 🇯🇪 🇯🇲 🇯🇴 🇯🇵 🇰🇪 🇰🇬 🇰🇭 🇰🇮 🇰🇲 🇰🇳 🇰🇵 🇰🇷 🇰🇼 🇰🇾 🇰🇿 🇱🇦 🇱🇧 🇱🇨 🇱🇮 🇱🇰 🇱🇷 🇱🇸 🇱🇹 🇱🇺 🇱🇻 🇱🇾 🇲🇦 🇲🇨 🇲🇩 🇲🇪 🇲🇫 🇲🇬 🇲🇭 🇲🇰 🇲🇱 🇲🇲 🇲🇳 🇲🇴 🇲🇵 🇲🇶 🇲🇷 🇲🇸 🇲🇹 🇲🇺 🇲🇻 🇲🇼 🇲🇽 🇲🇾 🇲🇿 🇳🇦 🇳🇨 🇳🇪 🇳🇫 🇳🇬 🇳🇮 🇳🇱 🇳🇴 🇳🇵 🇳🇷 🇳🇺 🇳🇿 🇴🇲 🇵🇦 🇵🇪 🇵🇫 🇵🇬 🇵🇭 🇵🇰 🇵🇱 🇵🇲 🇵🇳 🇵🇷 🇵🇸 🇵🇹 🇵🇼 🇵🇾 🇶🇦 🇷🇪 🇷🇴 🇷🇸 🇷🇺 🇷🇼 🇸🇦 🇸🇧 🇸🇨 🇸🇩 🇸🇪 🇸🇬 🇸🇭 🇸🇮 🇸🇯 🇸🇰 🇸🇱 🇸🇲 🇸🇳 🇸🇴 🇸🇷 🇸🇸 🇸🇹 🇸🇻 🇸🇽 🇸🇾 🇸🇿 🇹🇦 🇹🇨 🇹🇩 🇹🇫 🇹🇬 🇹🇭 🇹🇯 🇹🇰 🇹🇱 🇹🇲 🇹🇳 🇹🇴 🇹🇷 🇹🇹 🇹🇻 🇹🇼 🇹🇿 🇺🇦 🇺🇬 🇺🇲 🇺🇳 🇺🇸 🇺🇾 🇺🇿 🇻🇦 🇻🇨 🇻🇪 🇻🇬 🇻🇮 🇻🇳 🇻🇺 🇼🇫 🇼🇸 🇽🇰 🇾🇪 🇾🇹 🇿🇦 🇿🇲 🇿🇼
`.trim().split(/\s+/).filter(Boolean);

const ALL_EMOJIS = [...new Set(RAW_EMOJI_STRING)];
const NC_BANKS = {};
const NC_CHUNK = 12;
for (let i = 0, n = 1; i < ALL_EMOJIS.length; i += NC_CHUNK, n++) {
    NC_BANKS[`nc${n}`] = ALL_EMOJIS.slice(i, i + NC_CHUNK);
}
const NC_COUNT = Object.keys(NC_BANKS).length;

const F_SETS = {
    f1: ALL_EMOJIS.slice(0, 140),
    f2: ALL_EMOJIS.slice(140, 280),
    f3: ALL_EMOJIS.slice(280, 420),
    f4: ALL_EMOJIS.slice(420, 560),
    f5: ALL_EMOJIS.slice(560, 700),
    f6: ALL_EMOJIS.slice(700, 840),
    f7: ALL_EMOJIS.slice(840)
};

const pickEmoji = (custom) => custom || ALL_EMOJIS[Math.floor(Math.random() * ALL_EMOJIS.length)] || '⚡';

// ==================== FONT CONVERTER ====================
const fontStyles = {
    double: { A:'𝔸',B:'𝔹',C:'ℂ',D:'𝔻',E:'𝔼',F:'𝔽',G:'𝔾',H:'ℍ',I:'𝕀',J:'𝕁',K:'𝕂',L:'𝕃',M:'𝕄',N:'ℕ',O:'𝕆',P:'ℙ',Q:'ℚ',R:'ℝ',S:'𝕊',T:'𝕋',U:'𝕌',V:'𝕍',W:'𝕎',X:'𝕏',Y:'𝕐',Z:'ℤ',a:'𝕒',b:'𝕓',c:'𝕔',d:'𝕕',e:'𝕖',f:'𝕗',g:'𝕘',h:'𝕙',i:'𝕚',j:'𝕛',k:'𝕜',l:'𝕝',m:'𝕞',n:'𝕟',o:'𝕠',p:'𝕡',q:'𝕢',r:'𝕣',s:'𝕤',t:'𝕥',u:'𝕦',v:'𝕧',w:'𝕨',x:'𝕩',y:'𝕪',z:'𝕫' },
    mono:   { A:'𝙰',B:'𝙱',C:'𝙲',D:'𝙳',E:'𝙴',F:'𝙵',G:'𝙶',H:'𝙷',I:'𝙸',J:'𝙹',K:'𝙺',L:'𝙻',M:'𝙼',N:'𝙽',O:'𝙾',P:'𝙿',Q:'𝚀',R:'𝚁',S:'𝚂',T:'𝚃',U:'𝚄',V:'𝚅',W:'𝚆',X:'𝚇',Y:'𝚈',Z:'𝚉',a:'𝚊',b:'𝚋',c:'𝚌',d:'𝚍',e:'𝚎',f:'𝚏',g:'𝚐',h:'𝚑',i:'𝚒',j:'𝚓',k:'𝚔',l:'𝚕',m:'𝚖',n:'𝚗',o:'𝚘',p:'𝚙',q:'𝚚',r:'𝚛',s:'𝚜',t:'𝚝',u:'𝚞',v:'𝚟',w:'𝚠',x:'𝚡',y:'𝚢',z:'𝚣' },
    script: { A:'𝒜',B:'𝐵',C:'𝒞',D:'𝒟',E:'𝐸',F:'𝐹',G:'𝒢',H:'𝐻',I:'𝐼',J:'𝒥',K:'𝒦',L:'𝐿',M:'𝑀',N:'𝒩',O:'𝒪',P:'𝒫',Q:'𝒬',R:'𝑅',S:'𝒮',T:'𝒯',U:'𝒰',V:'𝒱',W:'𝒲',X:'𝒳',Y:'𝒴',Z:'𝒵',a:'𝒶',b:'𝒷',c:'𝒸',d:'𝒹',e:'𝑒',f:'𝒻',g:'ℊ',h:'𝒽',i:'𝒾',j:'𝒿',k:'𝓀',l:'𝓁',m:'𝓂',n:'𝓃',o:'𝑜',p:'𝓅',q:'𝓆',r:'𝓇',s:'𝓈',t:'𝓉',u:'𝓊',v:'𝓋',w:'𝓌',x:'𝓍',y:'𝓎',z:'𝓏' },
    square: { A:'Ａ',B:'Ｂ',C:'Ｃ',D:'Ｄ',E:'Ｅ',F:'Ｆ',G:'Ｇ',H:'Ｈ',I:'Ｉ',J:'Ｊ',K:'Ｋ',L:'Ｌ',M:'Ｍ',N:'Ｎ',O:'Ｏ',P:'Ｐ',Q:'Ｑ',R:'Ｒ',S:'Ｓ',T:'Ｔ',U:'Ｕ',V:'Ｖ',W:'Ｗ',X:'Ｘ',Y:'Ｙ',Z:'Ｚ',a:'ａ',b:'ｂ',c:'ｃ',d:'ｄ',e:'ｅ',f:'ｆ',g:'ｇ',h:'ｈ',i:'ｉ',j:'ｊ',k:'ｋ',l:'ｌ',m:'ｍ',n:'ｎ',o:'ｏ',p:'ｐ',q:'ｑ',r:'ｒ',s:'ｓ',t:'ｔ',u:'ｕ',v:'ｖ',w:'ｗ',x:'ｘ',y:'ｙ',z:'ｚ' }
};
const convertFont = (text, style) => {
    const map = fontStyles[style];
    if (!map) return text;
    return [...String(text)].map(ch => map[ch] || map[ch.toUpperCase()] || ch).join('');
};

// ==================== PROGRESS BAR + AUTO-DELETE ====================
async function runWithProgress(ctx, label, workFn) {
    const frames = ['▱▱▱▱▱', '▰▱▱▱▱', '▰▰▱▱▱', '▰▰▰▱▱', '▰▰▰▰▱', '▰▰▰▰▰'];
    const chatId = ctx.chat.id;
    let progMsg = null;
    try {
        progMsg = await ctx.telegram.sendMessage(chatId, `⏳ ${label}\n[${frames[0]}] 0%`);
    } catch (_) {}

    let step = 1;
    const timer = progMsg ? setInterval(() => {
        const i = Math.min(step++, frames.length - 1);
        const pct = Math.min(95, (i + 1) * 19);
        ctx.telegram.editMessageText(chatId, progMsg.message_id, undefined, `⏳ ${label}\n[${frames[i]}] ${pct}%`).catch(() => {});
    }, 220) : null;

    try {
        const res = await workFn();
        if (timer) clearInterval(timer);
        if (progMsg) await ctx.telegram.deleteMessage(chatId, progMsg.message_id).catch(() => {});
        return res;
    } catch (err) {
        if (timer) clearInterval(timer);
        if (progMsg) await ctx.telegram.deleteMessage(chatId, progMsg.message_id).catch(() => {});
        throw err;
    }
}

// ==================== FLEET & TASK ENGINE ====================
const fleet = new Map(); // token -> { bot, info }
const activeTasks = new Map(); // key -> { stop: () => void, chatId, type }
const msgHistory = new Map(); // chatId -> [message_id, ...]
const targetsByChat = new Map(); // chatId -> Set<userId>
const autoReplyByChat = new Map(); // chatId -> { text, targets: Set<userId> }
const replyAllByChat = new Map(); // chatId -> text
const swipeByChat = new Map(); // chatId -> text
const pendingSpamX = new Map(); // `${chatId}:${userId}` -> targetUserId
let isBotEnabled = true;

function trackMsg(chatId, messageId) {
    if (!chatId || !messageId) return;
    if (!msgHistory.has(chatId)) msgHistory.set(chatId, []);
    const arr = msgHistory.get(chatId);
    arr.push(messageId);
    if (arr.length > 2500) arr.splice(0, arr.length - 2500);
}

function stopTask(key) {
    const t = activeTasks.get(key);
    if (t) {
        t.stop();
        activeTasks.delete(key);
        delete persistedTasks[key];
        saveTasks();
    }
}

function stopChatTasks(chatId, prefix = '') {
    for (const key of [...activeTasks.keys()]) {
        if (key.startsWith(`${chatId}:${prefix}`)) stopTask(key);
    }
}

function startLoopTask(key, chatId, type, fn, delayMs = 80, persistPayload = null) {
    stopTask(key);
    let alive = true;
    activeTasks.set(key, { chatId, type, stop: () => { alive = false; } });
    if (persistPayload) {
        persistedTasks[key] = { type, payload: persistPayload };
        saveTasks();
    }
    (async () => {
        let i = 0;
        while (alive && isBotEnabled) {
            try { await fn(i++); } catch (e) {
                if (String(e?.message || '').includes('429')) await new Promise(r => setTimeout(r, 1200));
            }
            await new Promise(r => setTimeout(r, Math.max(25, delayMs)));
        }
    })();
}

function isOwner(userId) {
    return usersStore.owners.includes(Number(userId));
}
function isSub(chatId, userId) {
    return Array.isArray(usersStore.subs[chatId]) && usersStore.subs[chatId].includes(Number(userId));
}

// ==================== LEONX MASTER MENU ====================
function getMasterMenu() {
    const p = cfg.prefix;
    return [
        `🐧 ⚡ 𝐋EONX 𝐌𝐀𝐒𝐓𝐄𝐑 𝐌𝐄𝐍𝐔 ⚡ 🐧`,
        `┣━ 🎛️ Prefix: ${p}   🤖 Bots: ${fleet.size}/${Math.max(1, botsStore.tokens.length)}   ⚙️ Tasks: ${activeTasks.size}`,
        `┗━ 📡 Ping   👑 Owners: ${usersStore.owners.length}   🎨 NC: nc1..nc${NC_COUNT}`,
        `════════════════════════════════════`,
        ``,
        `👑 𝟎𝟏. 𝐀𝐂𝐂𝐄𝐒𝐒 & 𝐅𝐋𝐄𝐄𝐓`,
        `▫️ ${p}admin  ▫️ ${p}unadmin  ▫️ ${p}owner <id>  ▫️ ${p}sub  ▫️ ${p}unsub`,
        `▫️ ${p}addbot <token>  ▫️ ${p}bots  ▫️ ${p}pre <pfx>`,
        `▫️ ${p}on  ▫️ ${p}off  ▫️ global <cmd>`,
        ``,
        `📊 𝟎𝟐. 𝐌𝐎𝐍𝐈𝐓𝐎𝐑 & 𝐒𝐘𝐒𝐓𝐄𝐌`,
        `▫️ ${p}ping  ▫️ ${p}status  ▫️ ${p}sping  ▫️ ${p}sys`,
        `▫️ ${p}runtime  ▫️ ${p}restart`,
        ``,
        `🏷️ 𝟎𝟑. 𝐍𝐀𝐌𝐄 𝐀𝐑𝐒𝐄𝐍𝐀𝐋 & 𝐂𝐘𝐂𝐋𝐄𝐒`,
        `▫️ ${p}f1...f7 <txt>  ▫️ ${p}fstop  ▫️ ${p}allnc <txt>  ▫️ ${p}stopallnc`,
        `▫️ ${p}name <txt>  ▫️ ${p}stopname  ▫️ ${p}speed <f1-f7> <ms>`,
        `▫️ ${p}nc <txt>  ▫️ ${p}stopnc  ▫️ ${p}conemo <txt>  ▫️ ${p}ncemo <txt>`,
        `▫️ ${p}nc1...nc${NC_COUNT} <txt>  ▫️ ${p}unc  ▫️ ${p}tne <font> <nc#> <txt> <ms>  ▫️ ${p}untne`,
        ``,
        `💣 𝟎𝟒. 𝐒𝐏𝐀𝐌 & 𝐃𝐓𝐗`,
        `▫️ ${p}spam <txt|target> [ms]  ▫️ ${p}stopspam`,
        `▫️ ${p}spamfast [ms] <txt>  ▫️ ${p}stopspamfast`,
        `▫️ ${p}spamx @user  ▫️ ${p}stopspamx`,
        `▫️ ${p}dtx <txt> [ms]  ▫️ ${p}stopdtx`,
        `▫️ ${p}txt <txt> <ms>  ▫️ ${p}stoptxt`,
        ``,
        `🎯 𝟎𝟓. 𝐇𝐔𝐍𝐓, 𝐒𝐋𝐈𝐃𝐄 & 𝐀𝐔𝐓𝐎-𝐑𝐄𝐀𝐂𝐓`,
        `▫️ ${p}target @user  ▫️ ${p}stoptarget`,
        `▫️ ${p}slide <txt> <ms>  ▫️ ${p}s <txt> <ms>  ▫️ ${p}stopslide`,
        `▫️ ${p}replyall <txt>  ▫️ ${p}stopreplyall`,
        `▫️ ${p}autoreply <txt>  ▫️ ${p}swipe <txt>  ▫️ ${p}stopswipe`,
        `▫️ ${p}auto  ▫️ ${p}auto off`,
        ``,
        `🛡️ 𝟎𝟔. 𝐆𝐑𝐎𝐔𝐏, 𝐆𝐔𝐀𝐑𝐃 & 𝐏𝐎𝐋𝐋`,
        `▫️ ${p}fdesc  ▫️ ${p}stopfdesc  ▫️ ${p}desc  ▫️ ${p}stopdesc`,
        `▫️ ${p}gcpfp  ▫️ ${p}stoppfp  ▫️ ${p}tagall  ▫️ ${p}kickall  ▫️ ${p}leave`,
        `▫️ ${p}dm <id> <txt>  ▫️ ${p}poll  ▫️ ${p}mpoll  ▫️ ${p}pollatk  ▫️ ${p}stoppoll`,
        `▫️ ${p}lock  ▫️ ${p}unlock  ▫️ ${p}lockall  ▫️ ${p}unlockall`,
        `▫️ ${p}burn  ▫️ ${p}unburn  ▫️ ${p}ub  ▫️ ${p}private  ▫️ ${p}public`,
        `▫️ ${p}del  ▫️ ${p}delall  ▫️ ${p}pin`,
        ``,
        `🎬 𝟎𝟕. 𝐌𝐄𝐃𝐈𝐀 & 𝐊𝐈𝐋𝐋`,
        `▫️ ${p}tts  ▫️ ${p}ttsatk  ▫️ ${p}unttsatk`,
        `▫️ ${p}pic  ▫️ ${p}unpic  ▫️ ${p}stspm  ▫️ ${p}stopst`,
        `▫️ ${p}playsong`,
        `▫️ ${p}wipe  ▫️ ${p}killall  ▫️ ${p}globalstop`
    ].join('\n');
}

// ==================== COMMAND DISPATCHER ====================
async function executeCommand(ctx, cmd, args, rest) {
    const chatId = ctx.chat.id;
    const isGroup = ctx.chat.type === 'group' || ctx.chat.type === 'supergroup';
    const userId = ctx.from?.id;
    const p = cfg.prefix;
    const replyToId = ctx.message?.reply_to_message?.message_id;
    const replyToUser = ctx.message?.reply_to_message?.from;
    const mentionEntity = (ctx.message?.entities || []).find(e => e.type === 'mention' || e.type === 'text_mention');
    const mentionedUserId = mentionEntity?.user?.id || replyToUser?.id;

    // 01. ACCESS & FLEET
    if (cmd === 'admin') {
        if (!isOwner(userId)) { usersStore.owners.push(userId); saveUsers(); }
        return ctx.reply(`👑 Owner access active: \`${userId}\``, { parse_mode: 'Markdown' });
    }
    if (cmd === 'owner' || cmd === 'addowner') {
        const targetId = Number((args[0] || mentionedUserId || '').toString().replace(/\D/g, ''));
        if (!targetId) return ctx.reply(`❌ Usage: ${p}owner <user_id>`);
        if (!usersStore.owners.includes(targetId)) { usersStore.owners.push(targetId); saveUsers(); }
        const list = usersStore.owners.map(id => `\`${id}\``).join(', ');
        return ctx.reply(`✅ Owner saved: \`${targetId}\`\n📋 All Owners: ${list}`, { parse_mode: 'Markdown' });
    }
    if (cmd === 'unadmin') {
        usersStore.owners = usersStore.owners.filter(id => id !== userId);
        saveUsers();
        return ctx.reply('✅ Owner access removed.');
    }
    if (cmd === 'sub' && isGroup && mentionedUserId) {
        usersStore.subs[chatId] = usersStore.subs[chatId] || [];
        if (!usersStore.subs[chatId].includes(mentionedUserId)) { usersStore.subs[chatId].push(mentionedUserId); saveUsers(); }
        return ctx.reply(`✅ Sub-user added: ${mentionedUserId}`);
    }
    if (cmd === 'unsub' && isGroup && mentionedUserId) {
        usersStore.subs[chatId] = (usersStore.subs[chatId] || []).filter(id => id !== mentionedUserId);
        saveUsers();
        return ctx.reply(`✅ Sub-user removed: ${mentionedUserId}`);
    }
    if (cmd === 'pre' && args[0]) {
        cfg.prefix = args[0];
        saveCfg();
        return ctx.reply(`🎛️ Prefix updated: ${cfg.prefix}`);
    }
    if (cmd === 'on') {
        isBotEnabled = true;
        return ctx.reply('🟢 Bot ON.');
    }
    if (cmd === 'off') {
        isBotEnabled = false;
        return ctx.reply('🔴 Bot OFF.');
    }
    if (cmd === 'addbot' && args[0]) {
        const token = args[0].trim();
        const info = await runWithProgress(ctx, 'Token save & pair ho raha hai', async () => {
            if (!botsStore.tokens.includes(token)) { botsStore.tokens.push(token); saveBots(); }
            const child = await launchBot(token);
            return child.info;
        });
        return ctx.reply(`✅ Saved & Paired: @${info?.username || 'bot'} (${info?.first_name || 'Bot'})`);
    }
    if (cmd === 'bots') {
        const list = await runWithProgress(ctx, 'Paired bots usernames copy ho rahe hain', async () => {
            const lines = [];
            for (const [, entry] of fleet) {
                const me = entry.info || await entry.bot.telegram.getMe().catch(() => ({}));
                lines.push(`@${me.username || 'unknown'}`);
            }
            return lines;
        });
        return ctx.reply(list.length ? `🤖 Paired Bots (${list.length}):\n${list.join('\n')}` : '❌ Koi bot paired nahi hai.');
    }

    if (!isBotEnabled && cmd !== 'on') return;

    // MENU
    if (cmd === 'menu' || cmd === 'help' || cmd === 'allmenu') {
        const menu = await runWithProgress(ctx, 'Menu load ho raha hai', async () => getMasterMenu());
        return ctx.reply(menu);
    }

    // 02. MONITOR & SYSTEM
    if (cmd === 'ping' || cmd === 'sping') {
        const t0 = Date.now();
        const out = await runWithProgress(ctx, 'Ping check ho raha hai', async () => `📡 Pong: ${Date.now() - t0}ms`);
        return ctx.reply(out);
    }
    if (cmd === 'status' || cmd === 'sys') {
        const rss = (process.memoryUsage().rss / 1024 / 1024).toFixed(1);
        const free = (os.freemem() / 1024 / 1024).toFixed(1);
        const out = await runWithProgress(ctx, 'System specs fetch ho rahe hain', async () =>
            `📊 RAM: ${rss} MB | Free: ${free} MB | Bots: ${fleet.size} | Tasks: ${activeTasks.size} | NC: nc1..nc${NC_COUNT}`
        );
        return ctx.reply(out);
    }
    if (cmd === 'runtime') {
        const s = Math.floor(process.uptime());
        return ctx.reply(`⏱️ Runtime: ${Math.floor(s / 3600)}h ${Math.floor((s % 3600) / 60)}m ${s % 60}s`);
    }
    if (cmd === 'restart') {
        await ctx.reply('🔄 Restarting...');
        setTimeout(() => process.exit(0), 500);
        return;
    }

    // 03. NAME ARSENAL & CYCLES
    if (/^f[1-7]$/.test(cmd)) {
        const pool = F_SETS[cmd] || ALL_EMOJIS;
        const ms = timingMap[cmd] ?? 80;
        const txt = rest || 'LEONX';
        startLoopTask(`${chatId}:nc_f`, chatId, 'nc_f', (i) =>
            ctx.telegram.setChatTitle(chatId, `${txt} ${pool[i % pool.length]}`.slice(0, 128)), ms, { cmd, txt }
        );
        return ctx.reply(`⚡ ${cmd.toUpperCase()} NC started (${ms}ms).`);
    }
    if (cmd === 'speed' && /^f[1-7]$/.test((args[0] || '').toLowerCase()) && /^\d+$/.test(args[1] || '')) {
        timingMap[args[0].toLowerCase()] = Number(args[1]);
        saveTiming();
        return ctx.reply(`⏱️ ${args[0].toUpperCase()} speed set to ${args[1]}ms.`);
    }
    if (cmd === 'fstop') { stopChatTasks(chatId, 'nc_f'); return ctx.reply('🛑 F-NC stopped.'); }

    if (cmd === 'allnc') {
        const txt = rest || 'LEONX';
        startLoopTask(`${chatId}:allnc`, chatId, 'allnc', (i) =>
            ctx.telegram.setChatTitle(chatId, `${txt} ${ALL_EMOJIS[i % ALL_EMOJIS.length]}`.slice(0, 128)), 90, { txt }
        );
        return ctx.reply(`🐉 ALLNC started (${ALL_EMOJIS.length} emojis, nc1..nc${NC_COUNT}).`);
    }
    if (cmd === 'stopallnc') { stopChatTasks(chatId, 'allnc'); return ctx.reply('🛑 ALLNC stopped.'); }

    if (cmd === 'name') {
        const txt = rest || 'LEONX';
        startLoopTask(`${chatId}:name`, chatId, 'name', (i) =>
            ctx.telegram.setChatTitle(chatId, `${pickEmoji()} ${txt} ${ALL_EMOJIS[i % ALL_EMOJIS.length]}`.slice(0, 128)), 100, { txt }
        );
        return ctx.reply('🏷️ Name loop started.');
    }
    if (cmd === 'stopname') { stopChatTasks(chatId, 'name'); return ctx.reply('🛑 Name loop stopped.'); }

    if (cmd === 'nc' || cmd === 'conemo' || cmd === 'ncemo') {
        const txt = rest || 'LEONX';
        startLoopTask(`${chatId}:nc_cycle`, chatId, cmd, (i) =>
            ctx.telegram.setChatTitle(chatId, `${txt} ${ALL_EMOJIS[i % ALL_EMOJIS.length]}`.slice(0, 128)), 80, { cmd, txt }
        );
        return ctx.reply(`🌀 ${cmd.toUpperCase()} cycle started.`);
    }
    if (cmd === 'stopnc') { stopChatTasks(chatId, 'nc_cycle'); return ctx.reply('🛑 NC cycle stopped.'); }

    const ncNum = cmd.match(/^nc(\d+)$/);
    if (ncNum) {
        const bank = NC_BANKS[`nc${ncNum[1]}`];
        if (!bank) return ctx.reply(`❌ nc1 से nc${NC_COUNT} तक उपलब्ध है।`);
        const txt = rest || 'LEONX';
        startLoopTask(`${chatId}:nc_bank`, chatId, 'nc_bank', (i) =>
            ctx.telegram.setChatTitle(chatId, `${txt} ${bank[i % bank.length]}`.slice(0, 128)), 80, { nc: ncNum[1], txt }
        );
        return ctx.reply(`🔢 NC${ncNum[1]} started (${bank.length} emojis).`);
    }
    if (cmd === 'unc') { stopChatTasks(chatId, 'nc_bank'); return ctx.reply('🛑 NC bank stopped.'); }

    if (cmd === 'tne' && args.length >= 4) {
        const font = args[0].toLowerCase();
        const bank = NC_BANKS[(args[1] || '').toLowerCase()] || ALL_EMOJIS;
        const ms = Math.max(40, Number(args[args.length - 1]) || 90);
        const txt = args.slice(2, -1).join(' ') || 'LEONX';
        startLoopTask(`${chatId}:tne`, chatId, 'tne', (i) =>
            ctx.telegram.setChatTitle(chatId, `${convertFont(txt, font)} ${bank[i % bank.length]}`.slice(0, 128)), ms, { font, txt, ms }
        );
        return ctx.reply(`🎨 TNE started (${ms}ms).`);
    }
    if (cmd === 'untne') { stopChatTasks(chatId, 'tne'); return ctx.reply('🛑 TNE stopped.'); }

    // 04. SPAM & DTX
    if (cmd === 'spam') {
        const ms = /^\d+$/.test(args[args.length - 1] || '') ? Math.max(60, Number(args.pop())) : 100;
        const txt = args.join(' ') || 'LEONX';
        startLoopTask(`${chatId}:spam`, chatId, 'spam', () =>
            ctx.telegram.sendMessage(chatId, `${pickEmoji()} ${txt} ${pickEmoji()}`), ms
        );
        return ctx.reply(`💣 Spam started (${ms}ms).`);
    }
    if (cmd === 'stopspam') { stopChatTasks(chatId, 'spam'); return ctx.reply('🛑 Spam stopped.'); }

    if (cmd === 'spamfast') {
        const ms = /^\d+$/.test(args[0] || '') ? Math.max(45, Number(args.shift())) : 60;
        const txt = args.join(' ') || 'LEONX';
        startLoopTask(`${chatId}:spamfast`, chatId, 'spamfast', () =>
            ctx.telegram.sendMessage(chatId, `${pickEmoji()} ${txt}`), ms
        );
        return ctx.reply(`🚀 SpamFast started (${ms}ms).`);
    }
    if (cmd === 'stopspamfast') { stopChatTasks(chatId, 'spamfast'); return ctx.reply('🛑 SpamFast stopped.'); }

    if (cmd === 'spamx') {
        const target = mentionedUserId || replyToUser?.id;
        if (!target) return ctx.reply(`🎯 Reply या @mention करें: ${p}spamx @user`);
        pendingSpamX.set(`${chatId}:${userId}`, target);
        return ctx.reply(`💀 SPAMX target locked (${target}). अब अपना text भेजें।`);
    }
    if (cmd === 'stopspamx') { stopChatTasks(chatId, 'spamx'); return ctx.reply('🛑 SpamX stopped.'); }

    if (cmd === 'dtx') {
        const ms = /^\d+$/.test(args[args.length - 1] || '') ? Math.max(60, Number(args.pop())) : 120;
        const txt = args.join(' ') || 'DTX';
        startLoopTask(`${chatId}:dtx`, chatId, 'dtx', () => ctx.telegram.sendMessage(chatId, txt), ms);
        return ctx.reply(`💣 DTX started (${ms}ms).`);
    }
    if (cmd === 'stopdtx') { stopChatTasks(chatId, 'dtx'); return ctx.reply('🛑 DTX stopped.'); }

    if (cmd === 'txt' && args.length >= 2) {
        const ms = Math.max(60, Number(args.pop()) || 100);
        const txt = args.join(' ');
        startLoopTask(`${chatId}:txt`, chatId, 'txt', () => ctx.telegram.sendMessage(chatId, txt), ms);
        return ctx.reply(`⌨️ TXT started (${ms}ms).`);
    }
    if (cmd === 'stoptxt') { stopChatTasks(chatId, 'txt'); return ctx.reply('🛑 TXT stopped.'); }

    // 05. HUNT, SLIDE & AUTO-REACT
    if (cmd === 'target' && mentionedUserId) {
        if (!targetsByChat.has(chatId)) targetsByChat.set(chatId, new Set());
        targetsByChat.get(chatId).add(mentionedUserId);
        return ctx.reply(`🎯 Target locked: ${mentionedUserId}`);
    }
    if (cmd === 'stoptarget') { targetsByChat.delete(chatId); return ctx.reply('🛑 Target released.'); }

    if (cmd === 'slide' || cmd === 's') {
        if (!replyToId || args.length < 2) return ctx.reply(`↩️ Reply करें: ${p}${cmd} <txt> <ms>`);
        const ms = Math.max(50, Number(args.pop()) || 90);
        const txt = args.join(' ');
        startLoopTask(`${chatId}:slide`, chatId, 'slide', () =>
            ctx.telegram.sendMessage(chatId, `${pickEmoji()} ${txt}`, { reply_to_message_id: replyToId }), ms
        );
        return ctx.reply(`↩️ Slide started (${ms}ms).`);
    }
    if (cmd === 'stopslide') { stopChatTasks(chatId, 'slide'); return ctx.reply('🛑 Slide stopped.'); }

    if (cmd === 'replyall') {
        replyAllByChat.set(chatId, rest || '⚡');
        return ctx.reply('📥 ReplyAll active.');
    }
    if (cmd === 'stopreplyall') { replyAllByChat.delete(chatId); return ctx.reply('🛑 ReplyAll stopped.'); }

    if (cmd === 'autoreply') {
        const set = new Set(mentionedUserId ? [mentionedUserId] : []);
        autoReplyByChat.set(chatId, { text: rest || '⚡', targets: set });
        return ctx.reply('🤖 AutoReply active.');
    }
    if (cmd === 'swipe') { swipeByChat.set(chatId, rest || '👁️'); return ctx.reply('🔁 Swipe active.'); }
    if (cmd === 'stopswipe') { swipeByChat.delete(chatId); return ctx.reply('🛑 Swipe stopped.'); }

    if (cmd === 'auto') {
        if (args[0] === 'off') {
            cfg.autoReact = false;
            cfg.autoReactEmoji = null;
            saveCfg();
            return ctx.reply('🎭 Auto-React OFF.');
        }
        cfg.autoReact = true;
        cfg.autoReactEmoji = args[0] || null;
        saveCfg();
        return ctx.reply(`⭐ Auto-React ON (${cfg.autoReactEmoji || `Full ${ALL_EMOJIS.length} pool`}).`);
    }

    // 06. GROUP, GUARD & POLL
    if (cmd === 'fdesc' && rest) {
        startLoopTask(`${chatId}:fdesc`, chatId, 'fdesc', (i) =>
            ctx.telegram.setChatDescription(chatId, `${rest} ${ALL_EMOJIS[i % ALL_EMOJIS.length]}`.slice(0, 255)), 900
        );
        return ctx.reply('📝 FDESC started.');
    }
    if (cmd === 'stopfdesc') { stopChatTasks(chatId, 'fdesc'); return ctx.reply('🛑 FDESC stopped.'); }

    if (cmd === 'desc' && rest) {
        startLoopTask(`${chatId}:desc`, chatId, 'desc', () =>
            ctx.telegram.setChatDescription(chatId, `${pickEmoji()} ${rest}`.slice(0, 255)), 1200
        );
        return ctx.reply('📝 DESC loop started.');
    }
    if (cmd === 'stopdesc') { stopChatTasks(chatId, 'desc'); return ctx.reply('🛑 DESC stopped.'); }

    if (cmd === 'gcpfp') {
        const photos = ctx.message?.reply_to_message?.photo;
        if (!photos?.length) return ctx.reply(`🖼️ Photo पर reply करके ${p}gcpfp भेजें।`);
        const fileId = photos[photos.length - 1].file_id;
        const link = await ctx.telegram.getFileLink(fileId);
        startLoopTask(`${chatId}:gcpfp`, chatId, 'gcpfp', () => ctx.telegram.setChatPhoto(chatId, { url: link.href }), 3500);
        return ctx.reply('🖼️ GCPFP loop started.');
    }
    if (cmd === 'stoppfp') { stopChatTasks(chatId, 'gcpfp'); return ctx.reply('🛑 GCPFP stopped.'); }

    if (cmd === 'tagall' && isGroup) {
        const mentions = await runWithProgress(ctx, 'Members usernames copy ho rahe hain', async () => {
            const admins = await ctx.telegram.getChatAdministrators(chatId).catch(() => []);
            return admins.map(a => a.user.username ? `@${a.user.username}` : `[${a.user.first_name}](tg://user?id=${a.user.id})`);
        });
        return ctx.reply(`${rest ? `${rest}\n` : ''}${mentions.join(' ') || 'No members found'}`, { parse_mode: 'Markdown' });
    }
    if (cmd === 'kickall' && isGroup && mentionedUserId) {
        await ctx.telegram.banChatMember(chatId, mentionedUserId).catch(() => {});
        return ctx.reply('👢 User removed.');
    }
    if (cmd === 'leave' && isGroup) {
        await ctx.reply('👋 Leaving...');
        return ctx.telegram.leaveChat(chatId);
    }
    if (cmd === 'dm' && args.length >= 2) {
        const targetChat = args.shift();
        await ctx.telegram.sendMessage(targetChat, args.join(' '));
        return ctx.reply('✅ DM sent.');
    }
    if (cmd === 'poll' || cmd === 'mpoll') {
        const parts = rest.split('|').map(s => s.trim()).filter(Boolean);
        if (parts.length < 3) return ctx.reply(`Usage: ${p}${cmd} Q | A | B`);
        return ctx.replyWithPoll(parts[0], parts.slice(1), { allows_multiple_answers: cmd === 'mpoll' });
    }
    if (cmd === 'pollatk') {
        const parts = rest.split('|').map(s => s.trim()).filter(Boolean);
        const ms = Math.max(1200, Number(parts.pop()) || 2500);
        if (parts.length < 3) return ctx.reply(`Usage: ${p}pollatk Q | A | B | ms`);
        startLoopTask(`${chatId}:poll`, chatId, 'poll', () => ctx.telegram.sendPoll(chatId, parts[0], parts.slice(1)), ms);
        return ctx.reply('📊 PollAtk started.');
    }
    if (cmd === 'stoppoll') { stopChatTasks(chatId, 'poll'); return ctx.reply('🛑 Poll stopped.'); }

    if (cmd === 'lock' && mentionedUserId) {
        lockedUsers[chatId] = [...new Set([...(lockedUsers[chatId] || []), mentionedUserId])];
        saveLocks();
        return ctx.reply(`🔒 Locked: ${mentionedUserId}`);
    }
    if (cmd === 'unlock' && mentionedUserId) {
        lockedUsers[chatId] = (lockedUsers[chatId] || []).filter(id => id !== mentionedUserId);
        saveLocks();
        return ctx.reply(`🔓 Unlocked: ${mentionedUserId}`);
    }
    if (cmd === 'lockall') { lockedUsers[chatId] = ['*']; saveLocks(); return ctx.reply('🔒 LockAll ON.'); }
    if (cmd === 'unlockall') { delete lockedUsers[chatId]; saveLocks(); return ctx.reply('🔓 LockAll OFF.'); }

    if (cmd === 'burn' && mentionedUserId) {
        burnedUsers[chatId] = [...new Set([...(burnedUsers[chatId] || []), mentionedUserId])];
        saveBurned();
        return ctx.reply(`🔥 Burned: ${mentionedUserId}`);
    }
    if (cmd === 'unburn') { delete burnedUsers[chatId]; saveBurned(); return ctx.reply('🧊 Unburn ALL.'); }
    if (cmd === 'ub' && mentionedUserId) {
        burnedUsers[chatId] = (burnedUsers[chatId] || []).filter(id => id !== mentionedUserId);
        lockedUsers[chatId] = (lockedUsers[chatId] || []).filter(id => id !== mentionedUserId);
        saveBurned(); saveLocks();
        return ctx.reply(`✨ Cleared: ${mentionedUserId}`);
    }
    if (cmd === 'private') { privateChats.add(chatId); saveCfg(); return ctx.reply('🥷 Private ON.'); }
    if (cmd === 'public') { privateChats.delete(chatId); saveCfg(); return ctx.reply('🌐 Public ON.'); }

    if (cmd === 'del' && replyToId) {
        await ctx.telegram.deleteMessage(chatId, replyToId).catch(() => {});
        return;
    }
    if (cmd === 'delall') {
        const ids = msgHistory.get(chatId) || [];
        await runWithProgress(ctx, `${ids.length} messages delete ho rahe hain`, async () => {
            for (const id of ids.splice(0, 150)) {
                await ctx.telegram.deleteMessage(chatId, id).catch(() => {});
            }
        });
        return ctx.reply('🗑️ History cleaned.');
    }
    if (cmd === 'pin' && replyToId) {
        await ctx.telegram.pinChatMessage(chatId, replyToId, { disable_notification: true }).catch(() => {});
        return ctx.reply('📌 Pinned.');
    }

    // 07. MEDIA & KILL
    if (cmd === 'tts' && rest) {
        return ctx.reply(`🎙️ TTS: ${rest}`);
    }
    if (cmd === 'ttsatk' && args.length >= 2) {
        const ms = Math.max(1200, Number(args.pop()) || 2500);
        const txt = args.join(' ');
        startLoopTask(`${chatId}:tts`, chatId, 'tts', () => ctx.telegram.sendMessage(chatId, `🎙️ ${txt}`), ms);
        return ctx.reply('📢 TTSAtk started.');
    }
    if (cmd === 'unttsatk') { stopChatTasks(chatId, 'tts'); return ctx.reply('🛑 TTSAtk stopped.'); }

    if (cmd === 'pic') {
        const photos = ctx.message?.reply_to_message?.photo;
        if (!photos?.length) return ctx.reply(`📸 Photo पर reply करें: ${p}pic [ms]`);
        const fileId = photos[photos.length - 1].file_id;
        const ms = Math.max(600, Number(args[0]) || 1600);
        startLoopTask(`${chatId}:pic`, chatId, 'pic', () => ctx.telegram.sendPhoto(chatId, fileId), ms);
        return ctx.reply('🖼️ Pic loop started.');
    }
    if (cmd === 'unpic') { stopChatTasks(chatId, 'pic'); return ctx.reply('🛑 Pic loop stopped.'); }

    if (cmd === 'stspm') {
        const stickerId = ctx.message?.reply_to_message?.sticker?.file_id;
        if (!stickerId) return ctx.reply(`🎭 Sticker पर reply करें: ${p}stspm`);
        startLoopTask(`${chatId}:sticker`, chatId, 'sticker', () => ctx.telegram.sendSticker(chatId, stickerId), 1400);
        return ctx.reply('🎭 Sticker loop started.');
    }
    if (cmd === 'stopst') { stopChatTasks(chatId, 'sticker'); return ctx.reply('🛑 Sticker loop stopped.'); }

    if (cmd === 'playsong' && rest) {
        const filePath = await runWithProgress(ctx, `Song download ho raha hai: ${rest}`, async () => {
            const out = path.join(os.tmpdir(), `song_${Date.now()}.mp3`);
            execSync(`yt-dlp -x --audio-format mp3 -o "${out}" "ytsearch1:${rest.replace(/"/g, '')}"`, { stdio: 'ignore' });
            return out;
        });
        try {
            await ctx.replyWithVoice({ source: filePath });
        } finally {
            fs.unlink(filePath, () => {});
        }
        return;
    }

    if (cmd === 'wipe') {
        msgHistory.delete(chatId);
        targetsByChat.delete(chatId);
        autoReplyByChat.delete(chatId);
        replyAllByChat.delete(chatId);
        swipeByChat.delete(chatId);
        return ctx.reply('🧹 Chat memory wiped.');
    }
    if (cmd === 'killall') {
        stopChatTasks(chatId);
        return ctx.reply('☢️ Chat tasks killed.');
    }
    if (cmd === 'globalstop') {
        for (const k of [...activeTasks.keys()]) stopTask(k);
        return ctx.reply('🛑 Global stop complete.');
    }
}

// ==================== BOT HANDLERS & FLEET BOOT ====================
function attachBotHandlers(bot) {
    bot.on('message', async (ctx) => {
        const chatId = ctx.chat.id;
        const userId = ctx.from?.id;
        const msgId = ctx.message?.message_id;
        const text = (ctx.message?.text || ctx.message?.caption || '').trim();
        trackMsg(chatId, msgId);

        const locks = lockedUsers[chatId] || [];
        if ((locks.includes('*') || locks.includes(userId)) && !isOwner(userId)) {
            await ctx.telegram.deleteMessage(chatId, msgId).catch(() => {});
            return;
        }

        const burns = burnedUsers[chatId] || [];
        if (burns.includes(userId) && !ctx.from?.is_bot) {
            ctx.telegram.sendMessage(chatId, `🔥 Burn alert: ${userId}`).catch(() => {});
        }

        if (cfg.autoReact && msgId && !ctx.from?.is_bot) {
            ctx.telegram.setMessageReaction(chatId, msgId, [{ type: 'emoji', emoji: pickEmoji(cfg.autoReactEmoji) }]).catch(() => {});
        }

        const pendKey = `${chatId}:${userId}`;
        if (pendingSpamX.has(pendKey) && text && !text.startsWith(cfg.prefix)) {
            const targetId = pendingSpamX.get(pendKey);
            pendingSpamX.delete(pendKey);
            startLoopTask(`${chatId}:spamx`, chatId, 'spamx', () =>
                ctx.telegram.sendMessage(chatId, `${pickEmoji()} ${text} (target:${targetId})`), 140
            );
            return ctx.reply(`💀 SPAMX started on ${targetId}.`);
        }

        if (!ctx.from?.is_bot) {
            if (targetsByChat.get(chatId)?.has(userId)) {
                ctx.telegram.sendMessage(chatId, `${pickEmoji()} BOL JALDI`, { reply_to_message_id: msgId }).catch(() => {});
            }
            const ar = autoReplyByChat.get(chatId);
            if (ar && (ar.targets.size === 0 || ar.targets.has(userId))) {
                ctx.telegram.sendMessage(chatId, ar.text, { reply_to_message_id: msgId }).catch(() => {});
            }
            if (replyAllByChat.has(chatId)) {
                ctx.telegram.sendMessage(chatId, replyAllByChat.get(chatId), { reply_to_message_id: msgId }).catch(() => {});
            }
            if (swipeByChat.has(chatId)) {
                ctx.telegram.sendMessage(chatId, swipeByChat.get(chatId), { reply_to_message_id: msgId }).catch(() => {});
            }
        }

        if (ctx.chat.type === 'private' && /^global\s+/i.test(text)) {
            const body = text.replace(/^global\s+/i, '').trim();
            const clean = body.startsWith(cfg.prefix) ? body.slice(cfg.prefix.length).trim() : body;
            const [cmdRaw, ...args] = clean.split(/\s+/);
            if (cmdRaw) {
                await executeCommand(ctx, cmdRaw.toLowerCase(), args, clean.slice(cmdRaw.length).trim());
            }
            return;
        }

        const p = cfg.prefix;
        if (!text.startsWith(p)) return;

        const raw = text.slice(p.length).trim();
        const [cmdRaw, ...args] = raw.split(/\s+/);
        const cmd = (cmdRaw || '').toLowerCase();
        const rest = raw.slice(cmdRaw.length).trim();

        if (!cmd) return;
        if (privateChats.has(chatId) && !isOwner(userId) && !isSub(chatId, userId)) return;

        await executeCommand(ctx, cmd, args, rest);
    });
}

async function launchBot(token) {
    if (fleet.has(token)) return fleet.get(token);
    const bot = new Telegraf(token);
    attachBotHandlers(bot);
    const info = await bot.telegram.getMe();
    bot.launch({ dropPendingUpdates: true });
    const entry = { bot, info };
    fleet.set(token, entry);
    return entry;
}

async function boot() {
    saveBots();
    saveUsers();
    const tokens = [...new Set([BOOTSTRAP.primaryToken, ...(botsStore.tokens || [])].filter(Boolean))];
    if (!tokens.length) {
        console.error('❌ BOT_TOKEN missing.');
        process.exit(1);
    }
    for (const token of tokens) {
        await launchBot(token).catch(e => console.error('[BOOT-ERR]', e.message));
    }
    console.log(`⚡ LEONX Telegram Fleet online (${fleet.size} bot(s), ${ALL_EMOJIS.length} emojis, ${NC_COUNT} NC banks).`);
}

boot();

process.once('SIGINT', () => fleet.forEach(({ bot }) => bot.stop('SIGINT')));
process.once('SIGTERM', () => fleet.forEach(({ bot }) => bot.stop('SIGTERM')));
