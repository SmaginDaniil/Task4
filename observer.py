from abc import ABC, abstractmethod
from typing import List, Any
from datetime import datetime

class Observer(ABC):
    @abstractmethod
    def update(self, event_data: Any) -> None:
        pass

class Subject(ABC):
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer) -> None:
        if observer not in self._observers:
            self._observers.append(observer)
            print(f"✓ Наблюдатель {observer.__class__.__name__} подписался")
    
    def detach(self, observer: Observer) -> None:
        if observer in self._observers:
            self._observers.remove(observer)
            print(f"✗ Наблюдатель {observer.__class__.__name__} отписался")
    
    def notify(self, event_data: Any) -> None:
        for observer in self._observers:
            observer.update(event_data)

class NewsEventManager(Subject):
    def __init__(self):
        super().__init__()
        self._latest_event = None
    
    def event_occurred(self, event_data: Any) -> None:
        print(f"\n📢 Событие произошло: {event_data}")
        self._latest_event = event_data
        self.notify(event_data)
    
    def get_latest_event(self) -> Any:
        return self._latest_event

class EmailNotifier(Observer):
    def update(self, event_data: Any) -> None:
        print(f"📧 EmailNotifier: Отправка письма с новостью - {event_data}")

class DatabaseLogger(Observer):
    def update(self, event_data: Any) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"💾 DatabaseLogger: Запись в БД [{timestamp}] - {event_data}")

class SMSNotifier(Observer):
    def update(self, event_data: Any) -> None:
        print(f"📱 SMSNotifier: Отправка SMS - {event_data}")

class SlackNotifier(Observer):
    def update(self, event_data: Any) -> None:
        print(f"💬 SlackNotifier: Отправка в Slack - {event_data}")

class AnalyticsCollector(Observer):
    def __init__(self):
        self.events_count = 0
    
    def update(self, event_data: Any) -> None:
        self.events_count += 1
        print(f"📊 AnalyticsCollector: Событие #{self.events_count} - {event_data}")
