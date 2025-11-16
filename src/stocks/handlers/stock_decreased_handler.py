"""
Handler: Stock Decreased
SPDX-License-Identifier: LGPL-3.0-or-later
Auteurs : Gabriel C. Ullmann, Fabio Petrillo, 2025
"""
from typing import Dict, Any
import config
from event_management.base_handler import EventHandler
from orders.commands.order_event_producer import OrderEventProducer
from logger import Logger
from commands.write_payment import create_payment
import numbers


logger = Logger.get_instance("OrderConsumer")

class StockDecreasedHandler(EventHandler):
    """Handles StockDecreased events"""

    def __init__(self):
        self.order_producer = OrderEventProducer()
        super().__init__()

    def get_event_type(self) -> str:
        """Get event type name"""
        return "StockDecreased"

    def handle(self, event_data: Dict[str, Any]) -> None:
        """Execute every time the event is published""" 
        try:
            result = create_payment(event_data['order_id'], event_data['user_id'], event_data['total_amount'])
            if isinstance(result, numbers.Number):
                event_data['payment_id'] = result
                event_data['event'] = "PaymentCreated"
            else:
                event_data['error'] = str(result)
                event_data['event'] = "PaymentCreationFailed"
        except Exception as e:
            event_data['error'] = str(e)
            event_data['event'] = "PaymentCreationFailed"
        finally:
            self.order_producer.get_instance().send(config.KAFKA_TOPIC, value=event_data)



