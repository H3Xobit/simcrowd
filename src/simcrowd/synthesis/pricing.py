"""Van Westendorp pricing from raw responses (pandas only, never LLM math)."""

from __future__ import annotations

from typing import Any

import pandas as pd

_PRICE_COLUMNS = ("cheap", "bargain", "expensive", "too_expensive")


def van_westendorp(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Expect keys cheap/bargain/expensive/too_expensive numeric strings.

    `cheap` is the too-cheap price and `bargain` is the good-value price.
    The optimal price is where the too-cheap and too-expensive shares meet.
    The indifference price is where the bargain and expensive shares meet.
    """
    if not rows:
        return {"ok": False, "reason": "no rows"}
    df = pd.DataFrame(rows)
    for col in _PRICE_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=list(_PRICE_COLUMNS))
    if df.empty:
        return {"ok": False, "reason": "no numeric prices"}
    # A row only counts when the four prices are in order. Ties stay.
    # pricesensitivitymeter drops inconsistent rows; Displayr does the same
    # and still keeps identical neighbors.
    df = df[
        (df["cheap"] <= df["bargain"])
        & (df["bargain"] <= df["expensive"])
        & (df["expensive"] <= df["too_expensive"])
    ]
    if df.empty:
        return {"ok": False, "reason": "no numeric prices"}
    points = sorted({float(v) for col in _PRICE_COLUMNS for v in df[col]})
    curve = []
    for x in points:
        curve.append(
            {
                "price": x,
                "too_cheap": _share_at_least(df["cheap"], x),
                "bargain": _share_at_least(df["bargain"], x),
                "expensive": _share_at_most(df["expensive"], x),
                "too_expensive": _share_at_most(df["too_expensive"], x),
            }
        )
    return {
        "ok": True,
        "n": int(len(df)),
        "optimal_price_point": _crossing(curve, "too_cheap", "too_expensive"),
        "indifference_price_point": _crossing(curve, "bargain", "expensive"),
        "curve": curve,
    }


def _share_at_least(series: pd.Series, price: float) -> float:
    return float((series >= price).mean())


def _share_at_most(series: pd.Series, price: float) -> float:
    return float((series <= price).mean())


def _crossing(curve: list[dict[str, float]], left: str, right: str) -> float:
    """Lowest price where the two shares cross, interpolated on the price grid."""
    found: list[float] = []
    for i in range(len(curve) - 1):
        x1 = curve[i]["price"]
        x2 = curve[i + 1]["price"]
        d1 = curve[i][left] - curve[i][right]
        d2 = curve[i + 1][left] - curve[i + 1][right]
        if d1 == 0:
            found.append(x1)
        elif d2 == 0:
            found.append(x2)
        elif (d1 > 0 > d2) or (d1 < 0 < d2):
            t = d1 / (d1 - d2)
            found.append(x1 + t * (x2 - x1))
    if found:
        return min(found)
    return min(curve, key=lambda row: (abs(row[left] - row[right]), row["price"]))["price"]
