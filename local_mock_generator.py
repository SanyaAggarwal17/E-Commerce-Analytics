import json
import random
import uuid
from datetime import datetime, timedelta, timezone


def generate_transactions(count: int = 100) -> list[dict]:
    categories = [
        "electronics",
        "books",
        "apparel",
        "home",
        "sports",
        "beauty",
        "toys",
    ]

    product_ids_by_category = {
        "electronics": ["E1001", "E1002", "E1003", "E1004", "E1005"],
        "books": ["B2001", "B2002", "B2003", "B2004", "B2005"],
        "apparel": ["A3001", "A3002", "A3003", "A3004", "A3005"],
        "home": ["H4001", "H4002", "H4003", "H4004", "H4005"],
        "sports": ["S5001", "S5002", "S5003", "S5004", "S5005"],
        "beauty": ["BE6001", "BE6002", "BE6003", "BE6004", "BE6005"],
        "toys": ["T7001", "T7002", "T7003", "T7004", "T7005"],
    }

    now = datetime.now(timezone.utc)
    start_time = now - timedelta(days=30)

    transactions: list[dict] = []

    for _ in range(count):
        category = random.choice(categories)
        product_id = random.choice(product_ids_by_category[category])

        # Typical commerce-ish ranges
        price = round(random.uniform(5.0, 500.0), 2)
        quantity = random.randint(1, 10)

        delta_seconds = int((now - start_time).total_seconds())
        ts = start_time + timedelta(seconds=random.randint(0, delta_seconds))
        timestamp = ts.isoformat()

        transactions.append(
            {
                "transaction_id": str(uuid.uuid4()),
                "user_id": f"U{random.randint(1000, 9999)}",
                "product_id": product_id,
                "category": category,
                "price": float(price),
                "quantity": int(quantity),
                "timestamp": timestamp,
            }
        )

    return transactions


def main() -> None:
    transactions = generate_transactions(100)
    with open("transactions.json", "w", encoding="utf-8") as f:
        json.dump(transactions, f, ensure_ascii=False)


if __name__ == "__main__":
    main()

