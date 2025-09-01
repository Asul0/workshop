import requests
import logging
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from fake_useragent import UserAgent

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class ConsultantParser:
    BASE_URL = 'https://www.consultant.ru'
    NEWS_URL = 'https://www.consultant.ru/legalnews/'

    def __init__(self):
        self.session = requests.Session()
        ua = UserAgent()
        self.session.headers.update({
            'User-Agent': ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })

    def get_latest_news_links(self, count=3):
        """Получает список последних новостей с главной страницы"""
        try:
            logging.info(f"Загружаем главную страницу: {self.NEWS_URL}")
            response = self.session.get(self.NEWS_URL, timeout=10)
            response.raise_for_status()
            
            logging.info("Страница загружена, начинаем парсинг")
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # ПРАВИЛЬНЫЙ СЕЛЕКТОР для новостей
            news_items = soup.select('div.listing-news__item')
            
            if not news_items:
                logging.error("Не найдено ни одной новости с селектором 'div.listing-news__item'")
                # Сохраним HTML для отладки
                with open('debug_page.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                logging.error("HTML страницы сохранен в debug_page.html")
                return []
            
            logging.info(f"Найдено {len(news_items)} новостей")
            
            news_list = []
            for i, item in enumerate(news_items[:count]):
                # ПРАВИЛЬНЫЙ СЕЛЕКТОР для ссылки
                link_tag = item.find('a', class_='listing-news__item-title')
                if link_tag:
                    title = link_tag.get_text(strip=True)
                    relative_url = link_tag.get('href')
                    if relative_url:
                        full_url = urljoin(self.BASE_URL, relative_url)
                        news_list.append({
                            'title': title,
                            'url': full_url
                        })
                        logging.info(f"Найдена новость {i+1}: {title}")
                else:
                    logging.warning(f"Не найдена ссылка в элементе {i+1}")
            
            return news_list

        except Exception as e:
            logging.error(f"Ошибка при получении списка новостей: {e}")
            return []

    def get_news_text(self, url):
        """Получает полный текст новости по URL"""
        try:
            logging.info(f"Загружаем страницу новости: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Селектор для текста новости (остается прежним)
            text_block = soup.find('div', class_='news-page__text')
            
            if text_block:
                text = text_block.get_text(separator='\n', strip=True)
                logging.info(f"Текст новости получен, длина: {len(text)} символов")
                return text
            else:
                logging.warning("Текст новости не найден. Пробуем альтернативные селекторы...")
                
                # Альтернативные селекторы
                alternative_selectors = [
                    'div.news-page__text',
                    'article',
                    'div.content',
                    'div.document'
                ]
                
                for selector in alternative_selectors:
                    text_block = soup.find('div', class_=selector) if '.' in selector else soup.find(selector)
                    if text_block:
                        text = text_block.get_text(separator='\n', strip=True)
                        logging.info(f"Текст найден с альтернативным селектором: {selector}")
                        return text
                
                logging.warning("Текст не найден ни с одним селектором")
                return "Текст новости не найден"

        except Exception as e:
            logging.error(f"Ошибка при получении текста новости: {e}")
            return ""

    def get_three_latest_news_with_text(self):
        """Основная функция: получает 3 последние новости с полным текстом"""
        logging.info("Начинаем получение 3 последних новостей")
        news_links = self.get_latest_news_links(3)
        
        if not news_links:
            logging.error("Не удалось получить список новостей")
            return []
        
        result = []
        for i, news in enumerate(news_links, 1):
            logging.info(f"Обрабатываем новость {i}: {news['title']}")
            text = self.get_news_text(news['url'])
            result.append({
                'title': news['title'],
                'url': news['url'],
                'text': text
            })
        
        return result

# Для тестирования парсера отдельно
if __name__ == "__main__":
    parser = ConsultantParser()
    news = parser.get_three_latest_news_with_text()
    for item in news:
        print(f"Title: {item['title']}\nURL: {item['url']}\nText: {item['text'][:200]}...\n")