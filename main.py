import asyncio
import logging
import random
import json
from aiohttp import web
import aiosqlite
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import MenuButtonWebApp, WebAppInfo

BOT_TOKEN = "8219388601:AAEAM_B-v6WpMVSwxLGSXZy01yUCw3iEMpY"
WEB_APP_URL = "https://github.com/RobloxCenter/olympstockicsog/"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

WORDS = ["car", "tree", "ultimate", "boom", "sky", "blue", "fast", "jump", "star", "fire"]

def generate_phrase():
    return "-".join(random.choices(WORDS, k=4))

async def init_db():
    async with aiosqlite.connect("database.db") as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                tg_id INTEGER PRIMARY KEY,
                roblox_name TEXT,
                verify_phrase TEXT,
                is_verified INTEGER DEFAULT 0
            )
        ''')
        await db.commit()

@web.middleware
async def cors_middleware(request, handler):
    if request.method == 'OPTIONS':
        response = web.Response()
    else:
        response = await handler(request)
        
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'POST, GET, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response

async def handle_get_data(request):
    tg_id = request.query.get("tg_id")
    
    user_data = {"is_registered": False, "roblox_name": "", "verify_phrase": "", "is_verified": False}
    
    if tg_id:
        async with aiosqlite.connect("database.db") as db:
            async with db.execute("SELECT roblox_name, verify_phrase, is_verified FROM users WHERE tg_id = ?", (tg_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    user_data = {
                        "is_registered": True,
                        "roblox_name": row[0],
                        "verify_phrase": row[1],
                        "is_verified": bool(row[2])
                    }

    events = [
        {
            "id": "event_1",
            "title": "Бокс OG UFC Отбор",
            "pedestal_title": "🏆 Пьедестал Отбора",
            "twitch_channel": "m1ntolchik",
            "event_time": "2026-03-8T18:00:00",
            "is_qualification": True,
            "winners": {
                "gold": { "name": "👤 ...", "team": "🏳️ ..." },
                "silver": { "name": "👤 ...", "team": "🏳️ ..." },
                "bronze": { "name": "👤 ...", "team": "🏳️ ..." }
            }
        }
    ]
    
    return web.json_response({"user": user_data, "events": events})

async def handle_register(request):
    data = await request.json()
    tg_id = data.get("tg_id")
    roblox_name = data.get("roblox_name")
    
    if not tg_id or not roblox_name:
        return web.json_response({"success": False, "error": "Нет данных"})
        
    phrase = generate_phrase()
    
    async with aiosqlite.connect("database.db") as db:
        await db.execute('''
            INSERT OR REPLACE INTO users (tg_id, roblox_name, verify_phrase, is_verified) 
            VALUES (?, ?, ?, 0)
        ''', (tg_id, roblox_name, phrase))
        await db.commit()
        
    return web.json_response({"success": True, "phrase": phrase})

@dp.message(CommandStart())
async def start_handler(message: types.Message):
    await message.answer(
        "👋 Добро пожаловать в Stock OG Olympics! 🏆"
    )

async def start_bot():
    await bot.set_chat_menu_button(
        menu_button=MenuButtonWebApp(
            text="🎮 Открыть App", 
            web_app=WebAppInfo(url=WEB_APP_URL)
        )
    )
    await dp.start_polling(bot)

async def main():
    logging.basicConfig(level=logging.INFO)
    await init_db()
    
    app = web.Application(middlewares=[cors_middleware])
    app.router.add_get('/api/data', handle_get_data)
    app.router.add_post('/api/register', handle_register)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 8080)
    await site.start()
    
    print("8080")
    
    await start_bot()

if __name__ == "__main__":
    asyncio.run(main())
