import sys
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window


def parse_args(argv: list[str]) -> dict:
    args = getResolvedOptions(
        argv,
        [
            "JOB_NAME",
            "RAW_DATA_S3_PATH",
            "OUTPUT_S3_PATH",
        ],
    )
    return args


def read_raw_json(glue_context: GlueContext, raw_s3_path: str) -> DataFrame:
    # Expecting JSON records matching the strict schema.
    # Using multiline=True to support a JSON array in a single file.
    df = (
        glue_context
        .create_dynamic_frame.from_options(
            connection_type="s3",
            connection_options={
                "paths": [raw_s3_path],
                "recurse": True,
            },
            format="json",
            format_options={"multiline": True},
        )
        .toDF()
    )

    # Coerce types explicitly for stable downstream behavior.
    df_typed = (
        df.withColumn("transaction_id", F.col("transaction_id").cast("string"))
        .withColumn("user_id", F.col("user_id").cast("string"))
        .withColumn("product_id", F.col("product_id").cast("string"))
        .withColumn("category", F.col("category").cast("string"))
        .withColumn("price", F.col("price").cast("double"))
        .withColumn("quantity", F.col("quantity").cast("int"))
        .withColumn("timestamp", F.col("timestamp").cast("string"))
    )

    return df_typed


def compute_top_products(df: DataFrame) -> DataFrame:
    # Total revenue = price * quantity
    revenue_df = df.withColumn("revenue", F.col("price") * F.col("quantity"))

    aggregated = (
        revenue_df.groupBy("category", "product_id")
        .agg(F.sum(F.col("revenue")).alias("total_revenue"))
    )

    w = Window.partitionBy("category").orderBy(F.col("total_revenue").desc())
    ranked = aggregated.withColumn("rank", F.row_number().over(w))

    filtered = ranked.filter(F.col("rank") <= F.lit(3)).drop("rank")

    return filtered


def write_partitioned_parquet(df: DataFrame, output_s3_path: str) -> None:
    (
        df.write.mode("overwrite")
        .partitionBy("category")
        .format("parquet")
        .save(output_s3_path)
    )


def main() -> None:
    args = parse_args(sys.argv)

    sc = SparkContext.getOrCreate()
    glue_context = GlueContext(sc)
    spark = glue_context.spark_session
    job = Job(glue_context)

    job.init(args["JOB_NAME"], args)

    raw_s3_path = args["RAW_DATA_S3_PATH"]
    output_s3_path = args["OUTPUT_S3_PATH"]

    raw_df = read_raw_json(glue_context, raw_s3_path)
    result_df = compute_top_products(raw_df)

    # Partitioning by category for efficient Athena queries.
    write_partitioned_parquet(result_df, output_s3_path)

    job.commit()


if __name__ == "__main__":
    main()

