"""逐笔筛选 A 股历史大额成交。默认只读免费样例；--csv 完全离线。"""
import argparse
import csv
import gzip
from decimal import Decimal, InvalidOperation
from pathlib import Path


def positive(raw):
    try:
        value = Decimal(raw)
    except (TypeError, InvalidOperation) as exc:
        raise ValueError("需要有效的十进制数") from exc
    if not value.is_finite() or value <= 0:
        raise ValueError("门槛、价格和数量须为有限正数")
    return value


def trades(path):
    if path is None:
        try:
            from dataflow_l2 import Level2
        except ImportError as exc:
            raise ValueError('请先安装 python -m pip install -U "dataflow-l2>=0.1.5"') from exc
        yield from Level2().sample_trades()
        return
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        required = {"wind_code", "date", "time", "price", "volume", "trade_code"}
        if len(set(fields)) != len(fields) or not required.issubset(fields):
            raise ValueError("请使用 SDK 成交明细，保留非重复列：" + ", ".join(sorted(required)))
        yield from reader


def select(rows, threshold):
    for line, row in enumerate(rows, 2):
        if None in row or None in row.values():
            raise ValueError(f"第 {line} 行列数不匹配")
        if row["trade_code"].strip().upper() == "C":
            continue  # 深市撤单不计成交；保留同毫秒的每笔成交
        try:
            price = positive(row["price"]) / 10000
            shares = positive(row["volume"])
            if shares != shares.to_integral_value():
                raise ValueError("成交数量应为整数股")
        except ValueError as exc:
            raise ValueError(f"第 {line} 行：{exc}") from exc
        amount = price * shares
        if amount >= threshold:
            yield row, amount


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", default="200000", help="单笔门槛（元，含）")
    parser.add_argument("--csv", type=Path, help="本地 SDK 成交 CSV 或 CSV.gz，价格单位万分之一元，数量为股")
    args = parser.parse_args()
    count, total = 0, Decimal(0)
    try:
        threshold = positive(args.threshold)
        print("本地文件" if args.csv else "免费固定样例 · 不是实时行情")
        for row, amount in select(trades(args.csv), threshold):
            print(row["wind_code"], row["date"], row["time"].zfill(9), f"{amount:,.2f} 元")
            count += 1
            total += amount
    except (OSError, ValueError, ArithmeticError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"单笔 ≥ {threshold:,.2f} 元：{count} 笔，合计 {total:,.2f} 元")


if __name__ == "__main__":
    main()
