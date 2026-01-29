from abc import ABC, abstractmethod
from typing import Dict, Any, List, Callable
import json

class ExternalEventInterface(ABC):
    @abstractmethod
    def send_event(self, event_data: Dict[str, Any]) -> None:
        pass

class RESTAPIEvent(ExternalEventInterface):
    def __init__(self, endpoint: str):
        self.endpoint = endpoint
    
    def send_event(self, event_data: Dict[str, Any]) -> None:
        json_data = json.dumps(event_data, indent=2, ensure_ascii=False)
        print(f"🌐 REST API: POST {self.endpoint}")
        print(f"   Payload:\n{json_data}")

class WebSocketEvent(ExternalEventInterface):
    def __init__(self, channel: str):
        self.channel = channel
    
    def send_event(self, event_data: Dict[str, Any]) -> None:
        json_data = json.dumps(event_data, ensure_ascii=False)
        print(f"⚡ WebSocket: Отправка в канал '{self.channel}'")
        print(f"   Data: {json_data}")

class MessageQueueEvent(ExternalEventInterface):
    def __init__(self, queue_name: str):
        self.queue_name = queue_name
    
    def send_event(self, event_data: Dict[str, Any]) -> None:
        json_data = json.dumps(event_data, ensure_ascii=False)
        print(f"📨 MessageQueue '{self.queue_name}': Добавление сообщения")
        print(f"   Message: {json_data}")

class XMLEvent(ExternalEventInterface):
    def __init__(self, xml_endpoint: str):
        self.xml_endpoint = xml_endpoint
    
    def send_event(self, event_data: Dict[str, Any]) -> None:
        xml_data = self._dict_to_xml(event_data)
        print(f"📄 XML Event: {self.xml_endpoint}")
        print(f"{xml_data}")
    
    def _dict_to_xml(self, data: Dict[str, Any], root: str = "event") -> str:
        xml = f"<{root}>\n"
        for key, value in data.items():
            xml += f"  <{key}>{value}</{key}>\n"
        xml += f"</{root}>"
        return xml

class CallbackEvent(ExternalEventInterface):
    def __init__(self, callback: Callable[[Dict[str, Any]], None]):
        self.callback = callback
    
    def send_event(self, event_data: Dict[str, Any]) -> None:
        print(f"🔔 Callback: Вызов функции {self.callback.__name__}")
        self.callback(event_data)

class EventAdapter:
    def __init__(self, external_interface: ExternalEventInterface):
        self.external_interface = external_interface
    
    def adapt_and_send(self, event) -> None:
        event_data = event.serialize()
        self.external_interface.send_event(event_data)

class LegacyEventAdapter:
    @staticmethod
    def adapt_legacy_event(legacy_data: Dict[str, Any]) -> Dict[str, Any]:
        adapted = {
            "event": legacy_data.get("type", "UNKNOWN"),
            "news": legacy_data.get("title", ""),
            "timestamp": legacy_data.get("created_at", "")
        }
        return adapted

class ExternalNotificationSystem(ABC):
    @abstractmethod
    def notify(self, message: str) -> None:
        pass

class SlackAPI(ExternalNotificationSystem):
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    def notify(self, message: str) -> None:
        print(f"Slack API: POST {self.webhook_url}")
        print(f"Message: {message}")

class TelegramAPI(ExternalNotificationSystem):
    def __init__(self, chat_id: str, token: str):
        self.chat_id = chat_id
        self.token = token
    
    def notify(self, message: str) -> None:
        print(f"Telegram API: chat_id={self.chat_id}")
        print(f"Message: {message}")

class ExternalNotificationAdapter:
    def __init__(self, external_system: ExternalNotificationSystem):
        self.external_system = external_system
    
    def notify(self, event_data: Any) -> None:
        message = self._format_message(event_data)
        self.external_system.notify(message)
    
    def _format_message(self, event_data: Any) -> str:
        if isinstance(event_data, dict):
            return json.dumps(event_data, ensure_ascii=False, indent=2)
        return str(event_data)

class BidirectionalEventAdapter:
    @staticmethod
    def to_json(event_data: Dict[str, Any]) -> str:
        return json.dumps(event_data, ensure_ascii=False, indent=2)
    
    @staticmethod
    def to_csv(event_data: Dict[str, Any]) -> str:
        if not isinstance(event_data, dict):
            return str(event_data)
        
        headers = ",".join(event_data.keys())
        values = ",".join(str(v) for v in event_data.values())
        return f"{headers}\n{values}"
    
    @staticmethod
    def to_xml(event_data: Dict[str, Any]) -> str:
        xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<event>\n"
        for key, value in event_data.items():
            xml += f"  <{key}>{value}</{key}>\n"
        xml += "</event>"
        return xml
    
    @staticmethod
    def to_plain_text(event_data: Dict[str, Any]) -> str:
        lines = []
        for key, value in event_data.items():
            lines.append(f"{key}: {value}")
        return "\n".join(lines)
    def to_json(event_data: Any) -> str:
        """Преобразовать в JSON"""
        if isinstance(event_data, dict):
            return json.dumps(event_data, ensure_ascii=False, indent=2)
        return json.dumps({"data": str(event_data)}, ensure_ascii=False, indent=2)
    
    @staticmethod
    def to_csv(event_data: Dict[str, Any]) -> str:
        """Преобразовать в CSV"""
        if not isinstance(event_data, dict):
            return str(event_data)
        
        headers = ",".join(event_data.keys())
        values = ",".join(str(v) for v in event_data.values())
        return f"{headers}\n{values}"
    
    @staticmethod
    def to_xml(event_data: Dict[str, Any]) -> str:
        """Преобразовать в XML"""
        xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<event>\n"
        for key, value in event_data.items():
            xml += f"  <{key}>{value}</{key}>\n"
        xml += "</event>"
        return xml
    
    @staticmethod
    def to_plain_text(event_data: Dict[str, Any]) -> str:
        """Преобразовать в простой текст"""
        lines = []
        for key, value in event_data.items():
            lines.append(f"{key}: {value}")
        return "\n".join(lines)
