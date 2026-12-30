import asyncio
import os
import time
from datetime import datetime, timezone, timedelta

# Python 3.12 / 3.14 loop setup
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

from pyrogram import Client, enums, filters, idle

# Indian Timezone (IST: UTC + 5:30)
IST = timezone(timedelta(hours=5, minutes=30))

# --- CREDENTIALS (RENDER ENVIRONMENT VARIABLES) ---
API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "").strip()
SESSION_STRING = (
    os.getenv("SESSION_STRING") or os.getenv("STRING_STRING") or os.getenv("STRING_SESSION") or ""
).strip().strip('"').strip("'").strip("`")

if not API_ID or not API_HASH:
    raise ValueError("❌ ERROR: 'API_ID' / 'API_HASH' environment variables missing hain!")

if not SESSION_STRING:
    raise ValueError("❌ ERROR: Render ke Environment Variables me 'SESSION_STRING' ya 'STRING_SESSION' missing hai!")

app = Client(
    "bday_instant_session",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=SESSION_STRING,
)

ACTIVE_BDAY_CHATS = set()
WAITING_FOR_REPLY = {}
VOICE_NOTE_MSG_ID = None  # Optional: Saved Messages se voice note message ID

# ================= BIRTHDAY DATA =================
INTRO_STEPS = [
    "Connecting to Bestie Server... 📡",
    "Collecting memories & inside jokes... 45% 🗂️",
    "Loading 25+ compliments just for you... 100% ✨",
    "Birthday Mode Activated! 👑🔥",
]

MINUTE_WISHES = [
    "10 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ɪɴ ᴀᴅᴠᴀɴᴄᴇ ᴛᴏ ᴛʜᴇ ᴘᴇʀsᴏɴ ᴡʜᴏ ᴍᴀᴋᴇs ᴇᴠᴇʀʏ ᴏʀᴅɪɴᴀʀʏ ᴅᴀʏ ʙʀɪɢʜᴛᴇʀ! ✨🌙\n`[▓░░░░░░░░░] 10%`",
    "9.5 ᴍɪɴ ʟᴇғᴛ — ʙɪʀᴛʜᴅᴀʏ ʟᴏᴀᴅɪɴɢ... ᴀɴᴅ ʏᴇs, ʏᴏᴜ'ʀᴇ ɢᴇᴛᴛɪɴɢ ᴀ ʟᴏᴛ ᴏғ sᴘᴀᴍ ᴛᴏɴɪɢʜᴛ! 😂📲",
    "9 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ ғᴀᴠᴏᴜʀɪᴛᴇ ɴᴏᴛɪғɪᴄᴀᴛɪᴏɴ ᴏɴ ᴛᴇʟᴇɢʀᴀᴍ. 🤍📩\n`[▓▓░░░░░░░░] 20%`",
    "8.5 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴍʏ ᴄᴜᴛᴇ ʙʜᴏᴏᴛɴɪ! ᴏɴʟɪɴᴇ ᴍɪʟᴋᴇ ʙʜɪ ᴅɪɴ ʙᴀɴᴀ ᴅᴇᴛɪ ʜᴀɪ. 😄👻",
    "8 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ sᴏᴍᴇᴏɴᴇ ɢᴇɴᴜɪɴᴇʟʏ ᴋɪɴᴅ, ᴄᴀʟᴍ, ᴀɴᴅ ᴇғғᴏʀᴛʟᴇssʟʏ sᴘᴇᴄɪᴀʟ. 🫶🌿\n`[▓▓▓░░░░░░░] 30%`",
    "7.5 ᴍɪɴ ʟᴇғᴛ — ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ʜᴀɴᴅʟɪɴɢ ᴀʟʟ ᴍʏ ʀᴀɴᴅᴏᴍ ɴᴏɴsᴇɴsᴇ ᴡɪᴛʜ sᴏ ᴍᴜᴄʜ ᴘᴀᴛɪᴇɴᴄᴇ. 🥹✨",
    "7 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ! ᴛᴀʟᴋɪɴɢ ᴛᴏ ʏᴏᴜ ɪs ʜᴏɴᴇsᴛʟʏ ᴛʜᴇ ᴇᴀsɪᴇsᴛ ᴘᴀʀᴛ ᴏғ ᴍʏ ᴅᴀʏ. 🥹💬\n`[▓▓▓▓░░░░░░] 40%`",
    "6.5 ᴍɪɴ ʟᴇғᴛ — ɪɴɴᴏᴄᴇɴᴛ ғᴀᴄᴇ, ᴛᴏᴛᴀʟ ᴛʀᴏᴜʙʟᴇᴍᴀᴋᴇʀ ʙʀᴀɪɴ — sᴏʀʀʏ, ʙʀᴀɪɴ ᴛᴏʜ ʜᴀɪ ʜɪ ɴᴀʜɪ, ɪ ᴋɴᴏᴡ ᴛʜᴇ ᴛʀᴜᴛʜ! 😂🤍",
    "6 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴛʜᴇ ɢɪʀʟ ᴡɪᴛʜ ᴛʜᴇ ʙᴇsᴛ ᴠɪʙᴇ ᴀɴᴅ ᴛʜᴇ ᴘʀᴇᴛᴛɪᴇsᴛ sᴍɪʟᴇ. 🌸🦋\n`[▓▓▓▓▓░░░░░] 50%`",
    "5.5 ᴍɪɴ ʟᴇғᴛ — ʜᴀʟғᴡᴀʏ ᴛʜᴇʀᴇ! sᴍɪʟᴇ ᴀ ʟɪᴛᴛʟᴇ, ɪᴛ's ᴀʟᴍᴏsᴛ ʏᴏᴜʀ ᴅᴀʏ. 😊🎉",
    "5 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴄʜᴜᴅᴀɪʟ😂🤍. sᴏ ɢʟᴀᴅ ᴡᴇ ᴍᴇᴛ ᴏɴʟɪɴᴇ! 🫂✨\n`[▓▓▓▓▓▓░░░░] 60%`",
    "4.5 ᴍɪɴ ʟᴇғᴛ — ᴡᴏʀʟᴅ's sᴛʀᴇss ᴏɴ ᴏɴᴇ sɪᴅᴇ, ᴀɴᴅ ʟᴀᴜɢʜɪɴɢ ᴡɪᴛʜ ʏᴏᴜ ᴏɴ ᴛʜᴇ ᴏᴛʜᴇʀ. 😄💫",
    "4 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘɢʟ 'ᴘʏᴀʀ sᴇ'. ɴᴇᴠᴇʀ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴡᴀʏ ʏᴏᴜ ᴄᴀʀᴇ ᴀʙᴏᴜᴛ ᴘᴇᴏᴘʟᴇ. 👑💖\n`[▓▓▓▓▓▓▓░░░] 70%`",
    "3.5 ᴍɪɴ ʟᴇғᴛ — ᴍᴀʏ ᴛʜɪs ʏᴇᴀʀ ʙᴇ ʏᴏᴜʀ ʜᴀᴘᴘɪᴇsᴛ, ᴄᴀʟᴍᴇsᴛ, ᴀɴᴅ ʙᴇsᴛ ᴏɴᴇ ʏᴇᴛ. 🌈🤍",
    "3 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ! ʏᴏᴜ ᴅᴇsᴇʀᴠᴇ ᴇᴠᴇʀʏ ʙɪᴛ ᴏғ ᴘᴇᴀᴄᴇ ᴀɴᴅ ʜᴀᴘᴘɪɴᴇss ᴄᴏᴍɪɴɢ ʏᴏᴜʀ ᴡᴀʏ. 🕊️💫\n`[▓▓▓▓▓▓▓▓░░] 80%`",
    "2.5 ᴍɪɴ ʟᴇғᴛ — ɴᴏ ᴍᴀᴛᴛᴇʀ ʜᴏᴡ ᴍᴜᴄʜ ɪ ᴛᴇᴀsᴇ ʏᴏᴜ, ʏᴏᴜ ᴋɴᴏᴡ ʏᴏᴜ'ʀᴇ sᴜᴘᴇʀ ᴘʀᴇᴄɪᴏᴜs. 🫶😊",
    "2 ᴍɪɴ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ sᴏᴍᴇᴏɴᴇ ᴛʀᴜʟʏ ʀᴀʀᴇ. ʀᴇᴀʟʟʏ ʟᴜᴄᴋʏ ᴛᴏ ʜᴀᴠᴇ ʏᴏᴜ ᴀs ᴍʏ ʙᴇsᴛɪᴇ. 💎🤍\n`[▓▓▓▓▓▓▓▓▓░] 90%`",
    "1.5 ᴍɪɴ ʟᴇғᴛ — ɢᴇᴛ ʀᴇᴀᴅʏ ᴘɢʟ ʙʜᴏᴏᴛɴɪ... ғɪɴᴀʟ sᴛʀᴇᴛᴄʜ! ⏳🔥",
]

FAST_WISHES = [
    "85 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ ғᴀᴠᴏᴜʀɪᴛᴇ ᴘɢʟ! 😊✨",
    "80 sᴇᴄ ʟᴇғᴛ — ʏᴏᴜ'ʀᴇ ʟɪᴛᴇʀᴀʟʟʏ ɢᴏᴏᴅ ᴠɪʙᴇs ɪɴ ʜᴜᴍᴀɴ ғᴏʀᴍ! 🌸💫",
    "75 sᴇᴄ ʟᴇғᴛ — ᴛʜᴀɴᴋs ғᴏʀ ʙᴇɪɴɢ ᴍʏ ᴘᴀʀᴛɴᴇʀ-ɪɴ-ᴄʜᴀᴏs! 😂🤍",
    "70 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴅʀᴀᴍᴀ ǫᴜᴇᴇɴ! 👑😄",
    "65 sᴇᴄ ʟᴇғᴛ — ᴋᴇᴇᴘ ᴛʜᴀᴛ sᴍɪʟᴇ ᴏɴ, ɪᴛ sᴜɪᴛs ʏᴏᴜ ᴛʜᴇ ᴍᴏsᴛ! 🌷✨",
    "1 ᴍɪɴ ʟᴇғᴛ — ᴀʟᴍᴏsᴛ ᴛɪᴍᴇ! ʏᴏᴜʀ sᴘᴇᴄɪᴀʟ ᴅᴀʏ ɪs ᴀʙᴏᴜᴛ ᴛᴏ ʙᴇɢɪɴ... ⏳🔥",
    "55 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ ғᴀᴠᴏᴜʀɪᴛᴇ ʜᴜᴍᴀɴ! 🫶✨",
    "50 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘʀɪɴᴄᴇss! 👑🌷",
    "45 sᴇᴄ ʟᴇғᴛ — ʏᴏᴜ ʜᴀᴠᴇ ᴛʜᴇ ᴘʀᴇᴛᴛɪᴇsᴛ ʜᴇᴀʀᴛ, ɢᴇɴᴜɪɴᴇʟʏ! 💖🦋",
    "40 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴍʏ sᴀғᴇsᴛ sᴘᴀᴄᴇ! 🧸🤍",
    "35 sᴇᴄ ʟᴇғᴛ — ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ᴀʟᴡᴀʏs ʙᴇɪɴɢ sᴏ ʀᴇᴀʟ ᴡɪᴛʜ ᴍᴇ! 🌟💬",
    "30 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ! sᴛᴀʏ ᴛʜɪs ᴍᴀɢɪᴄᴀʟ ᴀʟᴡᴀʏs. 🪄✨",
    "25 sᴇᴄ ʟᴇғᴛ — ɴᴏ ᴏɴᴇ ᴍᴀᴛᴄʜᴇs ʏᴏᴜʀ ᴠɪʙᴇ, sᴇʀɪᴏᴜsʟʏ! 💎👑",
    "20 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴏ ᴛʜᴇ sᴡᴇᴇᴛᴇsᴛ sᴏᴜʟ! 🎀💫",
    "15 sᴇᴄ ʟᴇғᴛ — ɢᴇᴛ ʀᴇᴀᴅʏ... ᴛʜᴇ ʙᴇsᴛ ᴅᴀʏ sᴛᴀʀᴛs ɪɴ sᴇᴄᴏɴᴅs! ⏳🎉",
]

FINAL_COUNTDOWN = [
    "10 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ғᴀᴠᴏᴜʀɪᴛᴇ ᴘᴇʀsᴏɴ! 🫶✨",
    "9 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘʀᴇᴛᴛʏ sᴏᴜʟ! 🌸💫",
    "8 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴍʏ ʙᴇsᴛɪᴇ! 🫂🤍",
    "7 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, sᴛᴀʏ ʜᴀᴘᴘʏ ᴀʟᴡᴀʏs! 😊🌈",
    "6 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ʏᴏᴜ'ʀᴇ ᴛʀᴜʟʏ sᴘᴇᴄɪᴀʟ! 💎✨",
    "5 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴘʀɪɴᴄᴇss! 👑💗",
    "4 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, ᴋᴇᴇᴘ sʜɪɴɪɴɢ! 🌟🦋",
    "3 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ, sᴏ ɢʀᴀᴛᴇғᴜʟ ғᴏʀ ʏᴏᴜ! 🥹🤍",
    "2 sᴇᴄ ʟᴇғᴛ — ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ... ⏳💓",
    "1 sᴇᴄ ʟᴇғᴛ — ʜᴇʀᴇ ᴡᴇ ɢᴏ! 🎉✨",
]

FINAL_MESSAGE = (
    "ʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴘʀɪɴᴄᴇss 👑🎂\n"
    "`[▓▓▓▓▓▓▓▓▓▓] 100% — ᴜɴʟᴏᴄᴋᴇᴅ! 🎉`\n\n"
    "ᴡᴇ ᴍᴇᴛ ᴏɴʟɪɴᴇ, ᴀɴᴅ sᴏᴍᴇʜᴏᴡ ʏᴏᴜ ʙᴇᴄᴀᴍᴇ ᴏɴᴇ ᴏғ ᴛʜᴇ ʙᴇsᴛ ᴀɴᴅ ᴍᴏsᴛ sᴘᴇᴄɪᴀʟ ᴘᴇᴏᴘʟᴇ ɪɴ ᴍʏ ʟɪғᴇ. "
    "ᴛʜᴀɴᴋ ʏᴏᴜ ғᴏʀ ᴀʟʟ ᴛʜᴇ ʟᴀᴜɢʜs, ᴛʜᴇ ʟᴀᴛᴇ ᴛᴀʟᴋs, ᴀɴᴅ ᴊᴜsᴛ ʙᴇɪɴɢ ʏᴏᴜʀ ɢᴇɴᴜɪɴᴇ sᴇʟғ. 🫂💫\n\n"
    "ɪ ʜᴏᴘᴇ ᴛʜɪs ɴᴇᴡ ʏᴇᴀʀ ʙʀɪɴɢs ʏᴏᴜ ᴇɴᴅʟᴇss ᴘᴇᴀᴄᴇ, ɢᴏᴏᴅ ʜᴇᴀʟᴛʜ, ᴀɴᴅ ᴇᴠᴇʀʏᴛʜɪɴɢ ʏᴏᴜʀ ʜᴇᴀʀᴛ ǫᴜɪᴇᴛʟʏ ᴡɪsʜᴇs ғᴏʀ. "
    "ᴀʟᴡᴀʏs sᴛᴀʏ ʜᴀᴘᴘʏ — ʏᴏᴜ ᴅᴇsᴇʀᴠᴇ ᴛʜᴇ ᴠᴇʀʏ ʙᴇsᴛ! 🤍🌸"
)

SPOILER_MESSAGE = (
    "|| ᴏɴᴇ ᴘʀᴏᴍɪsᴇ ғᴏʀ ᴛʜɪs ʏᴇᴀʀ: ɴᴏ ᴍᴀᴛᴛᴇʀ ʜᴏᴡ ʙᴜsʏ ʟɪғᴇ ɢᴇᴛs, ɪ'ᴍ ᴀʟᴡᴀʏs ᴊᴜsᴛ ᴏɴᴇ ᴍᴇssᴀɢᴇ ᴀᴡᴀʏ. "
    "ᴛʀᴇᴀᴛ ᴘᴇɴᴅɪɴɢ ʜᴀɪ ʏᴀᴀᴅ ʀᴀᴋʜɴᴀ! 🍕✨ ||"
)

SCAN_STEPS = [
    "`[▓░░░░] 20%` sᴄᴀɴɴɪɴɢ ᴛᴀɴᴜ...",
    "`[▓▓░░░] 45%` ᴄʜᴇᴄᴋɪɴɢ ᴅɪᴍᴀᴀɢ... `ɴᴏᴛ ғᴏᴜɴᴅ` 😂",
    "`[▓▓▓░░] 70%` ᴅʀᴀᴍᴀ ʟᴇᴠᴇʟ... `99%` 🔥",
    "`[▓▓▓▓░] 90%` ᴠɪʙᴇ & ғʀɪᴇɴᴅsʜɪᴘ... `ᴛᴏᴘ ᴛɪᴇʀ` ✨",
    "`[▓▓▓▓▓] 100%` ʀᴇsᴜʟᴛ: `ᴄᴇʀᴛɪғɪᴇᴅ ᴄʜᴜᴅᴀɪʟ 🏅`\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴀɴᴜ!",
]

JHOOTH_STEPS = [
    "ᴛᴜ ʙᴀʜᴜᴛ ᴍᴀᴛᴜʀᴇ, sᴇʀɪᴏᴜs ᴀᴜʀ sᴀᴍᴀᴊʜᴅᴀᴀʀ ʜᴀɪ...",
    "ᴛᴜ ʙᴀʜᴜᴛ ᴍᴀᴛᴜʀᴇ, sᴇʀɪᴏᴜs ᴀᴜʀ...",
    "ᴛᴜ ʙᴀʜᴜᴛ ᴍᴀᴛᴜʀᴇ...",
    "...sᴏʀʀʏ, ᴊʜᴏᴏᴛ ɴᴀʜɪ ʙᴏʟ ᴘᴀʏᴀ 😂",
    "...sᴏʀʀʏ, ᴊʜᴏᴏᴛ ɴᴀʜɪ ʙᴏʟ ᴘᴀʏᴀ 😂\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴄʜᴜᴅᴀɪʟ! 👑",
]

FIREWORK_STEPS = [
    "🌌 🌌 🌌 🌌 🌌\n🌌 🌌 🚀 🌌 🌌",
    "🌌 🌌 🚀 🌌 🌌\n🌌 🌌 ✨ 🌌 🌌",
    "✨ 🎆 💥 🎆 ✨\n🌌 ✨ 🎂 ✨ 🌌",
    "🎉 ✨ 🎆 ✨ 🎉\n✨ 🎂 👑 🎂 ✨\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴛᴀɴᴜ!",
    "🎆 🎉 ✨ 🎉 🎆\nʜᴀᴘᴘʏ ʙɪʀᴛʜᴅᴀʏ ᴄʜᴜᴅᴀɪʟ 👑🎂",
]


async def send_bonus_finale(client, chat_id: int):
    # 1. Live Chudail Scanner (3 sec slow edits)
    scan_msg = await client.send_message(
        chat_id, SCAN_STEPS[0], parse_mode=enums.ParseMode.MARKDOWN
    )
    for step in SCAN_STEPS[1:]:
        await asyncio.sleep(3)
        try:
            await scan_msg.edit_text(step, parse_mode=enums.ParseMode.MARKDOWN)
        except Exception:
            pass

    # 2. Backspace / Jhooth Animation (3 sec slow edits)
    await asyncio.sleep(3)
    jhooth_msg = await client.send_message(chat_id, JHOOTH_STEPS[0])
    for frame in JHOOTH_STEPS[1:]:
        await asyncio.sleep(3)
        try:
            await jhooth_msg.edit_text(frame)
        except Exception:
            pass

    # 3. Fun Birthday Poll (safe try/except — fail ho to aage na ruke)
    await asyncio.sleep(3)
    try:
        await client.send_poll(
            chat_id,
            question="ʙɪʀᴛʜᴅᴀʏ ᴘᴀʀᴛʏ ᴋᴀʙ ᴍɪʟ ʀᴀʜɪ ʜᴀɪ? 🎂",
            options=["ᴋᴀʟ ᴘᴀᴋᴋᴀ 🍕", "ɪs ᴡᴇᴇᴋᴇɴᴅ 🎉", "ᴍᴀɪɴ ᴋᴀɴᴊᴏᴏs ʜᴏᴏɴ 😂"],
            is_anonymous=False,
        )
    except Exception as e:
        print(f"⚠️ Poll failed in chat {chat_id}: {e}")

    # 4. Interactive Password / Reply-Trigger
    await asyncio.sleep(3)
    event = asyncio.Event()
    WAITING_FOR_REPLY[chat_id] = event
    await client.send_message(
        chat_id,
        "ʟᴀsᴛ sᴜʀᴘʀɪsᴇ ᴜɴʟᴏᴄᴋ ᴋᴀʀɴᴇ ᴋᴇ ʟɪʏᴇ ᴇᴋ sɪᴍᴘʟᴇ sᴀᴡᴀᴀʟ:\n"
        "ᴋʏᴀ ᴛᴜ ᴄʜᴜᴅᴀɪʟ ʜᴀɪ? (ʀᴇᴘʟʏ ᴍᴇɪɴ 'ʜᴀᴀɴ' ʏᴀ 'ɴᴀʜɪ' ʟɪᴋʜ)",
    )
    try:
        await asyncio.wait_for(event.wait(), timeout=300)
    except asyncio.TimeoutError:
        WAITING_FOR_REPLY.pop(chat_id, None)

    # 5. Mini Emoji Fireworks / Cake Animation (2.5 sec slow edits)
    await asyncio.sleep(2)
    fw_msg = await client.send_message(chat_id, FIREWORK_STEPS[0])
    for frame in FIREWORK_STEPS[1:]:
        await asyncio.sleep(2.5)
        try:
            await fw_msg.edit_text(frame)
        except Exception:
            pass


# ================= INSTANT .bday COMMAND =================
@app.on_message(filters.me & filters.regex(r"^\.bday$"), group=0)
async def birthday_instant(client, message):
    chat_id = message.chat.id
    await message.delete()

    if chat_id in ACTIVE_BDAY_CHATS:
        print(f"⚠️ .bday already running in {chat_id}, ignoring duplicate.")
        return

    ACTIVE_BDAY_CHATS.add(chat_id)
    try:
        # Phase 0: Intro
        intro_msg = None
        for text in INTRO_STEPS:
            if intro_msg is None:
                intro_msg = await client.send_message(chat_id, text)
            else:
                try:
                    await intro_msg.edit_text(text)
                except Exception:
                    pass
            await asyncio.sleep(3)

        # Phase 1: Minute Wishes
        for text in MINUTE_WISHES:
            await client.send_message(chat_id, text, parse_mode=enums.ParseMode.MARKDOWN)
            await asyncio.sleep(1.5)

        # Phase 2: Fast Wishes
        for text in FAST_WISHES:
            await client.send_message(chat_id, text)
            await asyncio.sleep(1)

        # Phase 3: 10s -> 1s (alag-alag messages)
        for text in FINAL_COUNTDOWN:
            await client.send_message(chat_id, text)
            await asyncio.sleep(0.8)

        # Phase 4: Finale + Pin + Reaction + Spoiler
        final_msg = await client.send_message(
            chat_id, FINAL_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
        )
        try:
            await client.pin_chat_message(chat_id, final_msg.id, disable_notification=True)
        except Exception:
            pass
        try:
            await client.send_reaction(chat_id, final_msg.id, "🎉")
        except Exception:
            pass

        await asyncio.sleep(3)
        await client.send_message(
            chat_id, SPOILER_MESSAGE, parse_mode=enums.ParseMode.MARKDOWN
        )

        if VOICE_NOTE_MSG_ID:
            await asyncio.sleep(2)
            vn = await client.get_messages("me", VOICE_NOTE_MSG_ID)
            if vn and vn.voice:
                await client.send_voice(chat_id, vn.voice.file_id)

        # Phase 5: Scanner + Jhooth + Safe Poll + Password + Fireworks
        await asyncio.sleep(3)
        await send_bonus_finale(client, chat_id)
    finally:
        ACTIVE_BDAY_CHATS.discard(chat_id)
        WAITING_FOR_REPLY.pop(chat_id, None)


# ================= PASSWORD REPLY-TRIGGER =================
@app.on_message(filters.private & filters.text & ~filters.regex(r"^\."), group=1)
async def handle_password_reply(client, message):
    chat_id = message.chat.id
    if chat_id not in WAITING_FOR_REPLY:
        return

    txt = message.text.strip().lower()
    if txt in ("haan", "ha", "haa", "yes", "y", "hn"):
        event = WAITING_FOR_REPLY.pop(chat_id)
        await message.reply_text("✅ ᴀᴄᴄᴇss ɢʀᴀɴᴛᴇᴅ! ᴄᴏɴғᴇssɪᴏɴ sᴀᴠᴇᴅ ғᴏʀᴇᴠᴇʀ 😂")
        event.set()
    elif txt in ("nahi", "no", "na", "nope", "n", "nhi"):
        await message.reply_text("ᴊʜᴏᴏᴛ ʙᴏʟɴᴀ ʙᴀɴᴅ ᴋᴀʀ 😒 sᴀᴄʜ ʟɪᴋʜ, ᴛᴀʙʜɪ ᴜɴʟᴏᴄᴋ ʜᴏɢᴀ!")


# ================= DUMMY WEB SERVER (RENDER) =================
async def start_web_server():
    port = int(os.getenv("PORT", "8080"))

    async def handle_request(reader, writer):
        try:
            await reader.read(1024)
            response = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 10\r\n\r\nBot Online"
            writer.write(response)
            await writer.drain()
        except Exception:
            pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass

    server = await asyncio.start_server(handle_request, "0.0.0.0", port)
    print(f"Web server active on port {port}")
    async with server:
        await server.serve_forever()


async def main():
    asyncio.create_task(start_web_server())
    await app.start()
    me = await app.get_me()
    print(f"✅ Birthday Userbot started as {me.first_name} (@{me.username})")
    await idle()
    await app.stop()


if __name__ == "__main__":
    loop.run_until_complete(main())
