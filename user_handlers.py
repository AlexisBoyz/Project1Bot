from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from create_bot import ADMINS

user_router = Router()


# --- Машина состояний (FSM) для заявки ---
class Form(StatesGroup):
    name = State()  # Ожидание имени
    question = State()  # Ожидание вопроса


# --- Клавиатура (Inline) ---
def get_main_menu():
    kb = [
        [InlineKeyboardButton(text=" О нас", callback_data="about")],
        [InlineKeyboardButton(text=" Оставить заявку", callback_data="request")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


# --- Обработчик команды /start ---
@user_router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"Привет, <b>{message.from_user.first_name}</b>!\n"
        "Я бот-визитка. Выбери действие в меню ниже:",
        reply_markup=get_main_menu()
    )


# --- Обработчик кнопки "О нас" ---
@user_router.callback_query(F.data == "about")
async def process_about(callback: CallbackQuery):
    await callback.message.edit_text(
        "Он умеет работать с FSM и Inline-кнопками.",
        reply_markup=get_main_menu()  # Возвращаем меню
    )
    await callback.answer()  # Убираем часы на кнопке


# --- Обработчик кнопки "Оставить заявку" ---
@user_router.callback_query(F.data == "request")
async def start_request(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Form.name)  # Переводим бота в состояние ожидания имени
    await callback.message.edit_text("Как вас зовут?")
    await callback.answer()


# --- Ловим имя ---
@user_router.message(Form.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)  # Сохраняем имя в память
    await state.set_state(Form.question)  # Переключаем на ожидание вопроса
    await message.answer(f"Приятно познакомиться, {message.text}!\nНапишите ваш вопрос или суть заявки:")


# --- Ловим вопрос и отправляем админу ---
@user_router.message(Form.question)
async def process_question(message: Message, state: FSMContext):
    user_data = await state.get_data()  # Достаем сохраненное имя
    name = user_data.get('name')
    question = message.text

    # Формируем текст для админа
    admin_text = (
        f"<b>Новая заявка!</b>\n"
        f"Имя: {name}\n"
        f"ID пользователя: {message.from_user.id}\n"
        f"Вопрос: {question}"
    )

    # Отправляем всем админам из .env
    for admin_id in ADMINS:
        try:
            await message.bot.send_message(admin_id, admin_text)
        except Exception as e:
            print(f"Не удалось отправить сообщение админу {admin_id}: {e}")

    await message.answer("Спасибо! Ваша заявка отправлена. Мы скоро свяжемся с вами.")
    await state.clear()