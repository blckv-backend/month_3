import logging

from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from src.keyboards import start_reply_keyboard, inline_button, docs_buttons, play_again_button
from src.questions import QUESTIONS

router = Router()


class Quiz(StatesGroup):
    waiting_answer = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Привет, {message.from_user.full_name}!Выбери язык:",
        reply_markup=start_reply_keyboard
    )
    logging.info(f"команду /start вызвал пользователь {message.from_user.full_name}")


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "/start - приветствие\n"
        "/help - все команды\n"
        "/docs - ссылки на документацию",
        reply_markup=inline_button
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
            reply_markup=play_again_button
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