import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.logger import get_logger

import time
import json
import redis

logger = get_logger("reader")

redis_client = redis.Redis(host='localhost', port=6379, db=0)

TICKERS = ['AAPL', 'GOOG', 'TSLA', 'MSFT', 'AMZN']

print("🟢 Redis Reader started. Monitoring latest stock data...\n")
logger.info("Redis Reader started. Monitoring latest stock data...")

while True:
    for ticker in TICKERS:
        redis_key = f"latest:{ticker}"
        data = redis_client.get(redis_key)

        if data:
            parsed = json.loads(data)
            logger.info(f"[{ticker}] {parsed['last_trade_price']} @ {parsed['timestamp']}")
            print(f"[{ticker}] {parsed['last_trade_price']} @ {parsed['timestamp']}")

    print("-" * 50)
    time.sleep(2)
