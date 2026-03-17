import os
from dotenv import load_dotenv
from pathlib import Path

# Загружаем переменные окружения
load_dotenv()

# Базовые директории
BASE_DIR = Path(__file__).parent
TEMP_DIR = Path(os.getenv('TEMP_DIR', './temp'))
LOG_DIR = Path(os.getenv('LOG_DIR', './logs'))
DOCUMENTS_DIR = Path(os.getenv('DOCUMENTS_DIR', './documents'))

# Создаем необходимые директории
for directory in [TEMP_DIR, LOG_DIR, DOCUMENTS_DIR]:
    directory.mkdir(exist_ok=True, parents=True)

class Config:
    # Обязательные настройки
    MAX_BOT_TOKEN = os.getenv('MAX_BOT_TOKEN')
    if not MAX_BOT_TOKEN:
        raise ValueError("Не указан MAX_BOT_TOKEN в .env файле")
    
    # Основные настройки
    BOT_NAME = os.getenv('BOT_NAME', 'AppraiserPhotoBot')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    TEST_MODE = os.getenv('TEST_MODE', 'false').lower() == 'true'
    
    # Настройки сессий
    CLEANUP_INTERVAL = int(os.getenv('CLEANUP_INTERVAL', '3600'))
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', '1800'))
    
    # Настройки изображений
    MAX_PHOTOS = int(os.getenv('MAX_PHOTOS', '100'))
    MAX_ROWS = int(os.getenv('MAX_ROWS', '10'))
    MAX_COLS = int(os.getenv('MAX_COLS', '10'))
    IMAGE_QUALITY = int(os.getenv('IMAGE_QUALITY', '85'))
    IMAGE_MAX_SIZE = int(os.getenv('IMAGE_MAX_SIZE', '2000'))
    
    # Размеры фото
    PHOTO_SIZE_SMALL = int(os.getenv('PHOTO_SIZE_SMALL', '300'))
    PHOTO_SIZE_MEDIUM = int(os.getenv('PHOTO_SIZE_MEDIUM', '600'))
    PHOTO_SIZE_LARGE = int(os.getenv('PHOTO_SIZE_LARGE', '900'))
    
    # Настройки документов
    DEFAULT_FONT = os.getenv('DEFAULT_FONT', 'Arial')
    TITLE_FONT_SIZE = int(os.getenv('TITLE_FONT_SIZE', '16'))
    TEXT_FONT_SIZE = int(os.getenv('TEXT_FONT_SIZE', '12'))
    
    # MAX специфические настройки
    DOWNLOAD_TIMEOUT = int(os.getenv('DOWNLOAD_TIMEOUT', '60'))
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', '20971520'))  # 20MB
    RETRY_COUNT = int(os.getenv('RETRY_COUNT', '3'))
    RETRY_DELAY = int(os.getenv('RETRY_DELAY', '1'))
    
    # Опциональные настройки
    ADMIN_ID = os.getenv('ADMIN_ID')
    
    # Прокси
    HTTP_PROXY = os.getenv('HTTP_PROXY')
    HTTPS_PROXY = os.getenv('HTTPS_PROXY')
    
    # Директории
    TEMP_DIR = TEMP_DIR
    LOG_DIR = LOG_DIR
    DOCUMENTS_DIR = DOCUMENTS_DIR
    
    @classmethod
    def get_photo_size(cls, size_key):
        """Получить размер фото по ключу"""
        sizes = {
            'small': cls.PHOTO_SIZE_SMALL,
            'medium': cls.PHOTO_SIZE_MEDIUM,
            'large': cls.PHOTO_SIZE_LARGE,
            'original': None
        }
        return sizes.get(size_key, cls.PHOTO_SIZE_MEDIUM)
    
    @classmethod
    def validate_table_size(cls, rows, cols):
        """Проверить допустимость размера таблицы"""
        return (1 <= rows <= cls.MAX_ROWS and 
                1 <= cols <= cls.MAX_COLS and 
                rows * cols <= cls.MAX_PHOTOS)

# Создаем экземпляр конфигурации
config = Config()