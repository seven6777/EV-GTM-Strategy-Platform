from dataclasses import dataclass, field
from typing import Dict, List

import pandas as pd


class DataValidationError(ValueError):
    """Raised when source data cannot safely enter the decision engines."""


@dataclass(frozen=True)
class ValidationReport:
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    row_counts: Dict[str, int] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        return not self.errors

    def raise_for_errors(self) -> None:
        if self.errors:
            raise DataValidationError("数据校验失败：\n- " + "\n- ".join(self.errors))


MARKET_FIELDS = [
    "city_id", "city_name", "province", "city_tier", "population", "GDP",
    "income_per_capita", "auto_sales_volume", "vehicle_ownership",
    "NEV_penetration_rate", "NEV_growth_rate", "charging_infrastructure_level",
    "policy_environment", "competitor_presence", "competitor_density",
    "data_year", "data_source", "is_estimated",
]
PRODUCT_FIELDS = [
    "product_id", "product_name", "brand", "brand_type", "price_range",
    "price_min", "price_max", "vehicle_segment", "powertrain", "range_km",
    "charging_type", "positioning", "target_persona", "core_selling_points",
    "competitors", "lifecycle_stage", "data_year", "data_source", "is_estimated",
]
CHANNEL_FIELDS = [
    "case_id", "brand", "brand_type", "channel_model", "store_type", "city_type",
    "product_positioning", "applicable_scenario", "notes", "data_year",
    "data_source", "is_estimated",
]

ENUMS = {
    "city_tier": {"tier1", "new_tier1", "tier2", "tier3+"},
    "city_type": {"tier1", "new_tier1", "tier2", "tier3+"},
    "charging_infrastructure_level": {"high", "med", "low"},
    "policy_environment": {"high", "med", "low"},
    "competitor_density": {"high", "med", "low"},
    "vehicle_segment": {"SUV", "Sedan", "MPV"},
    "powertrain": {"BEV", "PHEV", "EREV"},
    "charging_type": {"fast_charge", "battery_swap"},
    "positioning": {"premium_technology", "mainstream_value", "family_practical"},
    "product_positioning": {"premium_technology", "mainstream_value", "family_practical"},
    "lifecycle_stage": {"Launch", "Growth", "Mature"},
    "brand_type": {"新势力", "自主传统", "合资", "外资"},
    "channel_model": {"direct_sales", "dealer", "agent", "hybrid"},
    "store_type": {"experience_center", "delivery_center", "dealership"},
}


def _validate_table(
    label: str,
    df: pd.DataFrame,
    required_fields: List[str],
    primary_key: str,
    errors: List[str],
) -> None:
    missing = [field for field in required_fields if field not in df.columns]
    extra = [field for field in df.columns if field not in required_fields]
    if missing:
        errors.append(f"{label} 缺少字段：{missing}")
        return
    if extra:
        errors.append(f"{label} 出现未定义字段：{extra}")
    if df.empty:
        errors.append(f"{label} 没有数据行")
        return
    null_fields = [field for field in required_fields if df[field].isna().any()]
    if null_fields:
        errors.append(f"{label} 存在空值字段：{null_fields}")
    duplicated = df.loc[df[primary_key].duplicated(), primary_key].astype(str).tolist()
    if duplicated:
        errors.append(f"{label} 主键 {primary_key} 重复：{duplicated}")
    for field_name, allowed in ENUMS.items():
        if field_name not in df.columns:
            continue
        actual = set(df[field_name].dropna().astype(str).str.strip())
        invalid = sorted(actual - allowed)
        if invalid:
            errors.append(f"{label}.{field_name} 含非法枚举：{invalid}")


def validate_data(markets: pd.DataFrame, products: pd.DataFrame, channels: pd.DataFrame) -> ValidationReport:
    errors: List[str] = []
    warnings: List[str] = []
    _validate_table("Market", markets, MARKET_FIELDS, "city_id", errors)
    _validate_table("Product", products, PRODUCT_FIELDS, "product_id", errors)
    _validate_table("Channel", channels, CHANNEL_FIELDS, "case_id", errors)

    if not errors:
        if not markets["NEV_penetration_rate"].between(0, 100).all():
            errors.append("Market.NEV_penetration_rate 必须位于 0–100")
        if not (products["price_min"] <= products["price_max"]).all():
            errors.append("Product 存在 price_min > price_max")
        if not markets["is_estimated"].isin([0, 1]).all():
            errors.append("Market.is_estimated 只能为 0/1")
        if not products["is_estimated"].isin([0, 1]).all():
            errors.append("Product.is_estimated 只能为 0/1")
        if not channels["is_estimated"].isin([0, 1]).all():
            errors.append("Channel.is_estimated 只能为 0/1")

        for label, frame in (("Market", markets), ("Product", products), ("Channel", channels)):
            estimated_share = float(frame["is_estimated"].mean())
            if estimated_share > 0:
                warnings.append(f"{label} 有 {estimated_share:.0%} 记录包含估算或人工标注数据")
        if markets["data_year"].nunique() == 1:
            warnings.append(f"Market 数据年份为 {int(markets['data_year'].iloc[0])}，结果需结合数据时效理解")

    return ValidationReport(
        errors=errors,
        warnings=warnings,
        row_counts={"markets": len(markets), "products": len(products), "channels": len(channels)},
    )

