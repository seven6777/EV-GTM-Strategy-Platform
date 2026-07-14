import re
from typing import Iterable, Tuple

import pandas as pd


def percentile_score(values: pd.Series, higher_is_better: bool = True) -> pd.Series:
    """Return stable 0–100 percentile scores, preserving average ranks for ties."""
    numeric = pd.to_numeric(values, errors="raise").astype(float)
    if len(numeric) <= 1 or numeric.nunique() == 1:
        scores = pd.Series(50.0, index=numeric.index)
    else:
        ranks = numeric.rank(method="average")
        scores = (ranks - 1.0) / (len(numeric) - 1.0) * 100.0
    return scores if higher_is_better else 100.0 - scores


def penetration_stage(value: float, stages: Iterable[dict]) -> Tuple[str, float]:
    for stage in stages:
        if float(value) < float(stage["max_exclusive"]):
            return str(stage["name"]), float(stage["score"])
    raise ValueError(f"NEV penetration {value} 不在配置阶段范围内")


def normalize_brand(value: str, aliases: dict) -> str:
    normalized = re.sub(r"\s+", "", str(value)).lower()
    return aliases.get(normalized, normalized)


def clamp(value: float, minimum: float = 0.0, maximum: float = 100.0) -> float:
    return max(minimum, min(maximum, float(value)))

