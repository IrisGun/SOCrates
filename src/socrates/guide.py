"""GUIDE csv -> parquet, once. Reading the 2.4 GB csv takes ~6 min, parquet ~seconds.

Streams in batches: the full table does not fit in RAM on this laptop.

Usage: python -m socrates.guide
"""
import pyarrow as pa
import pyarrow.csv as pv
import pyarrow.parquet as pq

from socrates.paths import PROCESSED, RAW

SRC = RAW / "guide"


def column_types(path):
    # infer types on the first block; columns empty there (all null) -> string
    first = pv.open_csv(path).schema
    return {f.name: pa.string() if pa.types.is_null(f.type) else f.type for f in first}


def convert(split):
    src = SRC / f"GUIDE_{split}.csv"
    out = PROCESSED / f"guide_{split.lower()}.parquet"
    reader = pv.open_csv(src, convert_options=pv.ConvertOptions(column_types=column_types(src)))
    with pq.ParquetWriter(out, reader.schema) as writer:
        for batch in reader:
            writer.write_batch(batch)
    print(f"{out.name}: {pq.ParquetFile(out).metadata.num_rows:,} rows")


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for split in ["Train", "Test"]:
        convert(split)


if __name__ == "__main__":
    main()
