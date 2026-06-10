from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

import sys


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from energy_commodity_shock_monitor.analytics import scenario_projection  # noqa: E402


SNAPSHOT_PATH = PROJECT_ROOT / "artifacts" / "dashboard_snapshot.json"


@st.cache_data(show_spinner=False)
def load_snapshot() -> dict[str, object]:
    return json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))


def fmt_pct(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value * 100:.2f}%"


def fmt_num(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value:,.2f}"


def main() -> None:
    st.set_page_config(page_title="Energy Commodity Shock Monitor", page_icon="🛢️", layout="wide")
    st.title("Energy Commodity Shock Monitor")
    st.caption("Interactive monitoring for oil and refined-product price shocks using EIA-derived Kaggle data.")

    if not SNAPSHOT_PATH.exists():
        st.error("Snapshot missing. Run `python scripts/build_dashboard_snapshot.py` first.")
        st.stop()

    snapshot = load_snapshot()
    products = snapshot["products"]
    summary = snapshot["dataset_summary"]

    st.sidebar.header("Controls")
    selected = st.sidebar.selectbox(
        "Commodity",
        options=products,
        index=0,
        format_func=lambda row: row["product"],
    )
    scenario_price = st.sidebar.number_input(
        "Hypothetical next price",
        value=float(selected["latest_price"]),
        step=1.0,
    )
    alert_threshold = st.sidebar.slider(
        "Absolute daily shock alert threshold (%)",
        min_value=1,
        max_value=20,
        value=5,
    )

    proj = scenario_projection(float(selected["latest_price"]), selected["ma_20"], scenario_price)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Latest Price", f"{selected['latest_price']:,.2f}")
    c2.metric("1-Day Change", fmt_pct(selected["day_change_pct"]))
    c3.metric("20-Day Z-Score", fmt_num(selected["z_score_20"]))
    c4.metric("20-Day Volatility", fmt_pct(selected["trailing_20d_volatility"]))

    d1, d2, d3 = st.columns(3)
    d1.metric("Scenario Shock vs Latest", fmt_pct(proj["shock_pct_vs_latest"]))
    d2.metric("Scenario Delta vs 20D Mean", fmt_num(proj["delta_vs_ma20"]))
    d3.metric("Scenario Delta vs 20D Mean (%)", fmt_pct(proj["delta_pct_vs_ma20"]))

    st.subheader("Dataset Summary")
    st.write(summary)

    st.subheader("Commodity Details")
    st.write(
        {
            "product": selected["product"],
            "unit": selected["price_unit_hint"],
            "coverage": f"{selected['start_date']} to {selected['end_date']}",
            "record_count": selected["record_count"],
            "20_day_mean": selected["ma_20"],
            "60_day_mean": selected["ma_60"],
            "historical_range": [selected["min_price"], selected["max_price"]],
        }
    )

    st.subheader("Top Historical Shocks")
    shocks = [
        {
            "trade_date": row["trade_date"],
            "price": row["price"],
            "prev_price": row["previous_price"],
            "daily_return_pct": row["daily_return"] * 100,
            "alert": "YES" if abs(row["daily_return"]) * 100 >= alert_threshold else "",
        }
        for row in selected["top_shocks"]
    ]
    st.dataframe(shocks, use_container_width=True, hide_index=True)

    st.subheader("Portfolio Use Case")
    st.markdown(
        "- Monitor regime shifts across crude and refined products.\n"
        "- Stress test hypothetical next-day prices against rolling history.\n"
        "- Use the same deployment pattern as the demand project: local app now, hosted deployment next."
    )


if __name__ == "__main__":
    main()

