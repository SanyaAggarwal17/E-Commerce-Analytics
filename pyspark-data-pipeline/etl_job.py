import argparse
import json
from typing import Any

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window


def create_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("ecommerce-hot-products-etl")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )


def read_transactions(spark: SparkSession, path: str):
    df = (
        spark.read.option("multiline", "true")
        .json(path)
        .select(
            F.col("transaction_id").cast("string").alias("transaction_id"),
            F.col("user_id").cast("string").alias("user_id"),
            F.col("product_id").cast("string").alias("product_id"),
            F.col("category").cast("string").alias("category"),
            F.col("price").cast("double").alias("price"),
            F.col("quantity").cast("int").alias("quantity"),
            F.col("timestamp").cast("string").alias("timestamp"),
        )
    )
    return df


def compute_top3_per_category(df):
    revenue_df = df.withColumn("total_revenue", F.col("price") * F.col("quantity"))

    aggregated = (
        revenue_df.groupBy("category", "product_id")
        .agg(F.sum(F.col("total_revenue")).alias("total_revenue"))
    )

    w = Window.partitionBy("category").orderBy(F.col("total_revenue").desc())

    ranked = aggregated.withColumn("rank", F.row_number().over(w))

    top3 = ranked.filter(F.col("rank") <= F.lit(3)).drop("rank")

    return top3


def write_parquet_partitioned(top3_df, output_dir: str) -> None:
    (
        top3_df.write.mode("overwrite")
        .partitionBy("category")
        .parquet(output_dir)
    )


def build_data_json_payload(top3_df):
    category_totals = (
        top3_df.groupBy("category")
        .agg(F.sum(F.col("total_revenue")).alias("category_revenue"))
    )

    joined = top3_df.join(category_totals, on="category", how="left").withColumn(
        "market_share",
        F.when(F.col("category_revenue") > F.lit(0), F.col("total_revenue") / F.col("category_revenue")).otherwise(F.lit(0.0)),
    )

    system_revenue_row = top3_df.agg(F.sum(F.col("total_revenue")).alias("system_revenue")).collect()[0]
    system_revenue = float(system_revenue_row["system_revenue"] or 0.0)

    categories = [r["category"] for r in joined.select("category").distinct().collect()]

    payload = {
        "system_revenue": system_revenue,
        "categories": [],
    }

    for cat in categories:
        items = (
            joined.filter(F.col("category") == F.lit(cat))
            .orderBy(F.col("total_revenue").desc())
            .select("product_id", "total_revenue", "market_share")
            .collect()
        )

        products: list[dict[str, Any]] = []
        for r in items:
            products.append(
                {
                    "product_id": str(r["product_id"]),
                    "total_revenue": float(r["total_revenue"] or 0.0),
                    "market_share": float(r["market_share"] or 0.0),
                }
            )

        payload["categories"].append({"category": str(cat), "products": products})

    return payload


def write_data_json(payload: dict, output_file: str) -> None:
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--transactions-path", default="transactions.json")
    parser.add_argument("--parquet-output-dir", default="processed-data")
    parser.add_argument("--data-json-output", default="data.json")
    args = parser.parse_args()

    spark = create_spark()

    df = read_transactions(spark, args.transactions_path)
    top3_df = compute_top3_per_category(df)

    write_parquet_partitioned(top3_df, args.parquet_output_dir)

    payload = build_data_json_payload(top3_df)
    write_data_json(payload, args.data_json_output)

    spark.stop()


if __name__ == "__main__":
    main()

