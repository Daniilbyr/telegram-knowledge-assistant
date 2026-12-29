import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from .answers import AnswerService
from .booking import create_booking, parse_start
from .retrieval import KnowledgeBase


class BookingFlow(StatesGroup):
    waiting_for_time = State()


def build_dispatcher(service: AnswerService, operator_id: int | None) -> Dispatcher:
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message):
        await message.answer("Здравствуйте! Задайте вопрос, отправьте /book для записи или /operator.")

    @dp.message(Command("book"))
    async def book(message: Message, state: FSMContext):
        if not os.getenv("BOOKING_API_URL"):
            await message.answer("Для записи отправьте /operator.")
            return
        await state.set_state(BookingFlow.waiting_for_time)
        await message.answer("Введите дату и время с часовым поясом, например 2030-06-10T12:00:00+03:00. Отмена — /cancel.")

    @dp.message(Command("cancel"))
    async def cancel(message: Message, state: FSMContext):
        await state.clear()
        await message.answer("Сценарий записи отменён.")

    @dp.message(Command("operator"))
    async def operator(message: Message, bot: Bot):
        if not operator_id:
            await message.answer("Оператор пока не подключён.")
            return
        await bot.send_message(operator_id, f"Запрос оператора от chat_id {message.chat.id}. Ответ: /reply {message.chat.id} текст")
        await message.answer("Запрос передан оператору.")

    @dp.message(Command("reply"))
    async def reply(message: Message, bot: Bot):
        if not operator_id or message.chat.id != operator_id:
            return
        parts = (message.text or "").split(maxsplit=2)
        if len(parts) != 3 or not parts[1].lstrip("-").isdigit():
            await message.answer("Формат: /reply chat_id текст")
            return
        await bot.send_message(int(parts[1]), parts[2])
        await message.answer("Сообщение отправлено.")

    @dp.message(BookingFlow.waiting_for_time, F.text)
    async def booking_time(message: Message, state: FSMContext):
        try:
            starts_at = parse_start(message.text or "")
        except ValueError:
            await message.answer("Не удалось распознать время. Укажите дату, время и часовой пояс.")
            return
        try:
            booking_id = await create_booking(os.environ["BOOKING_API_URL"], starts_at, str(message.chat.id))
        except (OSError, ValueError, KeyError, TypeError):
            await message.answer("Сервис записи временно недоступен. Попробуйте позже.")
            return
        await state.clear()
        if booking_id is None:
            await message.answer("Это время занято. Для новой попытки отправьте /book.")
        else:
            await message.answer(f"Запись создана. Номер — {booking_id}.")

    @dp.message(F.text)
    async def answer(message: Message):
        if operator_id and message.chat.id == operator_id:
            return
        response = await service.answer(message.text or "")
        await message.answer(response or "Не нашёл ответа в базе знаний. Для связи с оператором отправьте /operator.")

    return dp


async def main():
    logging.basicConfig(level=logging.INFO)
    token = os.environ["BOT_TOKEN"]
    operator = os.getenv("OPERATOR_CHAT_ID")
    knowledge = KnowledgeBase.load(Path(os.getenv("KNOWLEDGE_PATH", "data/knowledge.json")))
    bot = Bot(token=token)
    await build_dispatcher(AnswerService(knowledge), int(operator) if operator else None).start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
