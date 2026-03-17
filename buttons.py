# buttons.py
"""
Модуль для создания inline-кнопок для MAX бота
Кнопки передаются как attachments в формате ButtonsPayload
"""

from maxapi.types import ButtonsPayload, CallbackButton

# Тексты для кнопок (как в примере)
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

def get_start_keyboard():
    """Клавиатура начального меню"""
    buttons = [
        [  # Первый ряд - одна кнопка
            CallbackButton(
                text=create_document_text,
                payload="create_document"
            )
        ],
        [  # Второй ряд - одна кнопка
            CallbackButton(
                text=help_text,
                payload="help"
            )
        ]
    ]
    return ButtonsPayload(buttons=buttons).pack()  # Важно: вызываем pack()!

def get_title_keyboard():
    """Клавиатура для выбора заголовка"""
    buttons = [
        [
            CallbackButton(
                text=add_title_text,
                payload="add_title"
            )
        ],
        [
            CallbackButton(
                text=no_title_text,
                payload="no_title"
            )
        ],
        [
            CallbackButton(
                text=cancel_text,
                payload="cancel"
            )
        ]
    ]
    return ButtonsPayload(buttons=buttons).pack()

def get_photo_size_keyboard():
    """Клавиатура для выбора размера фото"""
    buttons = [
        [
            CallbackButton(
                text=size_small_text,
                payload="size_small"
            ),
            CallbackButton(
                text=size_medium_text,
                payload="size_medium"
            )
        ],
        [
            CallbackButton(
                text=size_large_text,
                payload="size_large"
            ),
            CallbackButton(
                text=size_original_text,
                payload="size_original"
            )
        ],
        [
            CallbackButton(
                text=cancel_text,
                payload="cancel"
            )
        ]
    ]
    return ButtonsPayload(buttons=buttons).pack()

def get_confirmation_keyboard():
    """Клавиатура подтверждения создания документа"""
    buttons = [
        [
            CallbackButton(
                text=confirm_create_text,
                payload="confirm_create"
            ),
            CallbackButton(
                text=restart_text,
                payload="restart"
            )
        ],
        [
            CallbackButton(
                text=cancel_text,
                payload="cancel"
            )
        ]
    ]
    return ButtonsPayload(buttons=buttons).pack()