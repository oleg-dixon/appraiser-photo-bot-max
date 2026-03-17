from maxapi import Context
from loguru import logger
import os
from datetime import datetime

from appraiser_photo_bot_max.document_creators.table_docx_creator import create_document_with_table

async def create_document_handler(ctx: Context):
    """Обработчик создания документа"""
    if ctx.message.payload != "confirm_create":
        return
    
    await ctx.reply("⏳ Генерирую документ, пожалуйста подождите...")
    
    try:
        # Получаем данные из состояния
        data = await ctx.state.get_data()
        
        # Создаем документ
        output_filename = f"document_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        
        # Подготавливаем параметры
        doc_params = {
            'title': data.get('title', ''),
            'rows': data.get('rows', 1),
            'cols': data.get('cols', 1),
            'photos': data.get('photos', []),
            'photo_size': data.get('photo_size', 600)
        }
        
        # Вызываем функцию создания документа из оригинального кода
        doc_path = create_document_with_table(
            output_filename=output_filename,
            **doc_params
        )
        
        # Отправляем документ
        with open(doc_path, 'rb') as doc_file:
            await ctx.send_document(
                document=doc_file.read(),
                filename=output_filename
            )
        
        # Очищаем временные файлы
        for photo_path in data.get('photos', []):
            if os.path.exists(photo_path):
                os.unlink(photo_path)
        
        await ctx.reply(
            "✅ Документ успешно создан!\n"
            "Хотите создать еще один?",
            keyboard=get_start_keyboard()
        )
        await ctx.state.clear()
        
    except Exception as e:
        logger.error(f"Ошибка при создании документа: {e}")
        await ctx.reply(
            "❌ Произошла ошибка при создании документа.\n"
            "Пожалуйста, попробуйте снова.",
            keyboard=get_start_keyboard()
        )
        await ctx.state.clear()