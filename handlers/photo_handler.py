from maxapi import context
from loguru import logger
import os
import tempfile

from states_config import DocumentStates
from buttons import get_confirmation_keyboard, get_photo_size_keyboard

async def photo_upload_handler(ctx: context):
    """Обработчик загрузки фотографий"""
    if not ctx.message.photo:
        await ctx.reply("Пожалуйста, отправьте фотографию")
        return
    
    # Получаем данные из состояния
    data = await ctx.state.get_data()
    photos = data.get('photos', [])
    
    # Скачиваем фото
    photo = ctx.message.photo[-1]  # Берем фото наилучшего качества
    file_content = await ctx.download_file(photo.file_id)
    
    # Сохраняем временно
    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
        tmp_file.write(file_content)
        photos.append(tmp_file.name)
    
    # Обновляем состояние
    await ctx.state.update_data(photos=photos)
    
    rows_needed = data.get('rows', 1) * data.get('cols', 1)
    uploaded = len(photos)
    
    if uploaded < rows_needed:
        await ctx.reply(
            f"📸 Загружено {uploaded} из {rows_needed} фото.\n"
            f"Отправьте следующее фото:"
        )
    else:
        # Все фото загружены, переходим к выбору размера
        await ctx.reply(
            "✅ Все фото загружены!\n"
            "Теперь выберите размер изображений в документе:",
            keyboard=get_photo_size_keyboard()
        )
        await ctx.state.set(DocumentStates.WAITING_PHOTOS)

async def photo_size_handler(ctx: context):
    """Обработчик выбора размера фото"""
    if not ctx.message.payload:
        return
    
    payload = ctx.message.payload
    
    size_map = {
        'size_small': 300,
        'size_medium': 600,
        'size_large': 900,
        'size_original': None
    }
    
    if payload in size_map:
        await ctx.state.update_data(photo_size=size_map[payload])
        
        # Показываем сводку и запрашиваем подтверждение
        data = await ctx.state.get_data()
        summary = (
            "📊 **Сводка документа:**\n\n"
            f"• Заголовок: {data.get('title', 'Без заголовка')}\n"
            f"• Таблица: {data.get('rows', 1)}x{data.get('cols', 1)}\n"
            f"• Фото загружено: {len(data.get('photos', []))}\n"
            f"• Размер фото: {payload.replace('size_', '')}\n\n"
            "Подтвердите создание документа:"
        )
        
        await ctx.reply(
            text=summary,
            keyboard=get_confirmation_keyboard()
        )
        await ctx.state.set(DocumentStates.CONFIRM_DOCUMENT)