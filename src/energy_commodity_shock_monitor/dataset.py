from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Iterable


@dataclass(slots=True)
class PriceRecord:
    trade_date: date
    product: str
    product_id: str
    series: str
    series_id: str
    price: float


def default_dataset_path(project_root: Path) -> Path:
    return (
        project_root.parent.parent
        / ".downloads"
        / "wti_crude_oil_prices"
        / "eia_energy_prices.csv"
    )


def load_records(csv_path: Path) -> list[PriceRecord]:
    records: list[PriceRecord] = []
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            records.append(
                PriceRecord(
                    trade_date=datetime.strptime(row["Date"], "%Y-%m-%d").date(),
                    product=row["Product"],
                    product_id=row["ProductID"],
                    series=row["Series"],
                    series_id=row["SeriesID"],
                    price=float(row["Price"]),
                )
            )
    return records


def records_preview(records: Iterable[PriceRecord], limit: int = 5) -> list[dict[str, object]]:
    preview = []
    for record in list(records)[:limit]:
        payload = asdict(record)
        payload["trade_date"] = record.trade_date.isoformat()
        preview.append(payload)
    return preview


def write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")

