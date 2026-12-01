# A股 Level2 数据 | A股Level2行情数据与下载索引（ashare-l2）

[![License: MIT](https://img.shields.io/badge/code%20%26%20docs-MIT-2ea44f.svg)](LICENSE)
[![Data Format](https://img.shields.io/badge/data-CSV-0969da.svg)](docs/schema.md)
[![Markets](https://img.shields.io/badge/markets-SSE%20%7C%20SZSE-d1242f.svg)](#数据集包含什么)

**ashare-l2 是中国 A股Level2数据（A股 Level2 / Level-2 / L2 行情数据）的公开索引、字段规范与演示样例仓库**，覆盖沪深A股十档盘口快照、逐笔委托（Order-by-Order）和逐笔成交（Tick-by-Tick）CSV，支持 2017 年至今与每日增量更新，适用于量化交易研究、高频因子挖掘、市场微观结构分析、订单簿与订单流研究以及论文实证回测。

**如果你的分钟级策略没效果、回撤数据也不好，不妨来试试 A股 Level2 逐笔与十档数据。**

> English: `ashare-l2` is an open index, schema reference, and sample dataset for China A-share Level2 (Level-2 / L2) market data, including 10-level limit order book snapshots, order-by-order events, and tick-by-tick trades for SSE and SZSE.

[数据下载](#免费数据下载链接) · [字段说明](docs/schema.md) · [数据卡](docs/data-card.md) · [Python 读取示例](#如何读取-csv) · [常见问题](#常见问题) · [英文简介](#english-summary)



## 免费数据下载链接

GitHub 仓库只包含合成演示样例，不托管全量数据。网站提供的都是 **A股 Level2 数据（股票 Level2 / L2 CSV 文件，覆盖 2017 年至今并按交易日更新）**，内容包括十档行情快照、逐笔委托和逐笔成交；不是实时行情 API。

- **免费数据**：2026 年 9 月至 11 月，共 3 个月；注册登录后免费获取。
- **限时特惠**：2026 年 6 月至 11 月，共 6 个月，¥9.9（购买后 7 天内升级全年 / 近 3 年 / 近 5 年 / 全历史买断，均可全额抵扣 ¥9.9）。
- **2026 全年**：2026 年 1 月至 12 月，¥99。
- **近 3 年 / 近 5 年**：2024–2026 年 ¥299；2022–2026 年 ¥599。
- **全历史买断**：2017 年至今，¥1888；后续每日更新不再另行收费。
- **单月增量**：2026 年 12 月 ¥29.9；2027 年起 ¥30/月，按月手动购买，不自动续费。

文件较大，建议下载后先校验目录、编码和字段，再批量导入数据库或回测系统。

**[前往 DataFlow 获取免费数据或选择付费范围](https://level2.dataflowserver.org/?utm_source=github&utm_medium=repository&utm_campaign=level2_2026_q4&utm_content=ashare_l2_readme)**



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

这里需要区分三个范围，避免把演示文件误认为完整数据集：

| 范围 | 覆盖情况 | 获取方式 |
|---|---|---|
| GitHub 演示样例 | `DEMO.SZ`，日期 `2025-01-02` | 直接克隆本仓库 |
| 网站免费数据 | `2026-09` 至 `2026-11` | 注册登录后免费获取 |
| 限时特惠 | `2026-06` 至 `2026-11`，共 6 个月 | 网站购买，¥9.9 |
| 作者维护的历史库存 | 沪深 A 股 `2017` 年至今；具体股票和交易日需确认 | 网站选择数据范围 |

公开数据计划按存储条件滚动更新，实际可用月份始终以本 README 的下载表为准。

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

## 相关检索词

A股Level2、A股Level2数据、Level2数据、股票level2数据、A股L2数据、Level2行情数据、Level2历史数据、沪深Level2、十档盘口快照、逐笔委托、逐笔成交、tick数据、订单簿数据、高频量化数据、China A-share Level2 data、A-share Level-2 market data、limit order book、tick-by-tick、order-by-order。
