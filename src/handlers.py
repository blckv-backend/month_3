import logging

from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from src.keyboards import lang_buttons, inline_buttons, docs_buttons, play_again_buttons
from db.user import create_user, update_user, delete_user, get_user
from src.questions import QUESTIONS
router = Router()


class Quiz(StatesGroup):
    waiting_answer = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user = create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.full_name
    )
    await state.clear()
    await message.answer(
        f"Привет, {message.from_user.full_name}!\nЯ твой бот.Вот такой вот ответ от БД {user}",
        reply_markup=lang_buttons
    )
    logging.info(f"команду /start вызвал пользователь {message.from_user.full_name}")

@router.message(Command("update_user"))
async def cmd_updtae_user(message: Message):
    user = message.from_user

    if user.username is None:
        await message.answer("У тебя не установлено имя пользователся в Telegram.")
        return

    result = update_user(
        telegram_id=user.id,
        username=user.username
    )

    if result:
        await message.answer("Имя пользователя успешно обновлёно")
    else:
        await message.answer("Пользователь не найден в БД.")

@router.message(Command("get_user"))
async def cmd_get_user(message: Message):
    telegram_id = message.from_user.id

    user = get_user(telegram_id)

    if user is None:
        await message.answer("Ты пока не зареган")
    else:
        await message.answer(
            f"id в базе: {user['id']}\n"
            f"Телеграм id: {user['telegram_id']}\n"
            f"Имя пользователя: {user['username']}"
        )

@router.message(Command("create_user"))
async def cmd_create(message: Message):
    telegram_id = message.from_user.id
    username = message.from_user.username

    user = get_user(telegram_id)

    if user is not None:
        await message.answer("Ты уже зарегистрирован.")
        return

    create_user(telegram_id, username)

    await message.answer("Регистрация прошла успешно.")

@router.message(Command("delete_user"))
async def cmd_delete(message: Message):
    telegram_id = message.from_user.id

    result = delete_user(telegram_id)

    if result:
        await message.answer("Ты удалён из базы данных!")
    else:
        await message.answer("Ты не зарегистрирован в БД.")


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "/start - приветствие\n"
        "/help - все команды\n"
        "/docs - ссылки на документацию\n"
        "/update_user - обновить пользователя\n"
        "/delete_user - удалить пользователя\n"
        "/create_user - создать пользователя\n"
        "/get_user - получить id",
        reply_markup=inline_buttons
    )

@router.message(Command("docs"))
async def cmd_docs(message: Message):
    await message.answer(
        "Выбери язык, чтобы перейти документации:",
        reply_markup=docs_buttons
    )


@router.callback_query(F.data == "start_quiz")
async def quiz_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer("Начинаем игру!!!", show_alert=True)
    await state.update_data(index=0, score=0)
    await state.set_state(Quiz.waiting_answer)
    await callback.message.answer(f"Вопрос 1: {QUESTIONS[0]['q']}")


# Ответ на вопрос. Стоит выше обработчиков языков, чтобы ответ "Python" засчитался как ответ
@router.message(Quiz.waiting_answer, F.text)
async def quiz_check_answer(message: Message, state: FSMContext):
    data = await state.get_data()
    index = data["index"]
    score = data["score"]

    if message.text.strip().lower() == QUESTIONS[index]["a"].lower():
        score += 1
        await message.answer("Правильно! +1")
    else:
        await message.answer(f"Неверно. Правильный ответ: {QUESTIONS[index]['a']}")

    index += 1
    if index >= len(QUESTIONS):
        await state.clear()
        await message.answer(
            f"Конец! Твой результат: {score}/{len(QUESTIONS)}",
            reply_markup=play_again_buttons
        )
    else:
        await state.update_data(index=index, score=score)
        await message.answer(f"Вопрос {index + 1}: {QUESTIONS[index]['q']}")

@router.message(F.text == "Python")
async def describe_python(message: Message):
    await message.answer(
        "Python — язык программирования с простым и читаемым синтаксисом. "
    )


@router.message(F.text == "Java")
async def describe_java(message: Message):
    await message.answer(
        "Java — строго типизированный объектно-ориентированный язык. "
    )

@router.message(F.text.lower().in_({"javascript", "js"}))
async def describe_javascript(message: Message):
    await message.answer(
        "JavaScript (JS) — язык, на котором работает интерактивность и функциональность сайтов в браузере. "
    )


@router.message(F.text.lower() == "группа")
async def cmd_group(message: Message):
    await message.answer("Твоя группа 72-1!")


# Эхо — повторяем любое сообщение (ВСЕГДА последний!)
@router.message()
async def echo(message: Message):
    await message.answer(f"Ты написал: {message.text}")