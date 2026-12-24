"""Inspect an order in the included CSV excerpts. Python 3.10+, standard library."""

import argparse
import csv
from decimal import Decimal
from pathlib import Path


SAMPLES = Path(__file__).resolve().parents[1] / "samples"
PREFIX = "600000.SH_20231218_"


def read_table(table):
    folder = "base" if table in {"order_book", "tick_events"} else "derived"
    with (SAMPLES / folder / f"{PREFIX}{table}.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        yield from csv.DictReader(stream)


def inspect(ref, side):
    rows = [r for r in read_table("order_flows")
            if r["order_ref"] == ref and r["side"] == side]
    if len(rows) != 1:
        raise ValueError("样例中未找到唯一订单，请检查委托号与买卖方向。")
    flow = rows[0]
    leg = "sell" if side == "S" else "buy"

    def same_stream(row):
        return all(row[k] == flow[k] for k in ("symbol", "trade_date", "aux_code", "session"))

    orders = [r for r in read_table("orders") if same_stream(r)
              and r["side"] == side and r["order_ref"] == ref]
    trades = [r for r in read_table("trades") if same_stream(r)
              and r[f"{leg}_order_ref"] == ref]
    events = sorted(orders + trades, key=lambda r: int(r["sequence"]))
    qty = sum(int(r["qty"]) for r in trades)
    amount = sum((Decimal(r["price"]) * int(r["qty"]) * int(r["amount_multiplier"])
                  for r in trades), Decimal(0))
    if (len(trades) != int(flow["trade_count"]) or qty != int(flow["filled_qty"])
            or amount != Decimal(flow["filled_amount"])):
        raise ValueError("成交明细与汇总不一致，请核对样例文件。")
    return flow, events


def main():
    parser = argparse.ArgumentParser(description="复盘随附的 600000.SH 逐笔样例")
    parser.add_argument("order_ref", nargs="?", default="343020", help="委托号")
    parser.add_argument("--side", choices=("B", "S"), default="S", help="B 买，S 卖")
    args = parser.parse_args()
    try:
        flow, events = inspect(args.order_ref, args.side)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"{flow['symbol']}  {flow['trade_date']}  {flow['side']}  {flow['order_ref']}")
    print("时间          事件序号  事件        数量（股）")
    for row in events:
        print(f"{row['time']}  {row['sequence']:>8}  {row.get('event', '成交')}  {int(row['qty']):>12,}")
    known = flow["order_source"] == "order_record"
    size = f"{int(flow['order_qty']):,}" if known else f"至少 {int(flow['filled_qty']):,}"
    ratio = f"{Decimal(flow['fill_ratio']):.2%}" if flow["fill_ratio"] else "未知"
    print(f"委托 {size} 股，成交 {int(flow['filled_qty']):,} 股，共 {flow['trade_count']} 笔")
    print(f"成交金额 {Decimal(flow['filled_amount']):,.2f} 元，成交率 {ratio}")
    if known:
        print(f"撤单 {int(flow['cancelled_qty']):,} 股，账面剩余 {flow['remaining_qty']} 股")
    else:
        print("未见完整委托记录，原始申报量仅能确认下界。")


if __name__ == "__main__":
    main()
