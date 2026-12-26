# A股 Level2 历史数据下载与实时查询 API · ashare-l2

**只研究几只股票，不必下载全市场。** DataFlow Level2 API 按股票、日期、时段和字段实时查询已入库的沪深 A 股历史数据，支持逐笔成交、逐笔委托和十档盘口快照。可用网页或 Python SDK 查询，**不提供盘中实时行情推送**。

**[免登录看 100 笔真实成交](https://level2.dataflowserver.org/products/level2/api/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=ashare_l2_sample#free-sample)** · **[按个股在线查询历史数据](https://level2.dataflowserver.org/products/level2/api/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=ashare_l2_api_readme)** · **[下载全市场免费月份](https://level2.dataflowserver.org/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=ashare_l2_readme#free-downloads)**

[![License: MIT](https://img.shields.io/badge/code%20%26%20docs-MIT-2ea44f.svg)](LICENSE)
[![Data Format](https://img.shields.io/badge/data-CSV-0969da.svg)](docs/schema.md)
[![Markets](https://img.shields.io/badge/markets-SSE%20%7C%20SZSE-d1242f.svg)](#数据集包含什么)

`ashare-l2` 提供历史数据索引、CSV 字段规范、合成样例和清洗脚本。全量历史文件和在线查询服务由 DataFlow 提供，不存放在 GitHub。

China A-share Level 2 market data: query historical tick-by-tick trades, orders and 10-level order book snapshots on demand, or download bulk CSV archives. No live market feed. [English summary](#english-summary)

[免费样例](#试读逐笔成交) · [单股查询代码](#单股查询示例) · [字段说明](docs/schema.md) · [数据卡](docs/data-card.md) · [读取 CSV](#2-如何读取-csv) · [常见问题](#常见问题)

## 免费数据下载链接

- **验证字段和单位**：直接读[贵州茅台 100 行逐笔成交 CSV](https://level2.dataflowserver.org/products/level2/api/sample/trades.csv)，无需注册或密钥。仓库内的 `DEMO.SZ` 则是合成数据。
- **全市场回测**：登录后[按月领取免费历史整包或查看其他年份](https://level2.dataflowserver.org/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=ashare_l2_archive_months#free-downloads)，适合本地批量清洗和重复回测。
- **只查某只股票的一段时间**：用 [Python SDK](https://github.com/submato/a-share-level2-python) 或网页按需取数。自选明细按实际收齐的压缩结果扣流量，整包和 API 分开购买。

## 试读逐笔成交

贵州茅台开盘集合竞价的 100 笔成交里，有几笔达到 20 万元？用 Python 3.11+ 安装 `python -m pip install -U "dataflow-l2>=0.1.6"`，无需注册或密钥：

```python
from decimal import Decimal
from dataflow_l2 import Level2

rows = Level2().sample_trades()
amounts = [Decimal(r["price"]) * Decimal(r["volume"]) / 10000 for r in rows]
large = [v for v in amounts if v >= 200000]
print(f"{len(large)} 笔，合计 {sum(large):,.2f} 元")
```

固定样例结果：**34 笔，合计 16,124,000.00 元**。这 100 笔都发生在 2025-12-31 09:25:00.010，按时间去重会丢掉 99 笔。它们只是集合竞价的一个片段，不代表全天，也不能据此判断机构买卖。

- [逐笔筛大单](scripts/large_trades.py)：克隆后运行 `python scripts/large_trades.py --threshold 500000`，也可离线读取自己的 `trades.csv.gz`。
- [大单资金流](https://github.com/submato/a-share-capital-flow)：分列买、卖和未标注方向，检查金额是否守恒。
- [十档盘口回放](https://github.com/submato/a-share-order-book)：用快照观察价差和挂量变化，不从成交反推盘口。
- [逐笔回测](https://github.com/submato/a-share-tick-backtest)：用跨日样例验证同毫秒成交限制与 T+1。

## 单股查询示例

**如何只下载贵州茅台开盘第一分钟的逐笔成交？** 用 `trades` 选成交通道，指定 `600519.SH`、交易日和时段。只取时间、价格、数量，不必先解压全市场 CSV。

以下是**收费查询**。先[核对历史覆盖范围和计费规则](https://level2.dataflowserver.org/products/level2/api/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=ashare_l2_large_trades#pricing)，在 Python 3.11+ 环境运行 `python -m pip install -U "dataflow-l2[pandas]>=0.1.6"`，在本机安全设置 `LEVEL2_API_KEY`。仅在接受扣量后运行，不要把密钥写入脚本。

```python
from dataflow_l2 import Level2

ticks = Level2().query(
    symbol="600519.SH", start_date="2025-01-02", end_date="2025-01-02",
    channel="trades", fields=["time", "price", "volume"],
    start_time="09:30:00", end_time="09:30:59.999",
)
print(len(ticks), "笔成交")
print(ticks.head())
```

`head()` 只限制本地显示，减少下载量要在请求中选时段和字段。查逐笔委托用 `orders`，查十档快照用 `quotes`，不同通道要选对应的字段。参见 [SDK 的集合竞价、跨日查询与缓存示例](https://github.com/submato/a-share-level2-python#readme)。

**email**：**lukalaoban@gmail.com**。 【回复不及时】

**telegram**： https://t.me/xhsdatasever 【回复更及时】

## 数据集包含什么？

A股 Level2 数据比基础 Level-1 行情提供更深的盘口和更细的事件粒度。本项目采用按证券、日期分区的 CSV 结构，每个交易日包含以下三类数据：

| 数据通道 | 文件名 | 主要内容 | 典型用途 |
|---|---|---|---|
| 十档行情快照 | `行情.csv` | 买卖各 10 档价格与数量、成交价量额、开高低前收等 | 盘口深度、价差、流动性、订单簿不平衡 |
| 逐笔委托 | `逐笔委托.csv` | 委托编号、买卖方向、委托价格、委托数量 | 订单流、挂单行为、撤单研究 |
| 逐笔成交 | `逐笔成交.csv` | 成交编号、成交价格与数量、买卖序号、成交/撤单标记 | 成交方向、冲击成本、事件级回测 |

![002463.SZ 2026-07-24 10:00:00 十档盘口真实快照](docs/assets/orderbook-snapshot.png)

### 实测单日样本与沪深口径说明

仓库内 `DEMO.SZ` 为合成演示样例（61/10/12 列，UTF-8），仅用于跑通解析流程。以下为实盘归档文件（`2026-07-24`）的实测统计与常见口径差异：

| 实测标的（2026-07-24） | `行情.csv`（66 列） | `逐笔委托.csv`（10 列） | `逐笔成交.csv`（12 列） |
|---|---:|---:|---:|
| `002463.SZ`（深交所） | 4,830 行 · ~1.93 MB | 304,209 行 · ~19.18 MB | 265,659 行 · ~20.17 MB |
| `600183.SH`（上交所） | 4,935 行 · ~1.96 MB | 424,904 行 · ~26.71 MB | 247,280 行 · ~19.76 MB |

| 口径项 | 实测规则与注意事项 |
|---|---|
| 文件编码与尾逗号 | 历史实盘 CSV 多为 `GB18030` 编码，且行尾常带一个空字段尾逗号（`pandas` 直接读取会出现 `Unnamed` 空列，需剔除） |
| `行情.csv` 列数 | 实盘文件共 66 个有效字段（相比 `DEMO.SZ` 61 列多出 `不加权指数`、`品种总数`、`上涨品种数`、`下跌品种数`、`持平品种数` 5 个指数统计列，普通个股通常为 0） |
| 价格单位 | 价格字段常以整数 × `10000` 存储（如 `1153000` 表示 `115.30` 元），解析时按需除以 `10000.0` |
| 时间格式 | `HHMMSSmmm`（如 `93000000` 补零为 `093000000`，表示 `09:30:00.000`）；十档快照连续竞价约 3 秒一笔，逐笔事件时间精度 10ms |
| 沪市撤单口径 | 上交所撤单记录在 `逐笔委托.csv` 中，表现为 `委托类型 = D`（新增挂单为 `A`）；`逐笔成交.csv` 中 `成交代码` 可能为空字节 `\x00` |
| 深市撤单口径 | 深交所撤单记录在 `逐笔成交.csv` 中，表现为 `成交代码 = C`（正常成交为 `0`）；`逐笔委托.csv` 中 `委托类型` 常见为 `0`（限价）、`1`（市价）、`U`（本方最优） |

完整字段表、编码和质量校验清单见 [A-Share Level2 Schema](docs/schema.md)。

## 数据覆盖范围

整包库存和 API 可查范围不同。以下月份和价格为 2026-12-26 的整包信息：

| 范围 | 覆盖情况 | 获取方式 |
|---|---|---|
| GitHub 演示样例 | `DEMO.SZ`，日期 `2025-01-02` | 直接克隆本仓库 |
| 网站免费数据 | `2026-09` 至 `2026-11` | 注册登录后免费获取 |
| 限时特惠 | `2026-06` 至 `2026-11`，共 6 个月 | 网站购买，¥9.9 |
| 作者维护的历史库存 | 沪深 A 股 `2017` 年至今；具体股票和交易日需确认 | 网站选择数据范围 |

实际免费月份和价格以[网站下载页](https://level2.dataflowserver.org/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=ashare_l2_coverage#free-downloads)为准。API 可查日期还取决于具体证券和通道。

## 快速开始

### 1. 克隆演示数据

```bash
git clone https://github.com/submato/ashare-l2.git
cd ashare-l2
```

目录按证券代码和交易日组织：

```text
data/
  {SYMBOL}/                 # 例如 300476.SZ
    l2/
      YYYYMMDD/
        行情.csv            # 十档盘口快照
        逐笔委托.csv         # Order-by-order
        逐笔成交.csv         # Tick-by-tick
```

### 2. 如何读取 CSV？

仓库中的 `DEMO.SZ` 样例使用 UTF-8；历史文件常见 GBK 编码。下面的读取函数会依次尝试两种编码：

```python
from pathlib import Path

import pandas as pd


def read_l2_csv(path):
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unsupported CSV encoding: {path}")


quotes = read_l2_csv("data/DEMO.SZ/l2/20250102/行情.csv")
orders = read_l2_csv("data/DEMO.SZ/l2/20250102/逐笔委托.csv")
trades = read_l2_csv("data/DEMO.SZ/l2/20250102/逐笔成交.csv")
```

> [!CAUTION]
> Wind 风格导出中的价格常见为整数乘以 `10000`（例如 `1153000` 表示 `115.30` 元），但不同来源的单位和标记值可能不同。请先核对数据源说明和抽样记录，不要直接对所有价格字段执行固定缩放。

### 3. 一键清洗并转为 Parquet / DuckDB

仓库自带 [`scripts/l2_to_parquet.py`](scripts/l2_to_parquet.py)，可自动处理 `UTF-8 / GB18030` 编码、剔除行尾空列与 `\x00` 空字节、时间字段补零、按股票和日期筛选，并输出 zstd 压缩的 Parquet（支持直接挂载到 DuckDB 查询）：

```bash
pip install pandas pyarrow

# 1) 直接转换仓库自带演示数据
python scripts/l2_to_parquet.py --input data --output parquet_out --scale-price

# 2) 按指定股票与日期范围批量转换实盘归档目录
python scripts/l2_to_parquet.py \
  --input /path/to/your_l2_data \
  --output /path/to/parquet_out \
  --symbols 002463.SZ,600183.SH \
  --start-date 20260701 \
  --end-date 20260731 \
  --scale-price

# 3) 可选：用 DuckDB 直接查询生成的 Parquet（或加 --duckdb l2.duckdb 自动建视图）
duckdb -c "SELECT 万得代码, 自然日, 时间, 成交价, 申买价1, 申卖价1 FROM read_parquet('parquet_out/quotes/**/*.parquet') LIMIT 10;"
```

## 适合哪些研究场景？

- **量化交易与高频研究**：构造价差、盘口斜率、订单簿不平衡、主动买卖等因子。
- **市场微观结构分析**：研究流动性、价格发现、撤单行为和订单流毒性。
- **事件级回测**：用逐笔委托和逐笔成交重建事件序列；是否能重建完整订单簿取决于数据源字段完整性。
- **机器学习特征工程**：从十档快照和 tick 数据生成时序、深度与成交特征。
- **数据工程测试**：验证 GBK/UTF-8 CSV 解析、日分区导入、列式存储转换与质量检查流程。

本仓库不提供交易建议、收益保证或可直接用于实盘的策略。Level-2 历史数据也可能包含停牌、缺失记录、异常值、复权差异和数据源特有编码，研究前应执行质量检查。

## 数据质量与许可

- **来源与格式**：文档描述的是 Wind 风格 CSV；不同导出批次可能存在字段、编码或单位差异。
- **演示数据**：`DEMO.SZ` 仅用于展示结构和解析方式，不能用于投资研究结论。
- **代码与文档许可**：本仓库代码和文档采用 [MIT License](LICENSE)。
- **行情数据权利**：MIT License 不自动覆盖交易所或数据商提供的行情数据。下载、再分发、商用或公开展示前，请自行确认交易所、供应商和所在地区的授权要求。
- **维护与勘误**：字段解释或链接有误时，可提交 Issue；数据范围与获取问题请发送邮件。

更完整的数据来源、局限和推荐用途见 [数据卡（Data Card）](docs/data-card.md)。

## 常见问题

### A股 Level2 实时查询 API 能看今天盘中的行情吗？

不能。这里的「实时查询」指收到请求后按条件提取**已入库的历史记录**，不订阅交易所实时行情。要研究历史盘口，用 `quotes`；要看每一笔成交，用 `trades`；要看委托事件，用 `orders`。

### 免费样例、网盘下载和 Python API 怎么收费？

固定的 100 笔成交样例免费且无需登录。指定免费月份的全市场文件需登录领取。自选证券和日期的 API 查询使用独立流量包，命中本地缓存不重复扣量。购买整包不含 API 额度。

### 这个仓库提供免费的 A股 Level2 数据吗？

是。仓库免费提供可直接克隆的演示样例；网站免费提供 2026 年 9 月至 11 月的 A股 Level2 数据。GitHub 不承载全量文件，其他日期和股票范围可在[数据下载入口](#免费数据下载链接)选择。代码与文档使用 MIT License，行情数据本身可能受独立授权条款约束。

### 数据是否覆盖上海证券交易所和深圳证券交易所？

作者维护的历史库存描述为沪深 A 股 2017 年至今，因此目标范围包括上海和深圳市场。公开下载包是否包含某只股票、某个市场或某个交易日，应以实际文件清单为准，并在使用前抽样验证。

### Level-1 和 Level-2 行情有什么区别？

Level-1 通常只提供较浅的最优买卖报价和基础成交信息；Level-2 可提供更深的多档盘口，以及逐笔委托、逐笔成交等更细粒度事件。本项目记录十档买卖盘，并分别存储行情快照、逐笔委托和逐笔成交。

### 可以直接用于实盘或商业产品吗？

不建议未经验证直接用于实盘。使用者需要检查完整性、时间排序、价格单位、异常值和授权范围。商业使用尤其需要确认行情数据的交易所与供应商许可；仓库的 MIT License 只适用于代码和文档。

### 如何引用这个数据仓库？

GitHub 会识别仓库根目录的 [`CITATION.cff`](CITATION.cff)。引用时建议注明仓库名称、URL、访问日期，以及实际使用的数据月份、股票范围和数据来源。

<a id="english-summary"></a>

<details>
<summary><strong>English summary</strong></summary>

**ashare-l2 documents and indexes historical Level2 (Level-2 / L2) data for China A-shares.** The repository contains a synthetic `DEMO.SZ` sample with 10-level order book snapshots, order-by-order records and tick-by-tick trades in daily CSV partitions. The repository itself does not host the complete historical archive.

- **Markets:** Shanghai Stock Exchange (SSE) and Shenzhen Stock Exchange (SZSE), subject to archive availability.
- **Historical data API:** [Use the Python SDK](https://github.com/submato/a-share-level2-python) to request one symbol, date range, time window and selected fields. The fixed 100-trade sample is free. Custom queries are metered separately from bulk downloads. No streaming or intraday live data.
- **Maintainer-stated coverage:** 2017 to present; confirm exact symbols and trading dates before purchase or research.
- **Free website download:** September-November 2026 after registration.
- **Paid ranges:** June-November 2026 for ¥9.9; calendar year 2026 for ¥99; multi-year and full-history packages are also available.
- **Formats:** Wind-style CSV; historical files are commonly GBK encoded, while the included demo is UTF-8.
- **Use cases:** quantitative finance, limit order book research, market microstructure, order flow analysis, high-frequency data engineering and event-driven backtesting.
- **Important limitation:** market-data licensing is separate from the MIT license covering repository code and documentation.

For field definitions, see the [schema reference](docs/schema.md). For provenance, intended use and limitations, see the [data card](docs/data-card.md).

</details>

## 存储建议

完整 Level-2 数据体积很大，普通 Git 仓库不适合保存全量历史。GitHub 建议单文件保持在 50 MB 以下，并拒绝大于 100 MB 的普通 Git 对象。大规模数据应使用 Git LFS、GitHub Releases 或 OSS/S3/R2 等对象存储，本仓库只维护索引、文档和小型样例。

## 贡献与联系

- 字段修正、解析示例和文档改进：提交 [Issue](https://github.com/submato/ashare-l2/issues) 或 Pull Request。
- 数据范围、下载和合作：**lukalaoban@gmail.com**
- Repository: <https://github.com/submato/ashare-l2>
