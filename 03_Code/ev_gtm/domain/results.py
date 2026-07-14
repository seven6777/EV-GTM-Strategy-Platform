from dataclasses import asdict, dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class DimensionScore:
    name: str
    score: float
    confidence: str
    evidence: List[str] = field(default_factory=list)
    data_gaps: List[str] = field(default_factory=list)
    components: Dict[str, float] = field(default_factory=dict)

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class MarketResult:
    city_id: str
    city_name: str
    province: str
    city_tier: str
    market_score: float
    rank: int
    dimensions: Dict[str, DimensionScore]
    key_reasons: List[str]
    data_warnings: List[str]

    def as_dict(self) -> dict:
        result = asdict(self)
        result["dimensions"] = {key: value.as_dict() for key, value in self.dimensions.items()}
        return result


@dataclass(frozen=True)
class ProductFitResult:
    product_id: str
    product_name: str
    brand: str
    city_id: str
    city_name: str
    fit_score: float
    rank: int
    confidence: str
    evidence_coverage: float
    dimensions: Dict[str, DimensionScore]
    positioning_statement: str
    sales_reasons: List[str]
    data_gaps: List[str]

    def as_dict(self) -> dict:
        result = asdict(self)
        result["dimensions"] = {key: value.as_dict() for key, value in self.dimensions.items()}
        return result


@dataclass(frozen=True)
class ChannelRecommendation:
    recommended_channel: str
    recommended_score: float
    alternative_channel: str
    alternative_score: float
    channel_scores: Dict[str, float]
    decision_reasons: List[str]
    matched_cases: List[dict]
    store_roles: List[dict]
    data_gaps: List[str]

    def as_dict(self) -> dict:
        return asdict(self)

