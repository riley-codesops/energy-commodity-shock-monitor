from __future__ import annotations

import math
from collections import defaultdict
from statistics import mean, pstdev

from .dataset import PriceRecord


def group_by_product(records: list[PriceRecord]) -> dict[str, list[PriceRecord]]:
    grouped: dict[str, list[PriceRecord]] = defaultdict(list)
    for record in records:
        grouped[record.product].append(record)
    for product_records in grouped.values():
        product_records.sort(key=lambda row: row.trade_date)
    return dict(sorted(grouped.items()))


def percent_change(current: float, previous: float) -> float | None:
    if previous == 0:
        return None
    return (current - previous) / previous


def rolling_stats(values: list[float], window: int) -> tuple[float | None, float | None]:
    if len(values) < window:
        return None, None
    window_values = values[-window:]
    avg = mean(window_values)
    sigma = pstdev(window_values) if len(window_values) > 1 else 0.0
    return avg, sigma


def top_shocks(product_records: list[PriceRecord], limit: int = 10) -> list[dict[str, object]]:
    shocks: list[dict[str, object]] = []
    for previous, current in zip(product_records, product_records[1:]):
        change = percent_change(current.price, previous.price)
        if change is None:
            continue
        shocks.append(
            {
                "trade_date": current.trade_date.isoformat(),
                "price": current.price,
                "previous_price": previous.price,
                "daily_return": change,
                "absolute_daily_return": abs(change),
            }
        )
    shocks.sort(key=lambda row: row["absolute_daily_return"], reverse=True)
    return shocks[:limit]


def summarize_product(product_records: list[PriceRecord]) -> dict[str, object]:
    latest = product_records[-1]
    prices = [record.price for record in product_records]
    latest_price = latest.price
    previous_day = prices[-2] if len(prices) >= 2 else None
    previous_week = prices[-6] if len(prices) >= 6 else None
    ma_20, sd_20 = rolling_stats(prices, 20)
    ma_60, sd_60 = rolling_stats(prices, 60)

    z_score_20 = None
    if ma_20 is not None and sd_20 not in (None, 0.0):
        z_score_20 = (latest_price - ma_20) / sd_20

    trailing_20_vol = None
    if len(prices) >= 21:
        returns = [
            percent_change(current, previous)
            for previous, current in zip(prices[-21:-1], prices[-20:])
        ]
        clean_returns = [value for value in returns if value is not None]
        if clean_returns:
            trailing_20_vol = pstdev(clean_returns)

    return {
        "product": latest.product,
        "product_id": latest.product_id,
        "series": latest.series,
        "series_id": latest.series_id,
        "record_count": len(product_records),
        "start_date": product_records[0].trade_date.isoformat(),
        "end_date": latest.trade_date.isoformat(),
        "latest_price": latest_price,
        "price_unit_hint": infer_unit_hint(latest.product),
        "day_change_pct": None if previous_day is None else percent_change(latest_price, previous_day),
        "week_change_pct": None if previous_week is None else percent_change(latest_price, previous_week),
        "ma_20": ma_20,
        "ma_60": ma_60,
        "z_score_20": z_score_20,
        "trailing_20d_volatility": trailing_20_vol,
        "min_price": min(prices),
        "max_price": max(prices),
        "top_shocks": top_shocks(product_records),
    }


def infer_unit_hint(product: str) -> str:
    lowered = product.lower()
    if "crude" in lowered:
        return "USD per barrel"
    return "USD per gallon"


def build_dashboard_payload(records: list[PriceRecord]) -> dict[str, object]:
    grouped = group_by_product(records)
    products = [summarize_product(product_records) for product_records in grouped.values()]
    most_recent = max(row["end_date"] for row in products)
    highest_vol = max(
        products,
        key=lambda row: -1.0 if row["trailing_20d_volatility"] is None else row["trailing_20d_volatility"],
    )
    highest_shock = max(
        products,
        key=lambda row: 0.0 if row["z_score_20"] is None else abs(float(row["z_score_20"])),
    )
    return {
        "dataset_summary": {
            "product_count": len(products),
            "row_count": len(records),
            "latest_trade_date": most_recent,
            "highest_volatility_product": highest_vol["product"],
            "highest_z_score_product": highest_shock["product"],
        },
        "products": products,
    }


def scenario_projection(latest_price: float, baseline_mean: float | None, scenario_price: float) -> dict[str, float | None]:
    shock_pct = percent_change(scenario_price, latest_price)
    delta_vs_ma20 = None if baseline_mean is None else scenario_price - baseline_mean
    delta_pct_vs_ma20 = None if baseline_mean in (None, 0) else (scenario_price - baseline_mean) / baseline_mean
    return {
        "shock_pct_vs_latest": shock_pct,
        "delta_vs_ma20": delta_vs_ma20,
        "delta_pct_vs_ma20": delta_pct_vs_ma20,
    }

