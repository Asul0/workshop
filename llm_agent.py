from langchain_gigachat import GigaChat
from langchain_core.messages import SystemMessage, HumanMessage
import logging
from typing import List, Dict, Any
from config import (
    GIGACHAT_CREDENTIALS,
    GIGACHAT_SCOPE,
    GIGACHAT_VERIFY_SSL_CERTS,
    GIGACHAT_MODEL,
    GIGACHAT_TIMEOUT,
    GIGACHAT_PROFANITY_CHECK,
    GIGACHAT_TEMPERATURE_FORMATTING,
    GIGACHAT_MAX_TOKENS_FORMATTING
)

logger = logging.getLogger(__name__)

class GigaChatConsultant:
    def __init__(self):
        self.client = GigaChat(
            credentials=GIGACHAT_CREDENTIALS,
            scope=GIGACHAT_SCOPE,
            verify_ssl_certs=GIGACHAT_VERIFY_SSL_CERTS,
            model=GIGACHAT_MODEL,
            timeout=GIGACHAT_TIMEOUT,
            profanity_check=GIGACHAT_PROFANITY_CHECK,
            temperature=GIGACHAT_TEMPERATURE_FORMATTING,
            max_tokens=GIGACHAT_MAX_TOKENS_FORMATTING,
        )
        
    def analyze_news(self, news_list: List[Dict[str, Any]]) -> str:
        """
        Анализирует список новостей и предоставляет экспертное заключение.
        
        Args:
            news_list: Список словарей с ключами 'title', 'url', 'text'
            
        Returns:
            Отформатированная строка с анализом новостей
        """
        if not news_list:
            return "Не удалось получить новости для анализа."
            
        # Подготавливаем текст для отправки в LLM
        news_texts = []
        for i, news in enumerate(news_list, 1):
            # Ограничиваем длину текста для экономии токенов
            text_preview = news['text'][:1500] + "..." if len(news['text']) > 1500 else news['text']
            news_texts.append(
                f"Новость {i}:\n"
                f"Заголовок: {news['title']}\n"
                f"Ссылка: {news['url']}\n"
                f"Текст: {text_preview}"
            )
        
        combined_text = "\n\n".join(news_texts)
        
        # Создаем промпт для консультанта
        system_prompt = (
            "Ты - эксперт-консультант по законодательству и бизнес-новостям. "
            "Твоя задача - проанализировать предоставленные новости и дать краткое, структурированное резюме. "
            "Выдели ключевые факты, возможные последствия для бизнеса и юридические аспекты. "
            "Отвечай четко и по делу, избегай лишних формальностей. "
            "Если в новостях есть ссылки на нормативные акты или изменения в законодательстве, обязательно укажи это. "
            "Ответ должен быть полезным для юристов, бухгалтеров и руководителей компаний."
        )
        
        user_prompt = (
            "Проанализируй следующие 3 последние новости с сайта КонсультантПлюс и предоставь экспертное резюме:\n\n"
            f"{combined_text}\n\n"
            "Пожалуйста, предоставь анализ в следующем формате:\n"
            "1. Краткое резюме каждой новости (1-2 предложения)\n"
            "2. Общие темы и тренды\n"
            "3. Потенциальное влияние на бизнес и законодательство\n"
            "4. Рекомендации для специалистов (юристов, бухгалтеров, руководителей)"
        )
        
        try:
            logger.info("Отправляем запрос к GigaChat для анализа новостей")
            response = self.client.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            logger.info("Получен ответ от GigaChat")
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"Ошибка при обращении к GigaChat: {e}", exc_info=True)
            return f"Произошла ошибка при анализе новостей: {str(e)}"
    
    def get_detailed_answer(self, system_prompt: str, user_prompt: str) -> str:
        """
        Получает развернутый ответ от GigaChat на основе системы и пользовательского промпта.
        
        Args:
            system_prompt: Системный промпт для модели
            user_prompt: Пользовательский запрос
            
        Returns:
            Ответ модели
        """
        try:
            logger.info("Отправляем запрос к GigaChat для получения детального ответа")
            response = self.client.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            
            logger.info("Получен детальный ответ от GigaChat")
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"Ошибка при обращении к GigaChat для детального ответа: {e}", exc_info=True)
            return f"Произошла ошибка при формировании ответа: {str(e)}"

# Для тестирования агента отдельно
if __name__ == "__main__":
    # Пример использования
    agent = GigaChatConsultant()
    
    # Имитация данных новостей
    test_news = [
        {
            "title": "Тестовая новость 1",
            "url": "https://www.consultant.ru/test1",
            "text": "Текст первой тестовой новости о важных изменениях в законодательстве..."
        },
        {
            "title": "Тестовая новость 2",
            "url": "https://www.consultant.ru/test2",
            "text": "Текст второй тестовой новости о новых правилах ведения бизнеса..."
        }
    ]
    
    # analysis = agent.analyze_news(test_news)
    # print(analysis)