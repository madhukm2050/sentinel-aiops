from confluent_kafka import Producer
from services.schema import IncidentAlert


class AlertProducer:
    def __init__(self, bootstrap_servers: str = "localhost:9092", topic: str = "incident-alerts"):
        self.topic = topic
        self.producer = Producer({"bootstrap.servers": bootstrap_servers})

    def _delivery_report(self, err, msg):
        if err is not None:
            print(f"[ERROR] Delivery failed: {err}")
        else:
            print(f"[KAFKA] Sent alert to {msg.topic()} [partition {msg.partition()}]")

    def send_alert(self, alert: IncidentAlert):
        payload = alert.model_dump_json().encode("utf-8")
        self.producer.produce(
            topic=self.topic,
            key=alert.service.encode("utf-8"),
            value=payload,
            callback=self._delivery_report,
        )
        self.producer.poll(0)

    def flush(self):
        self.producer.flush()