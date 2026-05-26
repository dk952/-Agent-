"""Data analysis tools."""

from typing import Any
import json


def analyze_trend(data_points: list[dict], value_key: str = "value") -> str:
    """Analyze trend from a series of data points.

    Args:
        data_points: List of dicts with 'label' and value_key
        value_key: Key for the value field in each data point

    Returns:
        Trend analysis text
    """
    if not data_points or len(data_points) < 2:
        return "数据点不足，无法分析趋势。"

    values = [d.get(value_key, 0) for d in data_points if isinstance(d.get(value_key), (int, float))]
    if not values:
        return "无法从数据中提取数值。"

    change = values[-1] - values[0]
    pct = (change / values[0] * 100) if values[0] != 0 else 0

    direction = "上升" if change > 0 else "下降" if change < 0 else "持平"
    return f"趋势: {direction}，变动幅度: {abs(change):.2f} ({abs(pct):.1f}%)，从 {values[0]:.2f} 到 {values[-1]:.2f}"


def summarize_stats(data: list[dict], numeric_keys: list[str]) -> str:
    """Compute basic statistics for numeric fields."""
    if not data or not numeric_keys:
        return "无数据"

    lines = ["## 数据统计摘要\n"]
    for key in numeric_keys:
        values = [d.get(key, 0) for d in data if isinstance(d.get(key), (int, float))]
        if not values:
            continue
        avg = sum(values) / len(values)
        lines.append(f"- **{key}**: 平均值={avg:.2f}, 最大值={max(values):.2f}, 最小值={min(values):.2f}, 总数={len(values)}")

    return "\n".join(lines)
