
from observer import NewsEventManager, EmailNotifier, DatabaseLogger
from abstract_factory import NewsFactoryRegistry, NewsFactory, News, Event
from adapter import (
    EventAdapter, RESTAPIEvent, WebSocketEvent, MessageQueueEvent,
    BidirectionalEventAdapter, ExternalNotificationAdapter,
    SlackAPI, TelegramAPI
)

def example_1_basic_observer():
    print("\n" + "=" * 70)
    print("ПРИМЕР 1: БАЗОВОЕ ИСПОЛЬЗОВАНИЕ OBSERVER")
    print("=" * 70)
    
    manager = NewsEventManager()
    
    email = EmailNotifier()
    db = DatabaseLogger()
    
    manager.attach(email)
    manager.attach(db)
    
    event_data = {
        "event": "NEWS_PUBLISHED",
        "title": "Важная новость",
        "content": "Описание новости"
    }
    manager.event_occurred(event_data)
    
    manager.detach(email)
    print("\n📢 После отписки EmailNotifier:")
    manager.event_occurred({"event": "ANOTHER_EVENT"})

def example_2_abstract_factory():
    print("\n" + "=" * 70)
    print("ПРИМЕР 2: ИСПОЛЬЗОВАНИЕ ABSTRACT FACTORY")
    print("=" * 70)
    
    factories = {
        "tech": NewsFactoryRegistry.get_factory("tech"),
        "sport": NewsFactoryRegistry.get_factory("sport"),
        "business": NewsFactoryRegistry.get_factory("business"),
        "politics": NewsFactoryRegistry.get_factory("politics"),
    }
    
    print("\n📚 Создание новостей через фабрики:\n")
    
    news_items = [
        ("tech", "Новый язык программирования", "Python 4.0 выпущен"),
        ("sport", "Олимпиада", "Спортсмены завоевали медали"),
        ("business", "Стартап", "Новая компания получила финансирование"),
        ("politics", "Выборы", "Состоялись президентские выборы"),
    ]
    
    for category, title, content in news_items:
        factory = factories[category]
        news = factory.create_news(title, content)
        print(f"✓ {news.display()}")

def example_3_events_creation():
    print("\n" + "=" * 70)
    print("ПРИМЕР 3: СОЗДАНИЕ СОБЫТИЙ ЧЕРЕЗ ФАБРИКУ")
    print("=" * 70)
    
    factory = NewsFactoryRegistry.get_factory("tech")
    
    news1 = factory.create_news("AI", "Новая модель ИИ")
    news2 = factory.create_news("AI", "Улучшенная модель ИИ с лучшей точностью")
    
    print("\n📋 События:\n")
    
    published_event = factory.create_published_event(news1)
    print(f"✓ Опубликовано: {published_event.get_event_name()}")
    print(f"  Данные: {published_event.serialize()}\n")
    
    updated_event = factory.create_updated_event(news1, news2)
    print(f"✓ Обновлено: {updated_event.get_event_name()}")
    print(f"  Данные: {updated_event.serialize()}\n")
    
    deleted_event = factory.create_deleted_event(news1)
    print(f"✓ Удалено: {deleted_event.get_event_name()}")
    print(f"  Данные: {deleted_event.serialize()}")

def example_4_adapter_different_formats():
    print("\n" + "=" * 70)
    print("ПРИМЕР 4: АДАПТЕР ДЛЯ РАЗЛИЧНЫХ ФОРМАТОВ")
    print("=" * 70)
    
    factory = NewsFactoryRegistry.get_factory("tech")
    news = factory.create_news("Квантовые вычисления", "Новый прорыв в квантовых вычислениях")
    event = factory.create_published_event(news)
    
    print("\n🔌 Отправка события через различные интерфейсы:\n")
    
    adapters = [
        ("REST API", EventAdapter(RESTAPIEvent("https://api.news.com/webhook"))),
        ("WebSocket", EventAdapter(WebSocketEvent("news-stream"))),
        ("Message Queue", EventAdapter(MessageQueueEvent("news-queue"))),
    ]
    
    for name, adapter in adapters:
        print(f"\n{name}:")
        print("-" * 50)
        adapter.adapt_and_send(event)

def example_5_format_conversion():
    print("\n" + "=" * 70)
    print("ПРИМЕР 5: ПРЕОБРАЗОВАНИЕ В РАЗЛИЧНЫЕ ФОРМАТЫ")
    print("=" * 70)
    
    factory = NewsFactoryRegistry.get_factory("business")
    news = factory.create_news("Аукцион", "Проведен международный аукцион")
    event = factory.create_published_event(news)
    event_data = event.serialize()
    
    print("\n🔄 Преобразование события в различные форматы:\n")
    
    print("1. JSON формат:")
    print("-" * 50)
    json_output = BidirectionalEventAdapter.to_json(event_data)
    print(json_output)
    
    print("\n2. CSV формат:")
    print("-" * 50)
    csv_output = BidirectionalEventAdapter.to_csv(event_data)
    print(csv_output)
    
    print("\n3. XML формат:")
    print("-" * 50)
    xml_output = BidirectionalEventAdapter.to_xml(event_data)
    print(xml_output)
    
    print("\n4. Plain Text формат:")
    print("-" * 50)
    text_output = BidirectionalEventAdapter.to_plain_text(event_data)
    print(text_output)

def example_6_custom_callback():
    print("\n" + "=" * 70)
    print("ПРИМЕР 6: ИСПОЛЬЗОВАНИЕ CALLBACK АДАПТЕРА")
    print("=" * 70)
    
    def log_to_file(event_data):
        print(f"   💾 Логирование в файл: {event_data['event']}")
    
    def process_analytics(event_data):
        print(f"   📊 Обработка для аналитики: {event_data}")
    
    factory = NewsFactoryRegistry.get_factory("sport")
    news = factory.create_news("Матч", "Важный спортивный матч состялся")
    event = factory.create_published_event(news)
    
    print("\n🔔 Использование Callback адаптеров:\n")
    
    from adapter import CallbackEvent
    
    file_adapter = EventAdapter(CallbackEvent(log_to_file))
    analytics_adapter = EventAdapter(CallbackEvent(process_analytics))
    
    print("Отправка через file callback:")
    file_adapter.adapt_and_send(event)
    
    print("\nОтправка через analytics callback:")
    analytics_adapter.adapt_and_send(event)

def example_7_external_notifications():
    print("\n" + "=" * 70)
    print("ПРИМЕР 7: ИНТЕГРАЦИЯ С ВНЕШНИМИ СИСТЕМАМИ")
    print("=" * 70)
    
    factory = NewsFactoryRegistry.get_factory("politics")
    news = factory.create_news("Конференция", "Международная конференция прошла успешно")
    event = factory.create_published_event(news)
    
    print("\n📨 Отправка уведомлений через внешние системы:\n")
    
    slack_api = SlackAPI("https://hooks.slack.com/services/XXXXX/YYYYY/ZZZZZ")
    slack_adapter = ExternalNotificationAdapter(slack_api)
    print("Отправка через Slack:")
    slack_adapter.notify(event.serialize())
    
    telegram_api = TelegramAPI(chat_id="987654321", token="telegram_token")
    telegram_adapter = ExternalNotificationAdapter(telegram_api)
    print("\nОтправка через Telegram:")
    telegram_adapter.notify(event.serialize())

def example_8_combined_usage():
    print("\n" + "=" * 70)
    print("ПРИМЕР 8: КОМБИНИРОВАННОЕ ИСПОЛЬЗОВАНИЕ ВСЕХ ПАТТЕРНОВ")
    print("=" * 70)
    
    print("\n🎭 Демонстрация взаимодействия всех паттернов:\n")
    
    event_manager = NewsEventManager()
    email_notifier = EmailNotifier()
    db_logger = DatabaseLogger()
    event_manager.attach(email_notifier)
    event_manager.attach(db_logger)
    
    print("1️⃣ Observer: Подписаны EmailNotifier и DatabaseLogger\n")
    
    factory = NewsFactoryRegistry.get_factory("business")
    news = factory.create_news("IPO", "Компания выходит на биржу")
    event = factory.create_published_event(news)
    
    print("2️⃣ Abstract Factory: Создана новость и событие\n")
    
    print("3️⃣ Adapter: Преобразование в различные форматы\n")
    
    print("📢 Уведомление Observer:")
    event_manager.event_occurred(event.serialize())
    
    print("\n🔄 Отправка через адаптеры:")
    rest_adapter = EventAdapter(RESTAPIEvent("https://api.company.com/events"))
    websocket_adapter = EventAdapter(WebSocketEvent("live-feed"))
    
    rest_adapter.adapt_and_send(event)
    print()
    websocket_adapter.adapt_and_send(event)

def example_9_categories():
    print("\n" + "=" * 70)
    print("ПРИМЕР 9: РАБОТА С РАЗЛИЧНЫМИ КАТЕГОРИЯМИ")
    print("=" * 70)
    
    print("\n📚 Доступные категории новостей:\n")
    
    categories = NewsFactoryRegistry.get_available_categories()
    for i, category in enumerate(categories, 1):
        print(f"{i}. {category.upper()}")
    
    print("\n📰 Пример новостей для каждой категории:\n")
    
    examples = {
        "tech": ("Искусственный интеллект", "OpenAI представила GPT-5"),
        "sport": ("Мировой чемпионат", "Финальный матч чемпионата мира"),
        "business": ("Слияние компаний", "Две крупные корпорации объединяются"),
        "politics": ("Новый закон", "Парламент принял важное законодательство"),
    }
    
    for category, (title, content) in examples.items():
        factory = NewsFactoryRegistry.get_factory(category)
        news = factory.create_news(title, content)
        print(f"✓ {news.display()}")

def example_10_error_handling():
    print("\n" + "=" * 70)
    print("ПРИМЕР 10: ОБРАБОТКА ОШИБОК")
    print("=" * 70)
    
    print("\n⚠️ Попытка создать новость неизвестной категории:\n")
    
    try:
        factory = NewsFactoryRegistry.get_factory("unknown_category")
    except ValueError as e:
        print(f"❌ Ошибка: {e}")
    
    print("\n✅ Обработка ошибки успешно завершена")
    print("\n📚 Используйте одну из доступных категорий:")
    print(f"   {', '.join(NewsFactoryRegistry.get_available_categories())}")

def main():
    print("\n")
    print("=" * 70)
    print(" " * 15 + "ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ СИСТЕМЫ УПРАВЛЕНИЯ")
    print(" " * 10 + "ABSTRACT FACTORY + OBSERVER + ADAPTER")
    print("=" * 70)
    
    example_1_basic_observer()
    example_2_abstract_factory()
    example_3_events_creation()
    example_4_adapter_different_formats()
    example_5_format_conversion()
    example_6_custom_callback()
    example_7_external_notifications()
    example_8_combined_usage()
    example_9_categories()
    example_10_error_handling()
    
    print("\n" + "=" * 70)
    print("✅ ВСЕ ПРИМЕРЫ ЗАВЕРШЕНЫ")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
