#!/usr/bin/env python3
"""Convert A-share Level2 CSV directories (行情/逐笔委托/逐笔成交) to Parquet.

Supports both UTF-8 demo files and GB18030 historical Wind-style exports,
automatically strips trailing empty columns caused by trailing commas, cleans
NUL bytes, optionally scales integer prices (/ 10000), and writes compressed
Parquet files ready for DuckDB / Polars / PyArrow analysis.

Examples:
    # Convert the included DEMO.SZ sample
    python scripts/l2_to_parquet.py --input data --output out_parquet --scale-price

    # Convert selected symbols and date range from a local archive
    python scripts/l2_to_parquet.py \
        --input /path/to/data \
        --output /path/to/parquet \
        --symbols 002463.SZ,600183.SH \
        --start-date 20260701 \
        --end-date 20260731 \
        --scale-price
"""

from __future__ import annotations

import argparse
import io
from pathlib import Path
from typing import Iterable

import pandas as pd

CHANNEL_FILES: dict[str, str] = {
    "quotes": "行情.csv",
    "orders": "逐笔委托.csv",
    "trades": "逐笔成交.csv",
}

QUOTE_PRICE_COLUMNS: tuple[str, ...] = (
    "成交价",
    "最高价",
    "最低价",
    "开盘价",
    "前收盘",
    "加权平均叫卖价",
    "加权平均叫买价",
    "IOPV",
    *(f"申卖价{i}" for i in range(1, 11)),
    *(f"申买价{i}" for i in range(1, 11)),
)

PRICE_COLUMNS_BY_CHANNEL: dict[str, tuple[str, ...]] = {
    "quotes": QUOTE_PRICE_COLUMNS,
    "orders": ("委托价格",),
    "trades": ("成交价格",),
}

STRING_COLUMNS: tuple[str, ...] = (
    "万得代码",
    "交易所代码",
    "自然日",
    "时间",
    "成交标志",
    "BS标志",
    "委托类型",
    "委托代码",
    "成交代码",
)


def decode_csv_bytes(raw: bytes, path: Path) -> str:
    """Decode CSV bytes trying UTF-8 first, then GB18030."""
    cleaned = raw.replace(b"\x00", b"")
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return cleaned.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unsupported CSV encoding: {path}")


def read_l2_csv(
    path: Path,
    channel: str,
    *,
    scale_price: bool = False,
) -> pd.DataFrame:
    """Read a single Level2 CSV file and normalize common archive quirks."""
    text = decode_csv_bytes(path.read_bytes(), path)
    df = pd.read_csv(
        io.StringIO(text),
        dtype={col: "string" for col in STRING_COLUMNS},
        low_memory=False,
    )

    # Historical Wind-style CSVs often include a trailing comma on every line.
    empty_unnamed = [
        col
        for col in df.columns
        if str(col).startswith("Unnamed:") and df[col].isna().all()
    ]
    if empty_unnamed:
        df = df.drop(columns=empty_unnamed)

    for col in STRING_COLUMNS:
        if col in df.columns:
            df[col] = df[col].str.strip()

    if "时间" in df.columns:
        # Pad numeric time like 93000000 -> 093000000 (HHMMSSmmm).
        df["时间"] = df["时间"].str.zfill(9)

    if scale_price:
        for col in PRICE_COLUMNS_BY_CHANNEL.get(channel, ()):
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce") / 10000.0

    return df


def iter_csv_targets(
    root: Path,
    *,
    channels: Iterable[str],
    symbols: set[str] | None,
    start_date: str | None,
    end_date: str | None,
) -> Iterable[tuple[str, str, str, Path]]:
    """Yield (symbol, trade_date, channel, csv_path) under data/{SYMBOL}/l2/{YYYYMMDD}/."""
    channel_list = list(channels)
    if not root.exists():
        return

    for symbol_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        symbol = symbol_dir.name
        if symbols and symbol.upper() not in symbols:
            continue
        l2_dir = symbol_dir / "l2"
        if not l2_dir.is_dir():
            continue
        for date_dir in sorted(p for p in l2_dir.iterdir() if p.is_dir()):
            trade_date = date_dir.name
            if not (len(trade_date) == 8 and trade_date.isdigit()):
                continue
            if start_date and trade_date < start_date:
                continue
            if end_date and trade_date > end_date:
                continue
            for channel in channel_list:
                csv_path = date_dir / CHANNEL_FILES[channel]
                if csv_path.is_file():
                    yield symbol, trade_date, channel, csv_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert A-share Level2 CSV files into Parquet.",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data"),
        help="Input root directory containing {SYMBOL}/l2/{YYYYMMDD}/ CSVs (default: data).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("parquet_out"),
        help="Output directory for Parquet files (default: parquet_out).",
    )
    parser.add_argument(
        "--channels",
        default="quotes,orders,trades",
        help="Comma-separated channels to convert: quotes,orders,trades.",
    )
    parser.add_argument(
        "--symbols",
        default="",
        help="Optional comma-separated symbols filter, e.g. 002463.SZ,600183.SH.",
    )
    parser.add_argument(
        "--start-date",
        default="",
        help="Optional inclusive start date in YYYYMMDD format.",
    )
    parser.add_argument(
        "--end-date",
        default="",
        help="Optional inclusive end date in YYYYMMDD format.",
    )
    parser.add_argument(
        "--scale-price",
        action="store_true",
        help="Divide Wind-style integer price columns by 10000.0 into CNY yuan.",
    )
    parser.add_argument(
        "--compression",
        default="zstd",
        choices=("zstd", "snappy", "gzip", "none"),
        help="Parquet compression codec (default: zstd).",
    )
    parser.add_argument(
        "--duckdb",
        type=Path,
        default=None,
        help="Optional DuckDB file path to materialize views over the converted Parquet files.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    channels = [c.strip() for c in args.channels.split(",") if c.strip()]
    invalid = [c for c in channels if c not in CHANNEL_FILES]
    if invalid:
        raise SystemExit(f"Unsupported channel(s): {', '.join(invalid)}")

    symbols = (
        {s.strip().upper() for s in args.symbols.split(",") if s.strip()}
        if args.symbols.strip()
        else None
    )
    start_date = args.start_date.strip() or None
    end_date = args.end_date.strip() or None
    compression = None if args.compression == "none" else args.compression

    converted = 0
    total_rows = 0

    for symbol, trade_date, channel, csv_path in iter_csv_targets(
        args.input,
        channels=channels,
        symbols=symbols,
        start_date=start_date,
        end_date=end_date,
    ):
        df = read_l2_csv(csv_path, channel, scale_price=args.scale_price)
        out_path = args.output / channel / f"date={trade_date}" / f"{symbol}.parquet"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(out_path, index=False, compression=compression)
        converted += 1
        total_rows += len(df)
        print(f"[ok] {symbol} {trade_date} {channel:6s} -> {out_path} ({len(df):,} rows)")

    if converted == 0:
        print(f"No matching Level2 CSV files found under: {args.input}")
        return 1

    print(f"\nDone: {converted} file(s), {total_rows:,} total rows -> {args.output}")

    if args.duckdb is not None:
        try:
            import duckdb  # type: ignore
        except ImportError as exc:
            raise SystemExit(
                "duckdb is not installed. Run `pip install duckdb` to use --duckdb."
            ) from exc

        args.duckdb.parent.mkdir(parents=True, exist_ok=True)
        con = duckdb.connect(str(args.duckdb))
        for channel in channels:
            glob_path = (args.output / channel / "**" / "*.parquet").as_posix()
            con.execute(
                f"CREATE OR REPLACE VIEW {channel} AS "
                f"SELECT * FROM read_parquet('{glob_path}', hive_partitioning=true)"
            )
        con.close()
        print(f"DuckDB views created in: {args.duckdb}")
    else:
        sample_glob = (args.output / "quotes" / "**" / "*.parquet").as_posix()
        print(
            "\nDuckDB quick query:\n"
            f"  duckdb -c \"SELECT 万得代码, 自然日, 时间, 成交价, 申买价1, 申卖价1 "
            f"FROM read_parquet('{sample_glob}') LIMIT 10;\""
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
