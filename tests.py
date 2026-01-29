
import unittest
from io import StringIO
import sys

from observer import (
    NewsEventManager, Observer, Subject, EmailNotifier,
    DatabaseLogger, SMSNotifier, SlackNotifier, AnalyticsCollector
)
from abstract_factory import (
    NewsFactoryRegistry, TechNews, SportNews, BusinessNews,
    PoliticsNews, NewsPublishedEvent, NewsUpdatedEvent, NewsDeletedEvent
)
from adapter import (
    EventAdapter, RESTAPIEvent, WebSocketEvent, MessageQueueEvent,
    XMLEvent, BidirectionalEventAdapter, ExternalNotificationAdapter,
    SlackAPI, TelegramAPI
)

class TestObserverPattern(unittest.TestCase):
    
    def setUp(self):
        self.manager = NewsEventManager()
        self.notifier = EmailNotifier()
    
    def test_attach_observer(self):
        self.assertEqual(len(self.manager._observers), 0)
        self.manager.attach(self.notifier)
        self.assertEqual(len(self.manager._observers), 1)
        self.assertIn(self.notifier, self.manager._observers)
    
    def test_detach_observer(self):
        self.manager.attach(self.notifier)
        self.assertEqual(len(self.manager._observers), 1)
        self.manager.detach(self.notifier)
        self.assertEqual(len(self.manager._observers), 0)
    
    def test_attach_duplicate_observer(self):
        self.manager.attach(self.notifier)
        self.manager.attach(self.notifier)
        self.assertEqual(len(self.manager._observers), 1)
    
    def test_notify_observers(self):
        class MockObserver(Observer):
            def __init__(self):
                self.updated = False
                self.data = None
            
            def update(self, event_data):
                self.updated = True
                self.data = event_data
        
        mock_observer = MockObserver()
        self.manager.attach(mock_observer)
        
        test_data = {"event": "TEST", "data": "test_value"}
        self.manager.notify(test_data)
        
        self.assertTrue(mock_observer.updated)
        self.assertEqual(mock_observer.data, test_data)
    
    def test_event_manager_stores_latest_event(self):
        test_event = {"event": "TEST"}
        self.manager.event_occurred(test_event)
        self.assertEqual(self.manager.get_latest_event(), test_event)
    
    def test_multiple_observers(self):
        observers = [EmailNotifier(), DatabaseLogger(), SMSNotifier()]
        for observer in observers:
            self.manager.attach(observer)
        
        self.assertEqual(len(self.manager._observers), 3)
    
    def test_analytics_collector_counts_events(self):
        collector = AnalyticsCollector()
        self.manager.attach(collector)
        
        self.manager.event_occurred({"event": "E1"})
        self.manager.event_occurred({"event": "E2"})
        self.manager.event_occurred({"event": "E3"})
        
        self.assertEqual(collector.events_count, 3)

class TestAbstractFactoryPattern(unittest.TestCase):
    
    def test_get_factory_tech(self):
        factory = NewsFactoryRegistry.get_factory("tech")
        self.assertIsNotNone(factory)
    
    def test_get_factory_all_categories(self):
        categories = NewsFactoryRegistry.get_available_categories()
        for category in categories:
            factory = NewsFactoryRegistry.get_factory(category)
            self.assertIsNotNone(factory)
    
    def test_get_invalid_category(self):
        with self.assertRaises(ValueError):
            NewsFactoryRegistry.get_factory("invalid_category")
    
    def test_create_tech_news(self):
        factory = NewsFactoryRegistry.get_factory("tech")
        news = factory.create_news("Title", "Content")
        
        self.assertIsInstance(news, TechNews)
        self.assertEqual(news.get_type(), "🔬 Технология")
        self.assertIn("Title", news.get_content())
    
    def test_create_sport_news(self):
        factory = NewsFactoryRegistry.get_factory("sport")
        news = factory.create_news("Title", "Content")
        
        self.assertIsInstance(news, SportNews)
        self.assertEqual(news.get_type(), "⚽ Спорт")
    
    def test_create_business_news(self):
        factory = NewsFactoryRegistry.get_factory("business")
        news = factory.create_news("Title", "Content")
        
        self.assertIsInstance(news, BusinessNews)
        self.assertEqual(news.get_type(), "💼 Бизнес")
    
    def test_create_politics_news(self):
        factory = NewsFactoryRegistry.get_factory("politics")
        news = factory.create_news("Title", "Content")
        
        self.assertIsInstance(news, PoliticsNews)
        self.assertEqual(news.get_type(), "🏛️ Политика")
    
    def test_create_published_event(self):
        factory = NewsFactoryRegistry.get_factory("tech")
        news = factory.create_news("Title", "Content")
        event = factory.create_published_event(news)
        
        self.assertIsInstance(event, NewsPublishedEvent)
        self.assertEqual(event.get_event_name(), "NEWS_PUBLISHED")
    
    def test_create_updated_event(self):
        factory = NewsFactoryRegistry.get_factory("sport")
        news1 = factory.create_news("Old Title", "Old Content")
        news2 = factory.create_news("New Title", "New Content")
        event = factory.create_updated_event(news1, news2)
        
        self.assertIsInstance(event, NewsUpdatedEvent)
        self.assertEqual(event.get_event_name(), "NEWS_UPDATED")
    
    def test_create_deleted_event(self):
        factory = NewsFactoryRegistry.get_factory("business")
        news = factory.create_news("Title", "Content")
        event = factory.create_deleted_event(news)
        
        self.assertIsInstance(event, NewsDeletedEvent)
        self.assertEqual(event.get_event_name(), "NEWS_DELETED")
    
    def test_event_serialize(self):
        factory = NewsFactoryRegistry.get_factory("tech")
        news = factory.create_news("Title", "Content")
        event = factory.create_published_event(news)
        
        serialized = event.serialize()
        self.assertIsInstance(serialized, dict)
        self.assertIn("event", serialized)
        self.assertIn("news", serialized)
        self.assertIn("timestamp", serialized)
    
    def test_news_display(self):
        factory = NewsFactoryRegistry.get_factory("politics")
        news = factory.create_news("Title", "Content")
        display = news.display()
        
        self.assertIn("Политика", display)
        self.assertIn("Title", display)
        self.assertIn("Content", display)

class TestAdapterPattern(unittest.TestCase):
    
    def setUp(self):
        self.factory = NewsFactoryRegistry.get_factory("tech")
        self.news = self.factory.create_news("Test Title", "Test Content")
        self.event = self.factory.create_published_event(self.news)
    
    def test_rest_api_adapter(self):
        rest_api = RESTAPIEvent("https://api.example.com")
        adapter = EventAdapter(rest_api)
        
        try:
            adapter.adapt_and_send(self.event)
        except Exception as e:
            self.fail(f"adapter.adapt_and_send() вызвал исключение: {e}")
    
    def test_websocket_adapter(self):
        websocket = WebSocketEvent("channel")
        adapter = EventAdapter(websocket)
        
        try:
            adapter.adapt_and_send(self.event)
        except Exception as e:
            self.fail(f"adapter.adapt_and_send() вызвал исключение: {e}")
    
    def test_message_queue_adapter(self):
        mq = MessageQueueEvent("queue_name")
        adapter = EventAdapter(mq)
        
        try:
            adapter.adapt_and_send(self.event)
        except Exception as e:
            self.fail(f"adapter.adapt_and_send() вызвал исключение: {e}")
    
    def test_xml_adapter(self):
        xml = XMLEvent("https://legacy.system.com")
        adapter = EventAdapter(xml)
        
        try:
            adapter.adapt_and_send(self.event)
        except Exception as e:
            self.fail(f"adapter.adapt_and_send() вызвал исключение: {e}")
    
    def test_format_conversion_to_json(self):
        event_data = self.event.serialize()
        json_str = BidirectionalEventAdapter.to_json(event_data)
        
        self.assertIsInstance(json_str, str)
        self.assertIn('"event"', json_str)
    
    def test_format_conversion_to_csv(self):
        event_data = self.event.serialize()
        csv_str = BidirectionalEventAdapter.to_csv(event_data)
        
        self.assertIsInstance(csv_str, str)
        self.assertIn(",", csv_str)
    
    def test_format_conversion_to_xml(self):
        event_data = self.event.serialize()
        xml_str = BidirectionalEventAdapter.to_xml(event_data)
        
        self.assertIsInstance(xml_str, str)
        self.assertIn("<?xml", xml_str)
        self.assertIn("<event>", xml_str)
        self.assertIn("</event>", xml_str)
    
    def test_format_conversion_to_plain_text(self):
        event_data = self.event.serialize()
        text_str = BidirectionalEventAdapter.to_plain_text(event_data)
        
        self.assertIsInstance(text_str, str)
        self.assertIn(":", text_str)
    
    def test_external_notification_slack(self):
        slack = SlackAPI("https://hooks.slack.com")
        adapter = ExternalNotificationAdapter(slack)
        
        try:
            adapter.notify(self.event.serialize())
        except Exception as e:
            self.fail(f"adapter.notify() вызвал исключение: {e}")
    
    def test_external_notification_telegram(self):
        telegram = TelegramAPI("123456", "token")
        adapter = ExternalNotificationAdapter(telegram)
        
        try:
            adapter.notify(self.event.serialize())
        except Exception as e:
            self.fail(f"adapter.notify() вызвал исключение: {e}")

class TestIntegration(unittest.TestCase):
    
    def test_full_workflow(self):
        manager = NewsEventManager()
        manager.attach(EmailNotifier())
        manager.attach(DatabaseLogger())
        
        factory = NewsFactoryRegistry.get_factory("business")
        news = factory.create_news("Test", "Content")
        event = factory.create_published_event(news)
        
        rest_adapter = EventAdapter(RESTAPIEvent("https://api.example.com"))
        
        try:
            manager.event_occurred(event.serialize())
            rest_adapter.adapt_and_send(event)
        except Exception as e:
            self.fail(f"Полный рабочий процесс вызвал исключение: {e}")
    
    def test_multiple_factories_and_adapters(self):
        categories = NewsFactoryRegistry.get_available_categories()
        
        for category in categories:
            factory = NewsFactoryRegistry.get_factory(category)
            news = factory.create_news("Title", "Content")
            event = factory.create_published_event(news)
            
            adapters = [
                EventAdapter(RESTAPIEvent("https://api.example.com")),
                EventAdapter(WebSocketEvent("channel")),
                EventAdapter(MessageQueueEvent("queue")),
            ]
            
            for adapter in adapters:
                try:
                    adapter.adapt_and_send(event)
                except Exception as e:
                    self.fail(f"Адаптер вызвал исключение: {e}")
    
    def test_lifecycle_publish_update_delete(self):
        factory = NewsFactoryRegistry.get_factory("tech")
        
        news1 = factory.create_news("Original", "Original Content")
        event1 = factory.create_published_event(news1)
        self.assertEqual(event1.get_event_name(), "NEWS_PUBLISHED")
        
        news2 = factory.create_news("Updated", "Updated Content")
        event2 = factory.create_updated_event(news1, news2)
        self.assertEqual(event2.get_event_name(), "NEWS_UPDATED")
        
        event3 = factory.create_deleted_event(news2)
        self.assertEqual(event3.get_event_name(), "NEWS_DELETED")

def run_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestObserverPattern))
    suite.addTests(loader.loadTestsFromTestCase(TestAbstractFactoryPattern))
    suite.addTests(loader.loadTestsFromTestCase(TestAdapterPattern))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("ТЕСТЫ СИСТЕМЫ УПРАВЛЕНИЯ НОВОСТЯМИ")
    print("=" * 70 + "\n")
    
    success = run_tests()
    
    if success:
        print("\n" + "=" * 70)
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО")
        print("=" * 70)
    else:
        print("\n" + "=" * 70)
        print("❌ НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОШЛИ")
        print("=" * 70)
