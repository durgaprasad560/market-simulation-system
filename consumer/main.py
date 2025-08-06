import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from shared.logger import get_logger
import json
from kafka import KafkaConsumer
import redis

logger = get_logger("consumer")

redis_client = redis.Redis(host='localhost', port=6379, db=0)

consumer = KafkaConsumer(
    'equity_market_data',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='latest',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

print("🟢 Kafka Consumer started listening  for message...")
logger.info("Kafka Consumer started listening for message...")

for message in consumer:
    data = message.value
    ticker = data.get("ticker")

    if ticker:
        redis_key = f"latest:{ticker}"
        redis_client.set(redis_key, json.dumps(data))
        logger.info(f"Saved to Redis: {redis_key} -> {data}")