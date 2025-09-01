import os
import logging
from dotenv import load_dotenv

load_dotenv()

def setup_logging_globally():
    """Настраивает глобальное логирование"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('bot.log', encoding='utf-8')
        ]
    )

# Telegram Bot Token
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# GigaChat Settings
GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")
GIGACHAT_SCOPE = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
GIGACHAT_VERIFY_SSL_CERTS = os.getenv("GIGACHAT_VERIFY_SSL_CERTS", "False").lower() == "true"
GIGACHAT_MODEL = os.getenv("GIGACHAT_MODEL", "GigaChat-Pro")
GIGACHAT_TIMEOUT = int(os.getenv("GIGACHAT_TIMEOUT", "30"))
GIGACHAT_PROFANITY_CHECK = os.getenv("GIGACHAT_PROFANITY_CHECK", "False").lower() == "true"
GIGACHAT_TEMPERATURE_EXTRACTION = float(os.getenv("GIGACHAT_TEMPERATURE_EXTRACTION", "0.1"))
GIGACHAT_TEMPERATURE_FORMATTING = float(os.getenv("GIGACHAT_TEMPERATURE_FORMATTING", "0.3"))
GIGACHAT_MAX_TOKENS_EXTRACTION = int(os.getenv("GIGACHAT_MAX_TOKENS_EXTRACTION", "450"))
GIGACHAT_MAX_TOKENS_FORMATTING = int(os.getenv("GIGACHAT_MAX_TOKENS_FORMATTING", "1500"))