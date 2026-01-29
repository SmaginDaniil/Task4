from abc import ABC, abstractmethod
from typing import Dict, Any
from datetime import datetime

class News(ABC):
    @abstractmethod
    def get_content(self) -> str:
        pass
    
    @abstractmethod
    def get_type(self) -> str:
        pass
    
    def display(self) -> str:
        return f"[{self.get_type()}] {self.get_content()}"

class Event(ABC):
    @abstractmethod
    def get_event_name(self) -> str:
        pass
    
    @abstractmethod
    def serialize(self) -> Dict[str, Any]:
        pass

class TechNews(News):
    def __init__(self, title: str, content: str):
        self.title = title
        self.content = content
    
    def get_content(self) -> str:
        return f"{self.title}: {self.content}"
    
    def get_type(self) -> str:
        return "🔬 Технология"

class SportNews(News):
    def __init__(self, title: str, content: str):
        self.title = title
        self.content = content
    
    def get_content(self) -> str:
        return f"{self.title}: {self.content}"
    
    def get_type(self) -> str:
        return "⚽ Спорт"

class BusinessNews(News):
    def __init__(self, title: str, content: str):
        self.title = title
        self.content = content
    
    def get_content(self) -> str:
        return f"{self.title}: {self.content}"
    
    def get_type(self) -> str:
        return "💼 Бизнес"

class PoliticsNews(News):
    def __init__(self, title: str, content: str):
        self.title = title
        self.content = content
    
    def get_content(self) -> str:
        return f"{self.title}: {self.content}"
    
    def get_type(self) -> str:
        return "🏛️ Политика"

class NewsPublishedEvent(Event):
    def __init__(self, news: News):
        self.news = news
        self.timestamp = datetime.now()
    
    def get_event_name(self) -> str:
        return "NEWS_PUBLISHED"
    
    def serialize(self) -> Dict[str, Any]:
        return {
            "event": self.get_event_name(),
            "news": self.news.display(),
            "timestamp": self.timestamp.isoformat()
        }

class NewsUpdatedEvent(Event):
    def __init__(self, old_news: News, new_news: News):
        self.old_news = old_news
        self.new_news = new_news
        self.timestamp = datetime.now()
    
    def get_event_name(self) -> str:
        return "NEWS_UPDATED"
    
    def serialize(self) -> Dict[str, Any]:
        return {
            "event": self.get_event_name(),
            "old_news": self.old_news.display(),
            "new_news": self.new_news.display(),
            "timestamp": self.timestamp.isoformat()
        }

class NewsDeletedEvent(Event):
    def __init__(self, news: News):
        self.news = news
        self.timestamp = datetime.now()
    
    def get_event_name(self) -> str:
        return "NEWS_DELETED"
    
    def serialize(self) -> Dict[str, Any]:
        return {
            "event": self.get_event_name(),
            "news": self.news.display(),
            "timestamp": self.timestamp.isoformat()
        }

class NewsFactory(ABC):
    @abstractmethod
    def create_news(self, title: str, content: str) -> News:
        pass
    
    @abstractmethod
    def create_published_event(self, news: News) -> Event:
        pass
    
    @abstractmethod
    def create_updated_event(self, old_news: News, new_news: News) -> Event:
        pass
    
    @abstractmethod
    def create_deleted_event(self, news: News) -> Event:
        pass

class TechNewsFactory(NewsFactory):
    def create_news(self, title: str, content: str) -> News:
        return TechNews(title, content)
    
    def create_published_event(self, news: News) -> Event:
        return NewsPublishedEvent(news)
    
    def create_updated_event(self, old_news: News, new_news: News) -> Event:
        return NewsUpdatedEvent(old_news, new_news)
    
    def create_deleted_event(self, news: News) -> Event:
        return NewsDeletedEvent(news)

class SportNewsFactory(NewsFactory):
    def create_news(self, title: str, content: str) -> News:
        return SportNews(title, content)
    
    def create_published_event(self, news: News) -> Event:
        return NewsPublishedEvent(news)
    
    def create_updated_event(self, old_news: News, new_news: News) -> Event:
        return NewsUpdatedEvent(old_news, new_news)
    
    def create_deleted_event(self, news: News) -> Event:
        return NewsDeletedEvent(news)

class BusinessNewsFactory(NewsFactory):
    def create_news(self, title: str, content: str) -> News:
        return BusinessNews(title, content)
    
    def create_published_event(self, news: News) -> Event:
        return NewsPublishedEvent(news)
    
    def create_updated_event(self, old_news: News, new_news: News) -> Event:
        return NewsUpdatedEvent(old_news, new_news)
    
    def create_deleted_event(self, news: News) -> Event:
        return NewsDeletedEvent(news)

class PoliticsNewsFactory(NewsFactory):
    def create_news(self, title: str, content: str) -> News:
        return PoliticsNews(title, content)
    
    def create_published_event(self, news: News) -> Event:
        return NewsPublishedEvent(news)
    
    def create_updated_event(self, old_news: News, new_news: News) -> Event:
        return NewsUpdatedEvent(old_news, new_news)
    
    def create_deleted_event(self, news: News) -> Event:
        return NewsDeletedEvent(news)

class NewsFactoryRegistry:
    _factories = {
        "tech": TechNewsFactory(),
        "sport": SportNewsFactory(),
        "business": BusinessNewsFactory(),
        "politics": PoliticsNewsFactory(),
    }
    
    @classmethod
    def get_factory(cls, category: str) -> NewsFactory:
        factory = cls._factories.get(category.lower())
        if factory is None:
            raise ValueError(f"Неизвестная категория: {category}")
        return factory
    
    @classmethod
    def get_available_categories(cls) -> list:
        return list(cls._factories.keys())
