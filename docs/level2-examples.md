# 10 个 A 股 Level2 历史数据示例

示例围绕 600519.SH 在 2025-12-31 的[前 100 条逐笔成交](https://level2.dataflowserver.org/products/level2/api/sample/trades.csv)。仅用于验证读取和计算，不代表全天。运行代码时会访问 DataFlow 公开样本；此仓库不存放这份行情。请先确认使用范围和数据许可。

- 每段代码独立运行。第 1 个例子只用标准库。第 2–8 个例子用 Python 3.11+ 和 `python -m pip install -U dataflow-l2`，其中第 8 个还需要 vn.py。
- 第 9 个例子用独立的 wtpy 环境，第 10 个是 MCP 客户端配置。默认不发起任何付费查询。
- 文件里同一毫秒可以有多笔成交。先验证原始行数，再做聚合或写入回测库。

## 1. A 股历史逐笔成交数据哪里下载？

下面只用 Python 标准库。按文本读取股票代码、时间和成交编号，避免把开头的零丢掉。第二个地址只返回固定日期的汇总，不会再下载一份明细。

```python
import csv, io, json
from urllib.request import urlopen

base = "https://level2.dataflowserver.org/products/level2/api/sample/"
with urlopen(base + "trades.csv", timeout=15) as f:
    rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))
with urlopen(base + "v2/1/", timeout=15) as f:
    day = json.load(f)
assert {(r["wind_code"], r["date"]) for r in rows} == {("600519.SH", "20251231")}
print(len(rows), day["trade_rows"])
```

**核对：** 100 27297。前者是文件行数，后者是该日汇总记录数。修改 CSV 地址的股票参数不会换成另一只股票。

[解读：下载整包后能直接用这段代码吗？](https://level2.dataflowserver.org/products/level2/guides/download-csv/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_download-csv) · [参考资料](https://github.com/submato/ashare-l2/blob/main/docs/schema.md)

## 2. Python 如何按股票和日期查询 A 股历史 Level2？

下面默认只读免费样本。需要付费明细时，先安装 pip install -U "dataflow-l2[pandas]>=0.1.11"，再在本机设置 LEVEL2_API_KEY，确认流量包和日期后才把开关改为 True。SDK 在发送文件前扣量。

```python
from dataflow_l2 import Level2

client = Level2()
run_metered_query = False
if run_metered_query:
    df = client.query("600519.SH", "2025-12-31", "2025-12-31",
                      channel="trades", start_time="09:30:00",
                      end_time="09:30:09.999")
    print(len(df), df.head(3))
else:
    rows = client.sample_trades()
    print(rows[0]["wind_code"], rows[0]["date"], len(rows))
```

**核对：** 默认输出 600519.SH 20251231 100。打开开关后，查的是连续竞价开始的十秒，和免费文件的前 100 行不是同一时间段。

[解读：跨度很大时，怎样减少不必要的下载？](https://level2.dataflowserver.org/products/level2/guides/python-history/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_python-history) · [参考资料](https://github.com/submato/a-share-level2-python)

## 3. 逐笔成交、逐笔委托和十档快照有什么区别？

从成交文件中分别数买方和卖方编号。同一委托可能与多个对手方成交。这里的键只在本样本内使用，买卖两侧分别计数，不跨证券、日期或通道合并。

```python
from dataflow_l2 import Level2

rows = Level2().sample_trades()
for key in ("bid_order_id", "ask_order_id"):
    ids = {r[key] for r in rows if r[key]}
    print(key, len(ids))
print("trades", len({r["trade_id"] for r in rows}))
```

**核对：** 买方编号有 41 个，卖方编号有 81 个，成交编号有 100 个。不能把 100 笔成交当成 100 张买单和 100 张卖单。

[解读：只用成交明细能还原十档盘口吗？](https://level2.dataflowserver.org/products/level2/guides/trades-orders-quotes/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_trades-orders-quotes) · [参考资料](https://github.com/submato/ashare-l2/blob/main/docs/schema.md)

## 4. 逐笔成交时间相同是重复数据吗？

time 的格式是 HHMMSSmmm。先补齐到九位，再和自然日拼接。这里保留北京时间，不把它误当成 UTC。编号重复先标记待查，不自动删除。

```python
from dataflow_l2 import Level2

rows = Level2().sample_trades()
from datetime import datetime

def parse(row):
    raw = row["date"] + row["time"].zfill(9)
    return datetime.strptime(raw, "%Y%m%d%H%M%S%f")

times = [parse(r) for r in rows]
print(times[0].isoformat(timespec="milliseconds"))
print(len(set(times)), len({r["trade_id"] for r in rows}))
```

**核对：** 2025-12-31T09:25:00.010；不同时间戳 1 个，成交编号 100 个。若读成整数后只剩 92500010，补零就能恢复。

[解读：回测程序要求唯一时间索引怎么办？](https://level2.dataflowserver.org/products/level2/guides/tick-time/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_tick-time) · [参考资料](https://github.com/submato/ashare-l2/blob/main/docs/schema.md)

## 5. 如何用逐笔成交计算 VWAP 和成交额？

用 Decimal 直接处理 CSV 字符串。样本只有一个成交价，算术平均和加权平均会碰巧相同，因此额外用一组明确标注的合成成交做反例。

```python
from dataflow_l2 import Level2

rows = Level2().sample_trades()
from decimal import Decimal as D

def totals(pairs):
    shares = sum(q for p, q in pairs)
    amount = sum(p * q for p, q in pairs)
    return shares, amount, amount / shares if shares else None

pairs = [(D(r["price"]) / 10000, D(r["volume"])) for r in rows]
qty, amount, vwap = totals(pairs)
print(f"{qty:.0f} {amount:.2f} {vwap:.2f}")
# 合成：10 元成交 100 股，12 元成交 300 股
assert totals([(D("10"), 100), (D("12"), 300)])[2] == D("11.5")
```

**核对：** 18200 股、25298000.00 元、1390.00 元/股。合成数据的 VWAP 是 11.50 元，不是两个价格的简单平均 11 元。

[解读：为什么算出来和全天均价不同？](https://level2.dataflowserver.org/products/level2/guides/vwap/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_vwap) · [参考资料](https://github.com/submato/ashare-l2/blob/main/docs/schema.md)

## 6. 逐笔成交怎样合成一分钟 K 线？

下例输入限定为同一天、同一只股票、按原始顺序排列的有效成交。用两个合成边界检查分桶，真实样本单独统计。不创建午休或停牌时段的虚假成交。

```python
from dataflow_l2 import Level2

rows = Level2().sample_trades()
from collections import defaultdict
from decimal import Decimal as D

def minute(t):
    return t.zfill(9)[:4]

assert minute("093059999") == "0930" and minute("093100000") == "0931"
groups = defaultdict(list)
for r in rows:
    groups[minute(r["time"])].append(r)
for label, group in sorted(groups.items()):
    p = [D(r["price"]) / 10000 for r in group]
    q = sum(D(r["volume"]) for r in group)
    print(label, p[0], max(p), min(p), p[-1], q)
```

**核对：** 仅有 0925 这一组，四个价格都是 1390 元，成交量 18200 股。它只是样本分桶结果，不是完整的 09:25 分钟线。

[解读：能把这组数据当作 09:30 的开盘成交吗？](https://level2.dataflowserver.org/products/level2/guides/minute-bars/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_minute-bars) · [参考资料](https://github.com/submato/ashare-l2/blob/main/docs/schema.md)

## 7. 如何筛选单笔超过 20 万元的成交？

下面严格使用大于 20 万元的条件。样本中的 B 和 S 只作为原始标签来计数，不据此推断集合竞价中的主动方或账户身份。

```python
from dataflow_l2 import Level2

rows = Level2().sample_trades()
from decimal import Decimal as D
from collections import Counter

def amount(row):
    return D(row["price"]) * D(row["volume"]) / 10000

large = [r for r in rows if amount(r) > 200000]
print(len(large), int(sum(D(r["volume"]) for r in large)))
print(Counter(r["bs_flag"] for r in rows))
```

**核对：** 34 笔超过 20 万元，合计 11600 股。全部 100 行中 B 有 65 笔，S 有 35 笔。第二行统计的分母是全部样本，不是筛选后的 34 笔。

[解读：按委托汇总会得到相同的结果吗？](https://level2.dataflowserver.org/products/level2/guides/large-trades/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_large-trades) · [参考资料](https://github.com/submato/a-share-capital-flow)

## 8. vn.py 如何导入历史逐笔成交做 Tick 回放？

在已安装 vn.py 的 Python 环境运行。示例只处理这份沪市样本，使用上海时区，保留原始成交编号供核对。累计值从样本首行算起，不处理跨日。

```python
from dataflow_l2 import Level2

rows = Level2().sample_trades()
from datetime import datetime
from zoneinfo import ZoneInfo
from vnpy.trader.constant import Exchange
from vnpy.trader.object import TickData

ticks = []
qty = money = 0
for r in rows:
    stamp = datetime.strptime(r["date"] + r["time"].zfill(9),
                              "%Y%m%d%H%M%S%f")
    price = float(r["price"]) / 10000
    size = int(float(r["volume"]))
    qty += size
    money += price * size
    tick = TickData(
        gateway_name="SAMPLE", symbol=r["ex_code"], exchange=Exchange.SSE,
        datetime=stamp.replace(tzinfo=ZoneInfo("Asia/Shanghai")),
        last_price=price, last_volume=size, volume=qty, turnover=money,
    )
    ticks.append((r["trade_id"], tick))
replayed = 0
for trade_id, tick in ticks:
    replayed += tick.last_volume
    assert replayed == tick.volume, trade_id
print(len(ticks), tick.vt_symbol, tick.volume)
```

**核对：** 100 600519.SSE 18200。用回放回调统计 last_volume 的和，应与最后一条的 volume 相同；不能把每一条累计量再加一次。

[解读：写入数据库后为什么只剩一笔？](https://level2.dataflowserver.org/products/level2/guides/vnpy/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_vnpy) · [参考资料](https://github.com/vnpy/vnpy/blob/master/vnpy/trader/object.py)

## 9. WonderTrader 如何把历史成交写入 wtpy 的 Tick DSB 文件？

用能加载 wtpy 原生库的 64 位 Windows 或 Linux 环境。wtpy 0.9.9.3 依赖 pandas 1.3.5，建议用独立 Python 3.10 环境执行 pip install "numpy<2" wtpy==0.9.9.3。下例直接读取公开 CSV，无需安装 DataFlow SDK。action_time 是 HHMMSSmmm 整数，不是 Unix 时间。

```python
import csv, io
from pathlib import Path
from tempfile import mkdtemp
from urllib.request import urlopen
from wtpy.WtCoreDefs import WTSTickStruct
from wtpy.wrapper.WtDtHelper import WtDataHelper

url = "https://level2.dataflowserver.org/products/level2/api/sample/trades.csv"
with urlopen(url, timeout=15) as f:
    rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))
assert len(rows) == 100 and all(r["wind_code"] == "600519.SH" for r in rows)
buf = (WTSTickStruct * len(rows))()
qty = money = 0
for tick, r in zip(buf, rows):
    tick.exchg, tick.code = b"SSE", r["ex_code"].encode("ascii")
    tick.trading_date = tick.action_date = int(r["date"])
    tick.action_time = int(r["time"])
    tick.price = float(r["price"]) / 10000
    tick.volume = float(r["volume"])
    tick.turn_over = tick.price * tick.volume
    qty += tick.volume
    money += tick.turn_over
    tick.total_volume, tick.total_turnover = qty, money

file = str(Path(mkdtemp(prefix="tick-")) / "600519.dsb")
helper = WtDataHelper()
if not helper.store_ticks(file, buf, len(buf)):
    raise RuntimeError("DSB write failed")
back = helper.read_dsb_ticks(file)
assert back is not None and len(back) == len(rows)
print(file, len(back), int(qty))
```

**核对：** 成功时输出新文件的路径、回读条数 100 和写入前累计 18200 股。首笔 action_time 为 92500010，展示时补零到九位。若写入失败，先检查原生库、路径和写入权限。

[解读：生成 DSB 就能直接做盘口回测吗？](https://level2.dataflowserver.org/products/level2/guides/wtpy/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_wtpy) · [参考资料](https://github.com/wondertrader/wtpy/blob/master/wtpy/wrapper/WtDtHelper.py)

## 10. 如何用 MCP 让 AI 助手读取 A 股历史成交？

在 Python 3.11+ 环境运行 python -m pip install dataflow-l2-mcp。把下面的服务项合并到客户端现有配置，不覆盖其他服务。如果客户端找不到命令，把 command 换成安装后的绝对路径。

```json
{
  "mcpServers": {
    "dataflow-l2": {
      "command": "dataflow-l2-mcp",
      "env": {"LEVEL2_ALLOW_PAID": "0"}
    }
  }
}
```

**核对：** 重启客户端后发送：“只调用 sample_trades，limit 设为 3。不导出、不查付费明细。报告 row_count、预览行数和首笔北京时间。”应返回 100、3、09:25:00.010。

[解读：limit 设为 3 就只下载三行吗？](https://level2.dataflowserver.org/products/level2/guides/mcp/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=example_mcp) · [参考资料](https://github.com/submato/a-share-level2-mcp)
