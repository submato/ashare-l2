import gzip
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from large_trades import positive, select, trades


class LargeTradesTest(unittest.TestCase):
    def test_millisecond_is_not_a_unique_key(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "trades.csv.gz"
            with gzip.open(path, "wt", encoding="utf-8-sig") as out:
                out.write("wind_code,date,time,price,volume,trade_code\n")
                for tick in ("200000.0,10000.0,", "200001,10000,0", "199999,10000,0", "0,10000,C"):
                    out.write(f"DEMO.SZ,20250102,93000000,{tick}\n")
            self.assertEqual([v for _, v in select(trades(path), Decimal(200000))],
                             [Decimal(200000), Decimal(200001)])

    def test_rejects_unknown_schema_and_invalid_units(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "trades.csv"
            path.write_text("price,volume\n2,100\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "trade_code"):
                list(trades(path))
        for raw in ("NaN", "Infinity", "0", "-1", ""):
            with self.assertRaises(ValueError):
                positive(raw)
        with self.assertRaisesRegex(ValueError, "整数股"):
            list(select([dict(price="10", volume="1.1", trade_code="")], Decimal(1)))
