from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from energy_commodity_shock_monitor.dataset import (  # noqa: E402
    default_dataset_path,
    load_records,
    records_preview,
    write_json,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, default=default_dataset_path(PROJECT_ROOT))
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "artifacts" / "validation_summary.json",
    )
    args = parser.parse_args()

    records = load_records(args.csv)
    product_counts = Counter(record.product for record in records)
    summary = {
        "source_csv": str(args.csv.resolve()),
        "row_count": len(records),
        "product_count": len(product_counts),
        "products": product_counts.most_common(),
        "start_date": min(record.trade_date for record in records).isoformat(),
        "end_date": max(record.trade_date for record in records).isoformat(),
        "preview": records_preview(records),
    }
    write_json(args.output, summary)
    print(f"Wrote validation summary to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

