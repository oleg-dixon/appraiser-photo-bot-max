#!/usr/bin/env python3
"""
MAX бот для создания Word-документов из фотографий
Основан на функционале Telegram-бота oleg-dixon/appraiser-photo-bot
"""

import asyncio
import os
import tempfile
from datetime import datetime
from dotenv import load_dotenv
from loguru import logger

from maxapi import Bot, Dispatcher, F, Router
from maxapi.context import MemoryContext, StatesGroup, State
from maxapi.types import MessageCreated, MessageCallback
from maxapi.enums.parse_mode import ParseMode

from buttons import (
    get_start_keyboard, get_title_keyboard, 
    get_photo_size_keyboard, get_confirmation_keyboard
)

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
log_level = os.getenv('LOG_LEVEL', 'INFO')
logger.add(
    "bot.log",
    rotation="500 MB",
    retention="10 days",
    level=log_level
)

# Инициализация бота
bot_token = os.getenv('MAX_BOT_TOKEN')
if not bot_token:
    raise ValueError("MAX_BOT_TOKEN not found in .env file")

bot = Bot(token=bot_token, parse_mode=ParseMode.MARKDOWN)
dp = Dispatcher()

# Создаем роутер для документа
router = Router('document')

# Этот обработчик должен быть ПЕРВЫМ в порядке регистрации!
@router.message_created()
async def block_button_texts(event: MessageCreated):
    """Блокирует тексты кнопок, чтобы они не вызывали команды"""
    text = event.message.body.text
    
    if not text:
        return False
    
    # Если это текст кнопки - полностью блокируем обработку
    if text in button_texts:
        logger.debug(f"🚫 Заблокирован текст кнопки: {text}")
        # Возвращаем True, чтобы остановить дальнейшую обработку
        return True
    
    # Пропускаем все остальные сообщения
    return False

MAX_ROWS = int(os.getenv('MAX_ROWS', '10'))
MAX_COLS = int(os.getenv('MAX_COLS', '10'))

# Тексты для кнопок
create_document_text = "📸 Создать документ из фото"
help_text = "❓ Помощь"
add_title_text = "✅ Да, добавить заголовок"
no_title_text = "❌ Нет, без заголовка"
cancel_text = "🔙 Отмена"
size_small_text = "🖼 Маленький (300px)"
size_medium_text = "🖼 Средний (600px)"
size_large_text = "🖼 Большой (900px)"
size_original_text = "🖼 Оригинальный"
confirm_create_text = "✅ Создать документ"
restart_text = "🔄 Начать заново"

# Список текстов кнопок для игнорирования
button_texts = [
    create_document_text, help_text, add_title_text, no_title_text,
    cancel_text, size_small_text, size_medium_text, size_large_text,
    size_original_text, confirm_create_text, restart_text
]

# Определяем группу состояний для создания документа
class DocumentStates(StatesGroup):
    """Состояния для процесса создания документа"""
    waiting_title = State()  # Ожидание заголовка
    waiting_rows = State()   # Ожидание количества строк
    waiting_cols = State()   # Ожидание количества столбцов
    waiting_photos = State() # Ожидание загрузки фото
    waiting_photo_size = State()  # Ожидание выбора размера
    confirm = State()        # Подтверждение создания

# Обработчик команды /start
@router.message_created(commands=['start'])
async def cmd_start(event: MessageCreated):
    """Обработчик команды /start"""
    user = event.message.sender
    user_name = user.first_name if user.first_name else "пользователь"
    
    logger.info(f"👋 Пользователь {user_name} (ID: {user.user_id}) запустил бота")
    
    welcome_text = (
        f"👋 Привет, {user_name}!\n\n"
        "Я бот для создания Word-документов из фотографий.\n"
        "Я помогу вам создать структурированный документ с таблицей и фотографиями.\n\n"
        "📋 **Что я умею:**\n"
        "• Создавать документы с таблицами\n"
        "• Добавлять фотографии в документ\n"
        "• Настраивать размер изображений\n"
        "• Добавлять заголовки\n\n"
        f"📊 Максимальный размер таблицы: {MAX_ROWS}x{MAX_COLS}\n\n"
        "Нажмите кнопку ниже, чтобы начать!"
    )
    
    keyboard = get_start_keyboard()
    await event.message.answer(
        text=welcome_text,
        attachments=[keyboard]
    )

# Обработчик команды /help
@router.message_created(commands=['help'])
async def cmd_help(event: MessageCreated):
    """Обработчик команды /help"""
    help_text_msg = (
        "📚 **Как пользоваться ботом:**\n\n"
        "1. Нажмите 'Создать документ из фото'\n"
        "2. Выберите, нужен ли заголовок\n"
        f"3. Укажите количество строк (1-{MAX_ROWS}) и столбцов (1-{MAX_COLS})\n"
        "4. Загрузите фотографии (по одной)\n"
        "5. Выберите размер фото в документе\n"
        "6. Подтвердите создание документа\n\n"
        "После этого я сгенерирую Word-файл и отправлю его вам!"
    )
    
    keyboard = get_start_keyboard()
    await event.message.answer(
        text=help_text_msg,
        attachments=[keyboard]
    )

# Обработчики callback с использованием F
@router.message_callback(F.callback.payload == "create_document")
async def callback_create_document(event: MessageCallback, context: MemoryContext):
    """Создание нового документа"""
    logger.info(f"🔘 Получен callback create_document")
    keyboard = get_title_keyboard()
    await event.message.answer(
        text="Нужно ли добавить заголовок документа?",
        attachments=[keyboard]
    )
    await context.set_state(DocumentStates.waiting_title)

@router.message_callback(F.callback.payload == "add_title")
async def callback_add_title(event: MessageCallback, context: MemoryContext):
    """Добавление заголовка"""
    logger.info(f"🔘 Получен callback add_title")
    await event.message.answer(text="✏️ Введите заголовок документа:")
    await context.set_state(DocumentStates.waiting_title)

@router.message_callback(F.callback.payload == "no_title")
async def callback_no_title(event: MessageCallback, context: MemoryContext):
    """Без заголовка"""
    logger.info(f"🔘 Получен callback no_title")
    await context.update_data(title="")
    await event.message.answer(
        text=f"✅ Заголовок не будет добавлен.\n"
             f"Теперь укажите количество строк (1-{MAX_ROWS}):"
    )
    await context.set_state(DocumentStates.waiting_rows)

@router.message_callback(F.callback.payload == "help")
async def callback_help(event: MessageCallback):
    """Помощь"""
    logger.info(f"🔘 Получен callback help")
    await cmd_help(event)

@router.message_callback(F.callback.payload == "cancel")
async def callback_cancel(event: MessageCallback, context: MemoryContext):
    """Отмена"""
    logger.info(f"🔘 Получен callback cancel")
    keyboard = get_start_keyboard()
    await event.message.answer(
        text="🔄 Операция отменена. Выберите действие:",
        attachments=[keyboard]
    )
    await context.clear()

@router.message_callback(F.callback.payload == "restart")
async def callback_restart(event: MessageCallback, context: MemoryContext):
    """Перезапуск"""
    logger.info(f"🔘 Получен callback restart")
    keyboard = get_start_keyboard()
    await event.message.answer(
        text="🔄 Операция прервана и начата заново. Выберите действие:",
        attachments=[keyboard]
    )
    await context.clear()

@router.message_callback(F.callback.payload.in_(['size_small', 'size_medium', 'size_large', 'size_original']))
async def callback_size(event: MessageCallback, context: MemoryContext):
    """Выбор размера фото"""
    payload = event.callback.payload
    logger.info(f"🔘 Получен callback size: {payload}")
    
    size_map = {
        'size_small': 'маленький',
        'size_medium': 'средний',
        'size_large': 'большой',
        'size_original': 'оригинальный'
    }
    
    await context.update_data(photo_size=payload)
    data = await context.get_data()
    
    summary = (
        "📊 **Сводка документа:**\n\n"
        f"• Заголовок: {data.get('title', 'Без заголовка')}\n"
        f"• Таблица: {data.get('rows', 1)}x{data.get('cols', 1)}\n"
        f"• Фото загружено: {len(data.get('photos', []))}\n"
        f"• Размер фото: {size_map.get(payload, payload)}\n\n"
        "Подтвердите создание документа:"
    )
    
    keyboard = get_confirmation_keyboard()
    await event.message.answer(
        text=summary,
        attachments=[keyboard]
    )
    await context.set_state(DocumentStates.confirm)

@router.message_callback(F.callback.payload == "confirm_create")
async def callback_confirm(event: MessageCallback, context: MemoryContext):
    """Подтверждение создания"""
    logger.info(f"🔘 Получен callback confirm_create")
    await create_document(event, context)

# Обработчики текстовых сообщений по состояниям
@router.message_created(DocumentStates.waiting_title)
async def handle_title(event: MessageCreated, context: MemoryContext):
    """Обработчик ввода заголовка"""
    text = event.message.body.text
    logger.debug(f"📝 Ввод заголовка: '{text}'")
    
    if text in button_texts:
        logger.debug(f"⏭️ Игнорируем текст кнопки")
        return
    
    await context.update_data(title=text)
    await event.message.answer(
        text=f"✅ Заголовок сохранен!\n"
             f"Теперь укажите количество строк (1-{MAX_ROWS}):"
    )
    await context.set_state(DocumentStates.waiting_rows)

@router.message_created(DocumentStates.waiting_rows)
async def handle_rows(event: MessageCreated, context: MemoryContext):
    """Обработчик ввода количества строк"""
    text = event.message.body.text
    logger.debug(f"📝 Ввод строк: '{text}'")
    
    if text in button_texts:
        logger.debug(f"⏭️ Игнорируем текст кнопки")
        return
    
    try:
        rows = int(text)
        if 1 <= rows <= MAX_ROWS:
            await context.update_data(rows=rows)
            await event.message.answer(
                text=f"✅ Количество строк: {rows}\n"
                     f"Теперь укажите количество столбцов (1-{MAX_COLS}):"
            )
            await context.set_state(DocumentStates.waiting_cols)
        else:
            await event.message.answer(text=f"❌ Введите число от 1 до {MAX_ROWS}")
    except ValueError:
        await event.message.answer(text="❌ Пожалуйста, введите число")

@router.message_created(DocumentStates.waiting_cols)
async def handle_cols(event: MessageCreated, context: MemoryContext):
    """Обработчик ввода количества столбцов"""
    text = event.message.body.text
    logger.debug(f"📝 Ввод столбцов: '{text}'")
    
    if text in button_texts:
        logger.debug(f"⏭️ Игнорируем текст кнопки")
        return
    
    try:
        cols = int(text)
        if 1 <= cols <= MAX_COLS:
            data = await context.get_data()
            await context.update_data(cols=cols)
            total_photos = data.get('rows', 1) * cols
            await event.message.answer(
                text=f"✅ Количество столбцов: {cols}\n"
                     f"📸 Всего потребуется фото: {total_photos}\n\n"
                     f"Начинайте загружать фотографии (по одной):"
            )
            await context.set_state(DocumentStates.waiting_photos)
        else:
            await event.message.answer(text=f"❌ Введите число от 1 до {MAX_COLS}")
    except ValueError:
        await event.message.answer(text="❌ Пожалуйста, введите число")

# Обработчик загрузки фотографий
@router.message_created(DocumentStates.waiting_photos, content_types=['photo'])
async def handle_photo(event: MessageCreated, context: MemoryContext):
    """Обработчик загрузки фотографий"""
    data = await context.get_data()
    photos = data.get('photos', [])
    
    # Скачиваем фото
    photo = event.message.photo[-1]
    file_content = await event.download_file(photo.file_id)
    
    # Сохраняем во временный файл
    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
        tmp_file.write(file_content)
        photos.append(tmp_file.name)
    
    await context.update_data(photos=photos)
    
    rows_needed = data.get('rows', 1) * data.get('cols', 1)
    uploaded = len(photos)
    
    if uploaded < rows_needed:
        await event.message.answer(
            text=f"📸 Загружено {uploaded} из {rows_needed} фото.\n"
                 f"Отправьте следующее фото:"
        )
    else:
        keyboard = get_photo_size_keyboard()
        await event.message.answer(
            text="✅ Все фото загружены!\n"
                 "Теперь выберите размер изображений в документе:",
            attachments=[keyboard]
        )
        await context.set_state(DocumentStates.waiting_photo_size)

async def create_document(event: MessageCallback, context: MemoryContext):
    """Создание и отправка документа"""
    data = await context.get_data()
    
    if not data:
        await event.message.answer(text="❌ Данные не найдены. Начните заново.")
        return
    
    await event.message.answer(text="⏳ Генерирую документ, пожалуйста подождите...")
    
    try:
        # TODO: Здесь будет вызов оригинальной логики создания документа
        
        # Создаем тестовый файл
        with tempfile.NamedTemporaryFile(delete=False, suffix='.txt', mode='w') as f:
            f.write(f"Тестовый документ\n")
            f.write(f"Заголовок: {data.get('title', 'Нет')}\n")
            f.write(f"Таблица: {data.get('rows', 1)}x{data.get('cols', 1)}\n")
            f.write(f"Фото: {len(data.get('photos', []))}\n")
            f.write(f"Размер: {data.get('photo_size', 'medium')}\n")
            test_file = f.name
        
        # Отправляем файл
        with open(test_file, 'rb') as f:
            await event.bot.send_document(
                chat_id=event.message.recipient.chat_id,
                document=f.read(),
                filename=f"document_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            )
        
        # Очищаем временные файлы
        os.unlink(test_file)
        for photo_path in data.get('photos', []):
            if os.path.exists(photo_path):
                os.unlink(photo_path)
        
        keyboard = get_start_keyboard()
        await event.message.answer(
            text="✅ Документ успешно создан!\n"
                 "Хотите создать еще один?",
            attachments=[keyboard]
        )
        await context.clear()
        
    except Exception as e:
        logger.error(f"❌ Ошибка при создании документа: {e}")
        keyboard = get_start_keyboard()
        await event.message.answer(
            text="❌ Произошла ошибка при создании документа.\n"
                 "Пожалуйста, попробуйте снова.",
            attachments=[keyboard]
        )
        await context.clear()

async def main():
    # Подключаем роутер
    dp.include_routers(router)
    
    logger.info("🚀 Бот запущен и готов к работе")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.close_session()
        logger.info("👋 Сессия закрыта")

if __name__ == "__main__":
    asyncio.run(main())