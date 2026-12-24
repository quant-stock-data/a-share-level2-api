<p align="center"><a href="./README.md">简体中文</a> · <b>English</b></p>

<img src="./assets/level2-en.svg" width="100%" alt="Ten levels of bid and ask volume for 600000.SH at 09:30:11 on December 18, 2023.">

# Shanghai and Shenzhen Level 2 data and order replay

Explore historical ten-level quotes and order events for stocks, ETFs, listed open-end funds (LOFs) and convertible bonds. The Python SDK returns two tables. Four additional tables let you follow individual orders, executions and cancellations.

[CSV samples](#csv-samples) · [Run locally](#run-locally) · [Python SDK](#python-sdk) · [Coverage](#coverage) · [Contact](#contact)

## How did an order sell 42,000 shares when only 800 reached the book?

On December 18, 2023, sell order **343020** in `600000.SH` matched against resting bids before the remaining shares entered the book.

| Local time | What happened | Shares traded | Shares resting |
| --- | --- | ---: | ---: |
| 09:30:11.610 | 18 executions before the add event | 41,200 | — |
| 09:30:11.610 | Residual quantity entered the book | — | 800 |
| 09:30:11.760 | 3 more executions | 600 | 200 |
| 09:30:12.160 | Final execution | 200 | 0 |

All 22 executions took place at CNY 6.56, for a total of CNY 275,520. The first 18 executions share a timestamp with the add event. Use `sequence` within the same stream to determine their order.

## CSV samples

These are excerpts for one security on one trading day. The snapshot excerpt and the selected order chains cover different parts of the session. Row counts below refer only to the samples.

| Table | One row per | Columns | Rows |
| --- | --- | ---: | ---: |
| [order_book](./samples/base/600000.SH_20231218_order_book.csv) | Snapshot of ten bid and ask levels, aggregate volume and best-price queues | 51 | 100 |
| [tick_events](./samples/base/600000.SH_20231218_tick_events.csv) | Order, execution or cancellation event | 12 | 173 |
| [orders](./samples/derived/600000.SH_20231218_orders.csv) | Visible order add or cancellation | 20 | 73 |
| [trades](./samples/derived/600000.SH_20231218_trades.csv) | Execution with both order references | 19 | 100 |
| [restored](./samples/derived/600000.SH_20231218_restored.csv) | Execution enriched with both parent orders | 27 | 100 |
| [order_flows](./samples/derived/600000.SH_20231218_order_flows.csv) | Order with fills, cancellations and remaining quantity | 38 | 116 |

See the [field dictionary](./docs/fields.md), [worked example](./docs/walkthrough.md) and [data conventions](./docs/notes.md) in Chinese. Field identifiers are in English.

## Run locally

From the repository root, run the following commands with Python 3.10 or later. The example reads the bundled CSV files offline and requires only the standard library. Its console labels are in Chinese.

```bash
python examples/replay.py 343020
python examples/replay.py 273700
python examples/replay.py 345657
```

Order 273700 filled 1,800 of 2,800 shares before the seller cancelled the remaining 1,000. For order 345657 only two executions are visible. Together they establish a **lower bound** of 2,800 shares. Its fill ratio is unknown.

Do not sum parent order sizes across the rows of `restored`. Use `trades` for turnover and `order_flows` for order-level statistics. When backtesting, exclude information that only became available after the decision time.

## Python SDK

For other securities or dates, use the customer SDK and a personal access key. Run `python quota.py` in the SDK directory to check access. See the [setup guide](./docs/sdk.md) for installation and batch downloads.

```python
from l2_relay.client import L2Client

api = L2Client()
book, events = api.get_l2("600000.SH", "20231218")
print(book[["time", "bid_price_1", "ask_price_1"]].head())
print(events[["event_time", "event_code", "volume", "sequence"]].head())
```

## Coverage

The earliest known date is 2020-11-19. Both datasets have known gaps between 2022-07-01 and 2022-12-30, with availability resuming on 2023-01-03. Coverage varies by security. Some early Shanghai files contain only executions.

Stock quantities are in shares and fund quantities in units. For convertible bonds, check `qty_unit` and `amount_multiplier` before computing turnover. Store event codes such as `00` as text.

## Contact

**Website**　[www.aigoofish.top](https://www.aigoofish.top/)

QQ **2565473796** · WeChat official account **代码炒家阿凯**. Please mention GitHub and Level 2 when getting in touch. The customer SDK and the four-table conversion tool are supplied separately.
