from aiogram.types import Message, BotCommand, CallbackQuery
from aiogram import Bot, Router, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup
from aiogram.types import InlineKeyboardButton as IKB
from libs import answer
import logging
import os
from dotenv import load_dotenv
load_dotenv()


router = Router()
dict_memory = dict()  # Словарь для сохранения истории переписки


# Inline кнопка для очистки истории переписки
def kb_clear_memory():
    return InlineKeyboardMarkup(
        inline_keyboard=[[IKB(text="🗑️ Очистить память",
                              callback_data="clear_memory")]])


# Функция очистки истории переписки по id пользователя
async def clear_memory(tg_id):
    try:
        global dict_memory
        dict_memory[tg_id] = []  # Сбрасываем в пустой СПИСОК
        logging.info(f'Очистка истории переписки ({tg_id})')
    except Exception as e:
        logging.error(f'clear_memory() error: {e}')


# Обработка нажатия на кнопку - очистка истории переписки
@router.callback_query(F.data == "clear_memory")
async def handle_clear_callback(callback: CallbackQuery):
    await clear_memory(callback.from_user.id)
    # await callback.message.edit_reply_markup(reply_markup=None) # удаление кнопки после нажатия
    # удаление кнопки с текстом над кнопкой (последнее сообщение)
    await callback.message.delete()


# Меню бота
@router.startup()
async def set_menu_button(bot: Bot):
    main_menu_commands = [
        BotCommand(command='/start', description='Start')]
    await bot.set_my_commands(main_menu_commands)


# Обработка команды /start
@router.message(Command('start'))
async def cmd_start(message: Message):
    await clear_memory(message.from_user.id)
    await message.answer("Путник хочет узнать о мире средиземья?")


# Обработка текстового сообщения от пользователя
@router.message(F.text)
async def handle_dialog(message: Message):
    logging.info(f"handle_dialog() - Запрос от {message.from_user.id}: {message.text}")
    
    # Инициализируем историю как СПИСОК, если её ещё нет
    if message.from_user.id not in dict_memory:
        dict_memory[message.from_user.id] = []
        
    # Получаем историю (берем последние 6 сообщений, чтобы не переполнить контекст)
    history = dict_memory[message.from_user.id][-6:] 

    # Запрос к OpenAI
    response = await answer(
        system=(
            'Ты — мудрый сказитель Средиземья, знаток произведений Дж. Р. Р. Толкиена. '
            'Отвечай на вопросы по канону книг («Хоббит», «Властелин колец», «Сильмариллион»). '
            'Не придумывай факты, которых нет в произведениях. '
            'Ответ всегда давай в стихотворной форме — с рифмой и ритмом.'
        ),
        user_query=message.text,
        history=history  # Передаем список сообщений
    )

    await message.answer(response)
    await message.answer("Задайте уточняющий вопрос или очистите память перед следующим запросом",
                        reply_markup=kb_clear_memory())

    logging.info(f"handle_dialog - Ответ: {message.from_user.id} отправлен")
    
    # Запись диалога в историю (сохраняем как список словарей)
    dict_memory[message.from_user.id].append({"role": "user", "content": message.text})
    dict_memory[message.from_user.id].append({"role": "assistant", "content": response})
