import logging

from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from src.keyboards import lang_buttons, inline_buttons, docs_buttons, play_again_buttons
from db.user import create_user, update_user, delete_user, get_user
from src.questions import QUESTIONS
from db.results import get_score, safe_result
from db.questions import get_all_questions
from db.stats import get_history, get_hardest_question, get_top_users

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
        "/get_user - получить id\n"
        "/score - мой счёт\n"
        "/history - последние 5 ответов\n"
        "/stats - статистика",
        reply_markup=inline_buttons
    )
@router.message(Command("score"))
async def cmd_score(message: Message):
    user = get_user(telegram_id=message.from_user.id)
    if not user:
        await message.answer("Сначала напиши команду /start")
        return
    data = get_score(user_id=user["id"])
    await message.answer(f"Твой счет: {data['correct']}/{data['total']}")


@router.message(Command("history"))
async def cmd_history(message: Message):
    history = get_history(message.from_user.id)
    if not history:
        await message.answer("В БД ответов пока нет")
        return
    text = "Последние ответы:\n\n"
    for i, row in enumerate(history, start=1):
        mark = "Верно" if row["is_correct"] else "Неверно"
        text += f"{i}. {mark} - {row['question_text']}\n"
    await message.answer(text)


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    hardest = get_hardest_question()
    top_users = get_top_users()
    if not hardest or not top_users:
        await message.answer("Статов пока нет, никто еще не проходил тест")
        return
    text = "Самый сложный вопрос:\n"
    text += f"{hardest['question_text']}\n"
    text += f"Правильных ответов: {hardest['correct']} из {hardest['total']}\n\n"
    text += "Топ пользователей:\n"
    medals = ["🥇", "🥈", "🥉"]
    for medal, row in zip(medals, top_users):
        text += f"{medal} {row['username']} - {row['correct']} из {row['total']}\n"
    await message.answer(text)

@router.message(Command("docs"))
async def cmd_docs(message: Message):
    await message.answer(
        "Выбери язык, чтобы перейти документации:",
        reply_markup=docs_buttons
    )


@router.callback_query(F.data == "start_quiz")
async def quiz_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer("Начинаем игру!!!", show_alert=True)
    questions = get_all_questions()
    if not questions:
        await callback.message.answer('Вопросов нет в БД')
        return
    
    await state.update_data(index=0, score=0, questions=questions)
    await state.set_state(Quiz.waiting_answer)
    await callback.message.answer(f"Вопрос 1: {questions[0]["question_text"]}")


# Ответ на вопрос. Стоит выше обработчиков языков, чтобы ответ "Python" засчитался как ответ
@router.message(Quiz.waiting_answer, F.text)
async def quiz_check_answer(message: Message, state: FSMContext):
    data = await state.get_data()
    index = data["index"]
    score = data["score"]
    questions = data["questions"]
    user = get_user(telegram_id=message.from_user.id)
    q = questions[index]

    is_correct = message.text.lower() == q["correct_answer"]
    safe_result(
        user_id=user['id'],
        question_id=q['id'],
        is_correct=is_correct
    )
    if is_correct:
        score += 1
        await message.answer("Правильно! +1")
    else:
        await message.answer(f"Неверно. Правильный ответ: {q["correct_answer"]}")

    index += 1
    if index >= len(questions):
        await state.clear()
        await message.answer(
            f"Конец! Твой результат: {score}/{len(questions)}",
            reply_markup=play_again_buttons
        )
    else:
        await state.update_data(index=index, score=score)
        await message.answer(f"Вопрос {index + 1}: {questions[index]['question_text']}")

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