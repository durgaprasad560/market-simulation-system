import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.logger import get_logger

import json
import random
import time
from kafka import KafkaProducer
from datetime import datetime

logger = get_logger("simulator")

producer = KafkaProducer(
    bootstrap_servers='127.0.0.1:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

TICKERS = ['AAPL', 'GOOG', 'TSLA', 'AMZN', 'MSFT']

def generate_stock_data():
    ticker = random.choice(TICKERS)
    bid_price = round(random.uniform(100, 500), 2)
    ask_price = round(bid_price + random.uniform(0.5, 2.0), 2)
    last_trade_price = round(random.uniform(bid_price, ask_price), 2)
    timestamp = datetime.utcnow().isoformat()

    return {
        "ticker": ticker,
        "bid_price": bid_price,
        "ask_price": ask_price,
        "last_trade_price": last_trade_price,
        "volume": random.randint(100, 1000),
        "timestamp": timestamp
    }

if __name__ == '__main__':
    topic = 'equity_market_data'
    print("🟢 Simulator started. Publishing messages to Kafka...")
    logger.info("Simulator started. Publishing messages to Kafka...")

    while True:
        data = generate_stock_data()
        producer.send(topic, value=data)
        logger.info(f"Produced: {data}")
        print(f"Produced: {data}")
        time.sleep(2)
