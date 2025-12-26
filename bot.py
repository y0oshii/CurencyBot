import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import TOKEN
from parser import get_currency_rates

bot = Bot(token=TOKEN)
dp = Dispatcher()

POPULAR_CURRENCIES = ["USD", "EUR", "GBP", "JPY", "CNY"]

class OtherCurrency(StatesGroup):
    waiting_for_code = State()

def make_currency_kb():
    buttons = [[InlineKeyboardButton(text=cur, callback_data=f"cur_{cur}")] for cur in POPULAR_CURRENCIES]
    buttons.append([InlineKeyboardButton(text="Другие валюты", callback_data="other")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def make_back_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад", callback_data="back")]
    ])

@dp.message(Command("start"))
async def start(message: types.Message):
    kb = make_currency_kb()
    await message.answer("Выбери валюту или нажми 'Другие валюты':", reply_markup=kb)

@dp.callback_query(lambda c: c.data.startswith("cur_"))
async def currency_handler(callback: types.CallbackQuery):
    code = callback.data[4:]
    rates = get_currency_rates()
    value = rates.get(code)
    if value:
        msg = f"💰 {code} = {value:.2f} RUB"
    else:
        msg = f"Курс для {code} не найден 😢"

    kb = make_back_kb()
    await callback.message.edit_text(msg, reply_markup=kb)

@dp.callback_query(lambda c: c.data == "other")
async def other_currency(callback: types.CallbackQuery, state: FSMContext):
    # редактируем сообщение
    await callback.message.edit_text("Введите код валюты (например, USD, EUR):", reply_markup=make_back_kb())
    await state.set_state(OtherCurrency.waiting_for_code)

@dp.message(OtherCurrency.waiting_for_code)
async def handle_other_currency(message: types.Message, state: FSMContext):
    code = message.text.strip().upper()
    rates = get_currency_rates()
    value = rates.get(code)
    if value:
        msg = f"💰 {code} = {value:.2f} RUB"
    else:
        msg = f"Курс для {code} не найден 😢"

    kb = make_back_kb()
    await message.answer(msg, reply_markup=kb)
    await state.clear()

@dp.callback_query(lambda c: c.data == "back")
async def back_handler(callback: types.CallbackQuery, state: FSMContext):
    kb = make_currency_kb()
    await callback.message.edit_text("Выбери валюту или нажми 'Другие валюты':", reply_markup=kb)
    await state.clear()

async def main():
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
