from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from energy_commodity_shock_monitor.analytics import build_dashboard_payload  # noqa: E402
from energy_commodity_shock_monitor.dataset import default_dataset_path, load_records, write_json  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, default=default_dataset_path(PROJECT_ROOT))
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "artifacts" / "dashboard_snapshot.json",
    )
    args = parser.parse_args()

    records = load_records(args.csv)
    payload = build_dashboard_payload(records)
    payload["source_csv"] = str(args.csv.resolve())
    write_json(args.output, payload)
    print(f"Wrote dashboard snapshot to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

