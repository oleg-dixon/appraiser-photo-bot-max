import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class States:
    """Состояния FSM, загруженные из .env файла"""
    
    # Загружаем состояния из переменных окружения с дефолтными значениями
    START = os.getenv('STATE_START', 'start')
    WAITING_TITLE = os.getenv('STATE_WAITING_TITLE', 'waiting_title')
    WAITING_ROWS = os.getenv('STATE_WAITING_ROWS', 'waiting_rows')
    WAITING_COLS = os.getenv('STATE_WAITING_COLS', 'waiting_cols')
    WAITING_PHOTOS = os.getenv('STATE_WAITING_PHOTOS', 'waiting_photos')
    WAITING_PHOTO_SIZE = os.getenv('STATE_WAITING_PHOTO_SIZE', 'waiting_photo_size')
    CONFIRM_DOCUMENT = os.getenv('STATE_CONFIRM_DOCUMENT', 'confirm_document')
    
    @classmethod
    def get_all_states(cls):
        """Возвращает список всех состояний"""
        return [
            cls.START,
            cls.WAITING_TITLE,
            cls.WAITING_ROWS,
            cls.WAITING_COLS,
            cls.WAITING_PHOTOS,
            cls.WAITING_PHOTO_SIZE,
            cls.WAITING_PHOTO_SIZE,
            cls.CONFIRM_DOCUMENT
        ]
    
    @classmethod
    def is_valid_state(cls, state):
        """Проверяет, является ли состояние допустимым"""
        return state in cls.get_all_states()