import logging
from typing import Dict, Any, List
from parser import ConsultantParser
from llm_agent import GigaChatConsultant

logger = logging.getLogger(__name__)

class DialogueManager:
    def __init__(self):
        self.parser = ConsultantParser()
        self.consultant = GigaChatConsultant()
        # Хранилище контекста диалога для каждого пользователя
        self.user_contexts: Dict[str, Dict[str, Any]] = {}
        
    def _get_user_context(self, user_id: str) -> Dict[str, Any]:
        """Получает или создает контекст для пользователя"""
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = {
                "history": [],  # История сообщений
                "last_news": None,  # Последние полученные новости
                "state": "default"  # Текущее состояние диалога
            }
        return self.user_contexts[user_id]
    
    def _update_user_context(self, user_id: str, **kwargs):
        """Обновляет контекст пользователя"""
        context = self._get_user_context(user_id)
        for key, value in kwargs.items():
            context[key] = value
            
    def _add_to_history(self, user_id: str, role: str, content: str):
        """Добавляет сообщение в историю диалога"""
        context = self._get_user_context(user_id)
        context["history"].append({"role": role, "content": content})
        # Ограничиваем историю последними 10 сообщениями для экономии памяти
        if len(context["history"]) > 10:
            context["history"] = context["history"][-10:]
    
    async def handle_message(self, user_id: str, user_message: str) -> str:
        """Обрабатывает входящее сообщение от пользователя"""
        try:
            # Добавляем сообщение пользователя в историю
            self._add_to_history(user_id, "user", user_message)
            
            # Определяем намерение пользователя
            user_message_lower = user_message.lower().strip()
            
            if user_message_lower in ["/start", "start", "привет", "здравствуйте", "начать"]:
                response = self._handle_start()
            elif user_message_lower in ["/news", "news", "новости", "покажи новости", "актуальные новости"]:
                response = await self._handle_news_request(user_id)
            elif "еще" in user_message_lower or "другие новости" in user_message_lower:
                response = await self._handle_more_news(user_id)
            elif "подробнее" in user_message_lower or "детали" in user_message_lower:
                response = await self._handle_details_request(user_id, user_message)
            else:
                # Общий запрос - отправляем в LLM для обработки
                response = await self._handle_general_query(user_id, user_message)
            
            # Добавляем ответ бота в историю
            self._add_to_history(user_id, "assistant", response)
            
            return response
            
        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения от пользователя {user_id}: {e}", exc_info=True)
            error_response = "Извините, произошла ошибка при обработке вашего запроса. Попробуйте позже."
            self._add_to_history(user_id, "assistant", error_response)
            return error_response
    
    def _handle_start(self) -> str:
        """Обрабатывает команду начала диалога"""
        return (
            "👋 Здравствуйте! Я ваш эксперт-консультант по последним новостям законодательства.\n\n"
            "Я могу:\n"
            "• Показать последние новости с сайта КонсультантПлюс\n"
            "• Проанализировать их с точки зрения влияния на бизнес\n"
            "• Ответить на вопросы по конкретным новостям\n\n"
            "Для начала работы просто отправьте команду /news"
        )
    
    async def _handle_news_request(self, user_id: str) -> str:
        """Обрабатывает запрос на получение новостей"""
        try:
            # Уведомляем о начале процесса
            progress_message = "🔍 Ищу последние новости на сайте КонсультантПлюс..."
            
            # Получаем новости
            news = self.parser.get_three_latest_news_with_text()
            
            if not news:
                return "❌ Не удалось получить новости. Попробуйте повторить запрос позже."
            
            # Сохраняем новости в контекст пользователя
            self._update_user_context(user_id, last_news=news)
            
            # Получаем анализ от GigaChat
            analysis_progress = "\n\n🧠 Анализирую новости с помощью ИИ..."
            analysis = self.consultant.analyze_news(news)
            
            # Формируем полный ответ
            response = (
                f"{progress_message}{analysis_progress}\n\n"
                f"📰 *Анализ последних новостей:*\n\n"
                f"{analysis}\n\n"
                f"🔗 *Оригинальные новости:*\n"
            )
            
            for i, item in enumerate(news, 1):
                response += f"{i}. [{item['title']}]({item['url']})\n"
            
            response += "\nХотите узнать больше по какой-то из новостей? Или получить другие актуальные новости?"
            
            return response
            
        except Exception as e:
            logger.error(f"Ошибка при обработке запроса новостей для пользователя {user_id}: {e}", exc_info=True)
            return "❌ Произошла ошибка при получении и анализе новостей. Попробуйте позже."
    
    async def _handle_more_news(self, user_id: str) -> str:
        """Обрабатывает запрос на дополнительные новости"""
        return await self._handle_news_request(user_id)
    
    async def _handle_details_request(self, user_id: str, user_message: str) -> str:
        """Обрабатывает запрос на детали по новостям"""
        context = self._get_user_context(user_id)
        last_news = context.get("last_news")
        
        if not last_news:
            return "У меня пока нет сохраненных новостей для анализа. Отправьте команду /news для получения актуальных новостей."
        
        try:
            # Создаем промпт для получения деталей
            news_summary = "\n\n".join([
                f"Новость {i}: {item['title']}\nКраткое содержание: {item['text'][:300]}..."
                for i, item in enumerate(last_news, 1)
            ])
            
            system_prompt = (
                "Вы эксперт-консультант по законодательству. Пользователь просит дополнительные детали "
                "по ранее предоставленным новостям. Дайте развернутый ответ, опираясь на информацию из новостей."
            )
            
            user_prompt = (
                f"Ранее я предоставил следующие новости:\n{news_summary}\n\n"
                f"Пользователь запросил дополнительные детали: {user_message}\n\n"
                "Пожалуйста, дайте развернутый ответ, ссылаясь на конкретные новости и их содержание."
            )
            
            detailed_response = self.consultant.get_detailed_answer(system_prompt, user_prompt)
            
            return f"📋 *Дополнительная информация:*\n\n{detailed_response}"
            
        except Exception as e:
            logger.error(f"Ошибка при получении деталей для пользователя {user_id}: {e}", exc_info=True)
            return "❌ Произошла ошибка при получении дополнительной информации. Попробуйте переформулировать запрос."
    
    async def _handle_general_query(self, user_id: str, user_message: str) -> str:
        """Обрабатывает общий запрос пользователя"""
        context = self._get_user_context(user_id)
        last_news = context.get("last_news")
        
        try:
            # Подготавливаем контекст для LLM
            context_text = ""
            if last_news:
                context_text = "\n\n".join([
                    f"Новость {i}: {item['title']}\nСодержание: {item['text'][:500]}..."
                    for i, item in enumerate(last_news, 1)
                ])
            
            system_prompt = (
                "Вы эксперт-консультант по законодательству и бизнес-новостям. "
                "Отвечайте на вопросы пользователя, опираясь на предоставленный контекст новостей. "
                "Если вопрос не связан с новостями, вежливо объясните, что вы специализируетесь на анализе "
                "юридических и бизнес-новостей, и предложите получить актуальные новости командой /news."
            )
            
            user_prompt = (
                f"Контекст последних новостей:\n{context_text}\n\n"
                f"Вопрос пользователя: {user_message}"
            )
            
            response = self.consultant.get_detailed_answer(system_prompt, user_prompt)
            
            return response
            
        except Exception as e:
            logger.error(f"Ошибка при обработке общего запроса от пользователя {user_id}: {e}", exc_info=True)
            return "❌ Произошла ошибка при обработке вашего запроса. Попробуйте переформулировать вопрос или получить свежие новости командой /news."