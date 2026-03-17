from maxapi import context
from loguru import logger

from states_config import DocumentStates
from buttons import get_start_keyboard

async def start_handler(ctx: context):
    """Обработчик команды /start"""
    user = ctx.message.from_user
    logger.info(f"Пользователь {user.first_name} (ID: {user.user_id}) запустил бота")
    
    welcome_text = (
        f"👋 Привет, {user.first_name}!\n\n"
        "Я бот для создания Word-документов из фотографий.\n"
        "Я помогу вам создать структурированный документ с таблицей и фотографиями.\n\n"
        "📋 **Что я умею:**\n"
        "• Создавать документы с таблицами\n"
        "• Добавлять фотографии в документ\n"
        "• Настраивать размер изображений\n"
        "• Добавлять заголовки\n\n"
        "Нажмите кнопку ниже, чтобы начать!"
    )
    
    await ctx.reply(
        text=welcome_text,
        keyboard=get_start_keyboard()
    )
    await ctx.state.set(DocumentStates.START)

async def help_handler(ctx: context):
    """Обработчик помощи"""
    help_text = (
        "📚 **Как пользоваться ботом:**\n\n"
        "1. Нажмите 'Создать документ из фото'\n"
        "2. Выберите, нужен ли заголовок\n"
        "3. Укажите количество строк и столбцов для таблицы\n"
        "4. Загрузите фотографии (по одной)\n"
        "5. Выберите размер фото в документе\n"
        "6. Подтвердите создание документа\n\n"
        "После этого я сгенерирую Word-файл и отправлю его вам!"
    )
    
    await ctx.reply(
        text=help_text,
        keyboard=get_start_keyboard()
    )