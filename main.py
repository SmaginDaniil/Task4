from observer import (
    NewsEventManager, EmailNotifier, DatabaseLogger, 
    SMSNotifier, SlackNotifier, AnalyticsCollector
)
from abstract_factory import NewsFactoryRegistry
from adapter import (
    EventAdapter, RESTAPIEvent, WebSocketEvent, MessageQueueEvent,
    XMLEvent, CallbackEvent, ExternalNotificationAdapter,
    SlackAPI, TelegramAPI, BidirectionalEventAdapter
)

class NewsManagementSystem:
    def __init__(self):
        self.event_manager = NewsEventManager()
        self.event_adapters = []
    
    def setup_observers(self, enable_email=True, enable_sms=False, 
                       enable_slack=True, enable_db=True, enable_analytics=True):
        print("=" * 60)
        print("⚙️ КОНФИГУРАЦИЯ НАБЛЮДАТЕЛЕЙ")
        print("=" * 60)
        
        if enable_email:
            self.event_manager.attach(EmailNotifier())
        if enable_sms:
            self.event_manager.attach(SMSNotifier())
        if enable_slack:
            self.event_manager.attach(SlackNotifier())
        if enable_db:
            self.event_manager.attach(DatabaseLogger())
        if enable_analytics:
            self.event_manager.attach(AnalyticsCollector())
    
    def setup_external_adapters(self):
        print("\n" + "=" * 60)
        print("🔌 КОНФИГУРАЦИЯ ВНЕШНИХ ИНТЕРФЕЙСОВ")
        print("=" * 60)
        
        rest_api = RESTAPIEvent("https://api.news.com/events")
        self.event_adapters.append(("REST API", EventAdapter(rest_api)))
        
        websocket = WebSocketEvent("news-updates")
        self.event_adapters.append(("WebSocket", EventAdapter(websocket)))
        
        mq = MessageQueueEvent("news-events-queue")
        self.event_adapters.append(("Message Queue", EventAdapter(mq)))
    
    def publish_news(self, category: str, title: str, content: str):
        print("\n" + "=" * 60)
        print(f"📝 ПУБЛИКАЦИЯ НОВОСТИ")
        print("=" * 60)
        
        try:
            factory = NewsFactoryRegistry.get_factory(category)
            
            news = factory.create_news(title, content)
            print(f"✓ Создана новость: {news.display()}")
            
            event = factory.create_published_event(news)
            print(f"✓ Создано событие: {event.get_event_name()}")
            
            print("\n📢 Уведомление подписчиков:")
            self.event_manager.event_occurred(event.serialize())
            
            print("\n🔄 Отправка через внешние интерфейсы:")
            for adapter_name, adapter in self.event_adapters:
                print(f"\n> {adapter_name}:")
                adapter.adapt_and_send(event)
            
            return news, event
        
        except ValueError as e:
            print(f"❌ Ошибка: {e}")
            return None, None
    
    def update_news(self, category: str, old_title: str, old_content: str,
                   new_title: str, new_content: str):
        print("\n" + "=" * 60)
        print(f"✏️ ОБНОВЛЕНИЕ НОВОСТИ")
        print("=" * 60)
        
        try:
            factory = NewsFactoryRegistry.get_factory(category)
            
            old_news = factory.create_news(old_title, old_content)
            new_news = factory.create_news(new_title, new_content)
            
            print(f"✓ Старая новость: {old_news.display()}")
            print(f"✓ Новая новость: {new_news.display()}")
            
            event = factory.create_updated_event(old_news, new_news)
            print(f"✓ Создано событие: {event.get_event_name()}")
            
            print("\n📢 Уведомление подписчиков:")
            self.event_manager.event_occurred(event.serialize())
            
            print("\n🔄 Отправка через внешние интерфейсы:")
            for adapter_name, adapter in self.event_adapters:
                print(f"\n> {adapter_name}:")
                adapter.adapt_and_send(event)
        
        except ValueError as e:
            print(f"❌ Ошибка: {e}")
    
    def delete_news(self, category: str, title: str, content: str):
        print("\n" + "=" * 60)
        print(f"🗑️ УДАЛЕНИЕ НОВОСТИ")
        print("=" * 60)
        
        try:
            factory = NewsFactoryRegistry.get_factory(category)
            news = factory.create_news(title, content)
            
            print(f"✓ Удаляемая новость: {news.display()}")
            
            event = factory.create_deleted_event(news)
            print(f"✓ Создано событие: {event.get_event_name()}")
            
            print("\n📢 Уведомление подписчиков:")
            self.event_manager.event_occurred(event.serialize())
            
            print("\n🔄 Отправка через внешние интерфейсы:")
            for adapter_name, adapter in self.event_adapters:
                print(f"\n> {adapter_name}:")
                adapter.adapt_and_send(event)
        
        except ValueError as e:
            print(f"❌ Ошибка: {e}")
    
    def demonstrate_format_conversion(self, category: str, title: str, content: str):
        print("\n" + "=" * 60)
        print(f"🔄 ПРЕОБРАЗОВАНИЕ В РАЗЛИЧНЫЕ ФОРМАТЫ")
        print("=" * 60)
        
        try:
            factory = NewsFactoryRegistry.get_factory(category)
            news = factory.create_news(title, content)
            event = factory.create_published_event(news)
            event_data = event.serialize()
            
            print("\n1️⃣ JSON формат:")
            print(BidirectionalEventAdapter.to_json(event_data))
            
            print("\n2️⃣ CSV формат:")
            print(BidirectionalEventAdapter.to_csv(event_data))
            
            print("\n3️⃣ XML формат:")
            print(BidirectionalEventAdapter.to_xml(event_data))
            
            print("\n4️⃣ Plain Text формат:")
            print(BidirectionalEventAdapter.to_plain_text(event_data))
        
        except ValueError as e:
            print(f"❌ Ошибка: {e}")

def main():
    
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "СИСТЕМА УПРАВЛЕНИЯ НОВОСТЯМИ" + " " * 20 + "║")
    print("║" + " " * 5 + "Abstract Factory + Observer + Adapter" + " " * 15 + "║")
    print("╚" + "=" * 58 + "╝")
    
    news_system = NewsManagementSystem()
    
    news_system.setup_observers(enable_email=True, enable_db=True, 
                               enable_slack=True, enable_analytics=True)
    
    news_system.setup_external_adapters()
    
    print("\n" + "=" * 60)
    print("📚 ДОСТУПНЫЕ КАТЕГОРИИ НОВОСТЕЙ:")
    print("=" * 60)
    categories = NewsFactoryRegistry.get_available_categories()
    for cat in categories:
        print(f"  • {cat}")
    
    
    news_system.publish_news(
        "tech",
        "Квантовый компьютер",
        "IBM представила новый квантовый компьютер с 1000+ кубитов"
    )
    
    news_system.publish_news(
        "sport",
        "Чемпионат мира",
        "Команда выиграла золотую медаль"
    )
    
    news_system.publish_news(
        "business",
        "IPO стартапа",
        "Новый стартап выходит на биржу с оценкой $1 млрд"
    )
    
    news_system.publish_news(
        "politics",
        "Новый закон",
        "Парламент принял важное законодательство"
    )
    
    news_system.update_news(
        "tech",
        "Квантовый компьютер",
        "IBM представила новый квантовый компьютер с 1000+ кубитов",
        "Квантовый компьютер (обновление)",
        "IBM официально представила квантовый компьютер с поддержкой алгоритмов коррекции ошибок"
    )
    
    news_system.delete_news(
        "sport",
        "Чемпионат мира",
        "Команда выиграла золотую медаль"
    )
    
    news_system.demonstrate_format_conversion(
        "business",
        "Новое мобильное приложение",
        "Компания запустила революционное приложение"
    )
    
    print("\n" + "=" * 60)
    print("🔌 ДОПОЛНИТЕЛЬНЫЙ ПРИМЕР: XML ИНТЕРФЕЙС")
    print("=" * 60)
    
    factory = NewsFactoryRegistry.get_factory("tech")
    news = factory.create_news(
        "Искусственный интеллект",
        "Новая версия GPT представлена"
    )
    event = factory.create_published_event(news)
    
    xml_adapter = EventAdapter(XMLEvent("https://legacy.system.com/xml"))
    print("\nОтправка события в XML формате:")
    xml_adapter.adapt_and_send(event)
    
    print("\n" + "=" * 60)
    print("🔌 ДОПОЛНИТЕЛЬНЫЙ ПРИМЕР: CALLBACK ИНТЕРФЕЙС")
    print("=" * 60)
    
    def custom_callback(event_data):
        print(f"   ▶ Кастомный обработчик получил: {event_data['event']}")
    
    callback_adapter = EventAdapter(CallbackEvent(custom_callback))
    print("\nОтправка события через callback:")
    callback_adapter.adapt_and_send(event)
    
    print("\n" + "=" * 60)
    print("📨 ДОПОЛНИТЕЛЬНЫЙ ПРИМЕР: ИНТЕГРАЦИЯ С ВНЕШНИМИ СИСТЕМАМИ")
    print("=" * 60)
    
    slack_api = SlackAPI("https://hooks.slack.com/services/XXX/YYY/ZZZ")
    notif_adapter = ExternalNotificationAdapter(slack_api)
    print("\nОтправка уведомления через Slack:")
    notif_adapter.notify(event.serialize())
    
    telegram_api = TelegramAPI(chat_id="123456789", token="token_xyz")
    notif_adapter_telegram = ExternalNotificationAdapter(telegram_api)
    print("\nОтправка уведомления через Telegram:")
    notif_adapter_telegram.notify(event.serialize())
    
    print("\n" + "=" * 60)
    print("✅ ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
    print("=" * 60)

if __name__ == "__main__":
    main()
