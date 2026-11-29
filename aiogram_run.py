import asyncio
from create_bot import bot, dp
from handlers.user_handlers import user_router


async def main():
    # Подключаем роутер с нашими хендлерами
    dp.include_router(user_router)

    # Удаляем старые вебхуки и запускаем бота (polling)
    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен! Нажмите Ctrl+C для остановки.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот выключен.")