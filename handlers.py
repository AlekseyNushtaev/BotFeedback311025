# handlers.py
from aiogram import Router, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile, CallbackQuery
from bot import bot
from config import ADMIN_IDS

router = Router()


class Form(StatesGroup):
    waiting_for_product = State()
    waiting_for_feedback = State()
    waiting_for_survey_habit = State()
    waiting_for_survey_budget = State()
    waiting_for_survey_reason = State()


# Функция для отправки приветственного сообщения с инлайн-кнопками
async def send_welcome(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛒 Предложить товар", callback_data="offer_product")],
            [InlineKeyboardButton(text="💬 Оставить отзыв", callback_data="leave_feedback")],
            [InlineKeyboardButton(text="📊 Пройти опрос", callback_data="start_survey")]
        ]
    )

    try:
        await message.answer_photo(
            photo=FSInputFile('start.jpg'),
            caption="🎉 Добро пожаловать! Выберите действие:",
            reply_markup=keyboard
        )
    except FileNotFoundError:
        await message.answer(
            "🎉 Добро пожаловать! Выберите действие:",
            reply_markup=keyboard
        )


@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await send_welcome(message)


@router.callback_query(F.data == "offer_product")
async def offer_product(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Form.waiting_for_product)
    await callback.message.answer("✏️ Напиши, какой товар ты хотел(а) бы видеть в микромаркете:")
    await callback.answer()


@router.message(Form.waiting_for_product)
async def process_product(message: Message, state: FSMContext):
    for admin_id in ADMIN_IDS:
        try:
            await bot.forward_message(admin_id, message.chat.id, message.message_id)
            await bot.send_message(admin_id, f"🛒 Пользователь {f'@{message.from_user.username}' if message.from_user.username else f'ID{message.from_user.id}'} предложил товар")
        except:
            pass
    await message.answer("✅ Спасибо за предложение! Мы рассмотрим ваш товар.")
    await state.clear()
    await send_welcome(message)


@router.callback_query(F.data == "leave_feedback")
async def leave_feedback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Form.waiting_for_feedback)
    await callback.message.answer("💌 Напишите ваш отзыв:")
    await callback.answer()


@router.message(Form.waiting_for_feedback)
async def process_feedback(message: Message, state: FSMContext):
    for admin_id in ADMIN_IDS:
        try:
            await bot.forward_message(admin_id, message.chat.id, message.message_id)
            await bot.send_message(admin_id, f"💬 Отзыв от пользователя {f'@{message.from_user.username}' if message.from_user.username else f'ID{message.from_user.id}'}")
        except:
            pass
    await message.answer("✅ Спасибо за ваш отзыв! Он очень важен для нас.")
    await state.clear()
    await send_welcome(message)


@router.callback_query(F.data == "start_survey")
async def start_survey(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Form.waiting_for_survey_habit)
    await callback.message.answer("🔄 Расскажите о своих привычках покупок:")
    await callback.answer()


@router.message(Form.waiting_for_survey_habit)
async def process_habit(message: Message, state: FSMContext):
    for admin_id in ADMIN_IDS:
        try:
            await bot.forward_message(admin_id, message.chat.id, message.message_id)
        except:
            pass
    await state.update_data(habit=message.text)
    await state.set_state(Form.waiting_for_survey_budget)
    await message.answer("💰 Какой у вас бюджет на покупки?")


@router.message(Form.waiting_for_survey_budget)
async def process_budget(message: Message, state: FSMContext):
    for admin_id in ADMIN_IDS:
        try:
            await bot.forward_message(admin_id, message.chat.id, message.message_id)
        except:
            pass
    await state.update_data(budget=message.text)
    await state.set_state(Form.waiting_for_survey_reason)
    await message.answer("🤔 Почему вы не покупаете?")


@router.message(Form.waiting_for_survey_reason)
async def process_reason(message: Message, state: FSMContext):
    for admin_id in ADMIN_IDS:
        try:
            await bot.forward_message(admin_id, message.chat.id, message.message_id)
        except:
            pass
    survey_data = await state.get_data()

    survey_text = (
        f"📊 Результаты опроса от пользователя {f'@{message.from_user.username}' if message.from_user.username else f'ID{message.from_user.id}'}:\n"
        f"1️⃣ Привычки: {survey_data['habit']}\n"
        f"2️⃣ Бюджет: {survey_data['budget']}\n"
        f"3️⃣ Причины: {message.text}"
    )

    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, survey_text)
        except:
            pass
    await message.answer("✅ Спасибо за прохождение опроса! Ваши ответы помогут нам стать лучше.")
    await state.clear()
    await send_welcome(message)


# Обработчик для возврата в главное меню
@router.callback_query(F.data == "main_menu")
async def main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await send_welcome(callback.message)
    await callback.answer()
