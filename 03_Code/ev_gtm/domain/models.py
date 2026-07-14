from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class DataBundle:
    markets: pd.DataFrame
    products: pd.DataFrame
    channels: pd.DataFrame


@dataclass(frozen=True)
class CompanyCapability:
    brand_stage: str
    channel_capability: str
    capital_level: str
    direct_operation_capability: str

    def __post_init__(self) -> None:
        allowed = {
            "brand_stage": {"startup", "growth", "mature"},
            "channel_capability": {"low", "medium", "high"},
            "capital_level": {"low", "medium", "high"},
            "direct_operation_capability": {"low", "medium", "high"},
        }
        for field_name, values in allowed.items():
            value = getattr(self, field_name)
            if value not in values:
                raise ValueError(f"{field_name}={value!r} 不在允许值 {sorted(values)} 中")

    def as_dict(self) -> dict:
        return {
            "brand_stage": self.brand_stage,
            "channel_capability": self.channel_capability,
            "capital_level": self.capital_level,
            "direct_operation_capability": self.direct_operation_capability,
        }

