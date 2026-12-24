# Python SDK 接入

[返回首页](../README.md) · [无需密钥的本地样例](../examples/replay.py) · [字段字典](./fields.md)

只查看随附 CSV 或运行订单复盘示例，无需安装客户 SDK。下载其他证券或交易日时，请先取得客户 SDK 压缩包和个人密钥。下面的命令在解压后的 SDK 目录中执行。

## 第一次使用

建议使用 Python 3.11 至 3.13。打开含有 `download.py` 的目录，在终端中执行以下两行。

```bash
python -m pip install -r requirements.txt
python quota.py
```

按提示粘贴密钥并回车，输入时屏幕不显示字符。验证后可查看已开通品种、有效期及今日剩余额度。在 Windows 上，同一系统用户通常只需输入一次。更换密钥运行 `python login.py`，退出运行 `python login.py --logout`。

## 批量取数

编辑 `symbols.txt`，每行一个证券代码，保留前导零。请只填写已开通的品种。

```text
600000.SH
000006.SZ
```

取 2023 年 12 月 18 日的两张基础表并导出 CSV。

```bash
python download.py 20231218 --csv
```

结果在 `data/20231218/`。每只证券各有 `order_book.csv` 和 `tick_events.csv` 两类文件，文件名前带代码和日期。保留同目录的 `.l2` 和 `.sha256` 文件，便于离线读取。再次运行会跳过本地已完整保存的文件。

一只证券一个交易日的十档和逐笔合计 **1 股次**。同一账户在同一自然日内重新下载同一份数据只计一次，额度按北京时间零点重置。上面两只股票各取一天，首次成功取齐合计 2 股次。以 `python quota.py` 显示的权限和剩余额度为准。

## 在 Python 中直接使用

```python
from l2_relay.client import L2Client

api = L2Client()
book, events = api.get_l2("600000.SH", "20231218")
print(book.shape, events.shape)
print(events[["event_time", "event_code", "volume", "sequence"]].head())
```

也可以只读本地快照，再分块遍历逐笔。大文件无须一次全部放入内存。

```python
from l2_relay.batch import read_order_book, iter_tick_events

args = ("data", "600000.SH", "20231218")
book = read_order_book(*args)
count = 0
for part in iter_tick_events(*args, block_size=50000):
    count += int(part["event_code"].isin(["00", "0H"]).sum())
print("快照行数", len(book), "成交笔数", count)
```

## 查看四张清洗表

仓库中的 [四张样例表](../README.md#四张清洗表) 可以直接打开。已领取独立转换工具的用户，将 `clean.py` 放在 SDK 目录后，可以执行以下命令。

```bash
python clean.py data/20231218/600000.SH_20231218_tick_events.csv
```

默认输出到 `data/20231218/cleaned/`，包含 `orders`、`trades`、`restored`、`order_flows`。本地转换不额外计股次。重新转换会更新同名结果。

## 常见情况

| 现象 | 处理方法 |
| --- | --- |
| HTTP 401 | 运行 `python login.py`，重新输入密钥 |
| HTTP 403 | 核对账户有效期和清单中的品种权限 |
| HTTP 409，提示日额度不足 | 运行 `python quota.py`，缩短清单或等待重置 |
| HTTP 429 | 降低请求频率，按提示等待后重试 |
| 有成交但找不到委托 | 查看 [历史记录与字段口径](./notes.md)，保留未知值 |

不要把个人密钥写进源码、证券清单或公开问题描述。反馈问题时提供证券代码、交易日期和报错信息即可。
