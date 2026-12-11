import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from db.database import init_db
from config import BOT_TOKEN
from src.handlers import router

from db.user import update_user, delete_user

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


async def main():
    dp.include_router(router)    
    await dp.start_polling(bot)


if __name__ == "__main__":
    init_db()
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())