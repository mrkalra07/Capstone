import os
import sys
import unicodedata

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    array,
    array_contains,
    array_join,
    col,
    filter as spark_filter,
    lit,
    lower,
    regexp_replace,
    split,
    trim,
)

from utils.schemas import DocumentSection

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were", "will", "with",
}


def _spark() -> SparkSession:
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

    return (
        SparkSession.builder.appName("document-cleaning")
        .master("local[*]")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .getOrCreate()
    )


def clean_document_sections(sections: list[DocumentSection]) -> list[DocumentSection]:
    if not sections:
        return []

    spark = _spark()
    rows = [
        {"idx": index, "text": unicodedata.normalize("NFKC", section.text or "")}
        for index, section in enumerate(sections)
    ]
    stopwords = array(*[lit(word) for word in sorted(STOPWORDS)])

    df = spark.createDataFrame(rows)
    cleaned_df = (
        df.withColumn("text", lower(col("text")))
        .withColumn("text", regexp_replace(col("text"), r"[^a-z0-9\s\.\,\;\:\-\(\)\n]", " "))
        .withColumn("text", regexp_replace(col("text"), r"\s+", " "))
        .withColumn("text", trim(col("text")))
        .withColumn("tokens", split(col("text"), " "))
        .withColumn(
            "tokens",
            spark_filter(
                col("tokens"),
                lambda token: (token != "") & (~array_contains(stopwords, token)),
            ),
        )
        .withColumn("text", array_join(col("tokens"), " "))
        .drop("tokens")
        .dropDuplicates(["text"])
        .orderBy("idx")
    )

    cleaned_sections: list[DocumentSection] = []
    for row in cleaned_df.collect():
        text = row["text"]
        if not text:
            continue
        original = sections[row["idx"]]
        cleaned_sections.append(
            DocumentSection(
                title=original.title,
                heading=original.heading,
                text=text,
                tables=original.tables,
                metadata=original.metadata,
            )
        )
    return cleaned_sections
