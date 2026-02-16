import asyncio
import random
from datetime import datetime, time
from telethon import TelegramClient, events
from config import api_id, api_hash

# ================= CONFIG =================

BOT_USERNAME = "fish_it_s1_bot"
FISH_CHAT = "@fishestxbot"
GROUP_TARGET = -5281340732

MANCING_DELAY = 2
MANCING_LOOP = 89
JUAL_INTERVAL = 190

KEYWORDS = ["secret", "mythic"]

FAVORITE_TRIGGERS = [
    "secret","dewa","dewi","naga","kraken","raja",
    "aurora","alien","hime","trisula poseidon"
]

# ==========================================

client = TelegramClient("userbot", api_id, api_hash)

command_queue = asyncio.PriorityQueue()

pause_bot1 = False
pause_bot2 = False

fail_count_bot2 = 0
last_response_time_bot2 = 0

# ================= FORWARD BOT2 =================

@client.on(events.NewMessage(from_users="fishestxbot"))
async def forward_good_fish(event):
    text = (event.raw_text or "").lower()
    if any(k in text for k in KEYWORDS):
        await client.forward_messages(GROUP_TARGET, event.message)

# ================= TRACK RESPONSE BOT2 =================

@client.on(events.NewMessage(from_users="fishestxbot"))
async def track_response(event):
    global last_response_time_bot2
    last_response_time_bot2 = datetime.now().timestamp()

# ================= AUTO CONFIRM SELL =================

@client.on(events.NewMessage(from_users="fishestxbot"))
async def auto_confirm_sell(event):
    text = (event.raw_text or "").lower()

    if "sell" not in text and "are you sure" not in text:
        return

    if not event.buttons:
        return

    for row in event.buttons:
        for btn in row:
            if btn.text and "confirm" in btn.text.lower():
                try:
                    await asyncio.sleep(2)
                    await btn.click()
                except Exception:
                    pass

# ================= BOT1 - AUTO JUAL =================

async def auto_jual_loop():
    global pause_bot1

    await asyncio.sleep(random.randint(30, 90))

    while True:
        if pause_bot1:
            await asyncio.sleep(5)
            continue

        await command_queue.put((1, "/jual 1 2 3 4 5 6 7 8 9"))
        print("🟡 queue /jual 1–9")
        await asyncio.sleep(JUAL_INTERVAL)

# ================= BOT1 - AUTO MANCING =================

async def auto_mancing_loop():
    global pause_bot1

    await asyncio.sleep(random.randint(20, 60))

    while True:
        if pause_bot1:
            await asyncio.sleep(5)
            continue

        await command_queue.put((0, "/mancing"))
        print("🎣 queue /mancing")
        await asyncio.sleep(MANCING_LOOP)

# ================= WORKER BOT1 =================

async def command_worker():
    global pause_bot1

    while True:
        priority, cmd = await command_queue.get()

        if pause_bot1:
            command_queue.task_done()
            continue

        try:
            await client.send_message(BOT_USERNAME, cmd)
            print(f"📤 terkirim: {cmd}")
        except Exception as e:
            print("❌ gagal kirim:", e)

        await asyncio.sleep(2)
        command_queue.task_done()

# ================= BOT2 - FISH ENGINE =================

async def fish_engine():
    global pause_bot2, fail_count_bot2, last_response_time_bot2

    await asyncio.sleep(15)

    while True:
        print("fish_engine tick")

        if pause_bot2:
            print("fish_engine paused")
            await asyncio.sleep(5)
            continue

        now = datetime.now().time()

        # NIGHT MODE 20:00 - 08:00
        if time(20, 0) <= now or now <= time(8, 0):
            cmd = "/autofish"
            delay = random.randint(182, 188)
            fail_limit = 2
        else:
            cmd = "/fish"
            delay = random.randint(6, 10)
            fail_limit = 3

        try:
            now_str = datetime.now().strftime("%H:%M:%S")
            print(f"{now_str} | SEND: {cmd} | delay: {delay}")
            await client.send_message(FISH_CHAT, cmd)
        except Exception as e:
            print("fish error:", e)
            await asyncio.sleep(10)
            continue

        await asyncio.sleep(8)

        # cek respon
        if last_response_time_bot2 != 0 and \
           datetime.now().timestamp() - last_response_time_bot2 > 15:
            fail_count_bot2 += 1
            print(f"⚠ no response ({fail_count_bot2})")
        else:
            fail_count_bot2 = 0

        if fail_count_bot2 >= fail_limit:
            pause_bot2 = True
            print("⛔ BOT2 PAUSE - no response")

        await asyncio.sleep(delay)

# ================= BOT2 - SELL ENGINE =================

async def sell_engine_bot2():
    await asyncio.sleep(random.randint(60, 120))

    while True:
        if pause_bot2:
            await asyncio.sleep(10)
            continue

        print("💰 SELL CYCLE BOT2 START")

        await client.send_message(FISH_CHAT, "/sell basic")
        await asyncio.sleep(600)

        await client.send_message(FISH_CHAT, "/sell good")
        await asyncio.sleep(600)

        await client.send_message(FISH_CHAT, "/sell rare")
        await asyncio.sleep(600)

        print("💤 WAIT 60 MINUTES")
        await asyncio.sleep(3600)

# ================= CAPTCHA BOT1 =================

@client.on(events.NewMessage)
async def detect_captcha(event):
    global pause_bot1
    text = (event.raw_text or "").lower()

    if "captcha" in text or "verifikasi" in text:
        pause_bot1 = True
        print("⛔ CAPTCHA BOT1 — PAUSE")

@client.on(events.NewMessage(pattern="/lanjut"))
async def lanjut_bot(event):
    global pause_bot1
    pause_bot1 = False
    await event.reply("▶️ BOT1 LANJUT")

# ================= CONTINUE BOT2 =================

@client.on(events.NewMessage(pattern="/continue"))
async def continue_bot2(event):
    global pause_bot2, fail_count_bot2
    pause_bot2 = False
    fail_count_bot2 = 0
    await event.reply("▶️ BOT2 LANJUT")

# ================= MAIN =================

async def main():
    print("✅ Userbot aktif...")

    asyncio.create_task(command_worker())
    asyncio.create_task(auto_jual_loop())
    asyncio.create_task(auto_mancing_loop())

    asyncio.create_task(fish_engine())
    asyncio.create_task(sell_engine_bot2())

    await client.run_until_disconnected()

# ==== HTTP SERVER UNTUK KOYEB ====
import threading
from http.server import SimpleHTTPRequestHandler
from socketserver import TCPServer

def start_http_server():
    PORT = 8000
    with TCPServer(("", PORT), SimpleHTTPRequestHandler) as httpd:
        httpd.serve_forever()

threading.Thread(target=start_http_server, daemon=True).start()
# ==================================

with client:
    client.loop.run_until_complete(main())
