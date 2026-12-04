from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup

start_reply_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Python"), KeyboardButton(text="Java"), KeyboardButton(text="JavaScript")]
    ],
    resize_keyboard=True,                    
    input_field_placeholder="Выбери язык" 
)

inline_buttons = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Начать игру", callback_data="start_quiz")],
    [InlineKeyboardButton(text="Наш сайт", url="https://geeks.kg")]
])

docs_buttons = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Документация Python", url="https://docs.python.org/3/")],
    [InlineKeyboardButton(text="Документация JS", url="https://developer.mozilla.org/ru/docs/Web/JavaScript")],
    [InlineKeyboardButton(text="Документация Java", url="https://docs.oracle.com/en/java/")]
])

play_again_button = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Сыграть снова", callback_data="start_quiz")]
])