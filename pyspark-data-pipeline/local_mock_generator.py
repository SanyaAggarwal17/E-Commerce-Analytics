import json
import random
import uuid
from datetime import datetime, timedelta, timezone


def _iso_timestamp(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def generate_transactions(count: int = 100) -> list[dict]:
    categories = ["electronics", "books", "apparel"]

    products_by_category = {
        "electronics": ["E1001", "E1002", "E1003", "E1004", "E1005"],
        "books": ["B2001", "B2002", "B2003", "B2004", "B2005"],
        "apparel": ["A3001", "A3002", "A3003", "A3004", "A3005"],
    }

    now = datetime.now(timezone.utc)
    start_time = now - timedelta(days=30)

    records: list[dict] = []

    for _ in range(count):
        category = random.choice(categories)
        product_id = random.choice(products_by_category[category])

        price = round(random.uniform(5.0, 500.0), 2)
        quantity = random.randint(1, 10)

        delta_seconds = int((now - start_time).total_seconds())
        ts = start_time + timedelta(seconds=random.randint(0, delta_seconds))

        records.append(
            {
                "transaction_id": str(uuid.uuid4()),
                "user_id": f"U{random.randint(1000, 9999)}",
                "product_id": product_id,
                "category": category,
                "price": float(price),
                "quantity": int(quantity),
                "timestamp": _iso_timestamp(ts),
            }
        )

    return records


def main() -> None:
    transactions = generate_transactions(100)
    with open("transactions.json", "w", encoding="utf-8") as f:
        json.dump(transactions, f, ensure_ascii=False)


if __name__ == "__main__":
    main()

