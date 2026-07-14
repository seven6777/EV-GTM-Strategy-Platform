from typing import Dict, List, Optional

import pandas as pd

from ..data.loaders import DataRepository
from ..data.normalizers import penetration_stage, percentile_score
from ..domain.results import DimensionScore, MarketResult


DIMENSION_LABELS = {
    "market_size": "Market Size",
    "growth_potential": "Growth Potential",
    "consumer_affordability": "Consumer Affordability",
    "infrastructure_readiness": "Infrastructure Readiness",
    "competition_advantage": "Competition Advantage",
}


class MarketRankingEngine:
    def __init__(self, repository: Optional[DataRepository] = None) -> None:
        self.repository = repository or DataRepository()
        self.config = self.repository.load_config("engine1_scoring.json")
        self._validate_config()

    def _validate_config(self) -> None:
        if abs(sum(self.config["top_weights"].values()) - 1.0) > 1e-9:
            raise ValueError("Engine 1 顶层权重之和必须为 1")
        for name, weights in self.config["internal_weights"].items():
            if abs(sum(weights.values()) - 1.0) > 1e-9:
                raise ValueError(f"Engine 1 {name} 内部权重之和必须为 1")

    def _prepare_scores(self, markets: pd.DataFrame) -> pd.DataFrame:
        frame = markets.copy()
        frame["gdp_per_capita"] = frame["GDP"].astype(float) * 10000.0 / frame["population"].astype(float)
        positive_fields = [
            "population", "auto_sales_volume", "vehicle_ownership", "NEV_growth_rate",
            "income_per_capita", "gdp_per_capita",
        ]
        for field in positive_fields:
            frame[f"{field}__score"] = percentile_score(frame[field], higher_is_better=True)
        frame["competitor_presence__score"] = percentile_score(
            frame["competitor_presence"], higher_is_better=False
        )
        level_scores = self.config["level_scores"]
        frame["infrastructure__score"] = frame["charging_infrastructure_level"].map(level_scores).astype(float)
        frame["policy_environment__score"] = frame["policy_environment"].map(level_scores).astype(float)
        frame["competitor_density__score"] = frame["competitor_density"].map(level_scores).astype(float)
        stages = frame["NEV_penetration_rate"].apply(
            lambda value: penetration_stage(float(value), self.config["penetration_stages"])
        )
        frame["penetration_stage"] = stages.map(lambda item: item[0])
        frame["penetration_stage__score"] = stages.map(lambda item: item[1])
        return frame

    @staticmethod
    def _weighted_score(row: pd.Series, mapping: Dict[str, float]) -> float:
        return sum(float(row[f"{field}__score"]) * weight for field, weight in mapping.items())

    def rank(
        self,
        markets: Optional[pd.DataFrame] = None,
        city_tiers: Optional[List[str]] = None,
        provinces: Optional[List[str]] = None,
    ) -> List[MarketResult]:
        source = markets.copy() if markets is not None else self.repository.load().markets.copy()
        if source.empty:
            return []

        frame = self._prepare_scores(source.reset_index(drop=True))
        internal = self.config["internal_weights"]
        frame["market_size"] = frame.apply(
            lambda row: self._weighted_score(row, internal["market_size"]), axis=1
        )
        frame["growth_potential"] = frame.apply(
            lambda row: self._weighted_score(row, internal["growth_potential"]), axis=1
        )
        frame["consumer_affordability"] = frame.apply(
            lambda row: self._weighted_score(row, internal["consumer_affordability"]), axis=1
        )
        frame["infrastructure_readiness"] = frame["infrastructure__score"]
        frame["competition_advantage"] = frame.apply(
            lambda row: self._weighted_score(row, internal["competition_advantage"]), axis=1
        )
        top_weights = self.config["top_weights"]
        frame["market_score"] = sum(frame[name] * weight for name, weight in top_weights.items())
        # Filters affect the candidate view, not the normalization baseline. This keeps a city's
        # score stable when the user changes UI filters.
        if city_tiers:
            frame = frame[frame["city_tier"].isin(city_tiers)]
        if provinces:
            frame = frame[frame["province"].isin(provinces)]
        if frame.empty:
            return []
        frame = frame.sort_values(["market_score", "city_id"], ascending=[False, True]).reset_index(drop=True)

        results: List[MarketResult] = []
        for index, row in frame.iterrows():
            confidence = "medium" if int(row["is_estimated"]) else "high"
            dimensions = {
                "market_size": DimensionScore(
                    name=DIMENSION_LABELS["market_size"],
                    score=round(float(row["market_size"]), 1),
                    confidence=confidence,
                    evidence=[
                        f"汽车销量 {row['auto_sales_volume']} 万辆",
                        f"汽车保有量 {row['vehicle_ownership']} 万辆",
                        f"常住人口 {row['population']} 万人",
                    ],
                    components={
                        field: round(float(row[f"{field}__score"]), 1)
                        for field in internal["market_size"]
                    },
                ),
                "growth_potential": DimensionScore(
                    name=DIMENSION_LABELS["growth_potential"],
                    score=round(float(row["growth_potential"]), 1),
                    confidence=confidence,
                    evidence=[
                        f"NEV 增长率 {row['NEV_growth_rate']}%",
                        f"NEV 渗透率 {row['NEV_penetration_rate']}%，阶段={row['penetration_stage']}",
                        f"政策环境 {row['policy_environment']}",
                    ],
                    components={
                        field: round(float(row[f"{field}__score"]), 1)
                        for field in internal["growth_potential"]
                    },
                ),
                "consumer_affordability": DimensionScore(
                    name=DIMENSION_LABELS["consumer_affordability"],
                    score=round(float(row["consumer_affordability"]), 1),
                    confidence=confidence,
                    evidence=[
                        f"人均可支配收入 {row['income_per_capita']:,.0f} 元",
                        f"派生人均 GDP {row['gdp_per_capita']:,.0f} 元",
                    ],
                    components={
                        field: round(float(row[f"{field}__score"]), 1)
                        for field in internal["consumer_affordability"]
                    },
                ),
                "infrastructure_readiness": DimensionScore(
                    name=DIMENSION_LABELS["infrastructure_readiness"],
                    score=round(float(row["infrastructure_readiness"]), 1),
                    confidence=confidence,
                    evidence=[f"充电基础设施等级 {row['charging_infrastructure_level']}"],
                    components={"charging_infrastructure_level": round(float(row["infrastructure__score"]), 1)},
                ),
                "competition_advantage": DimensionScore(
                    name=DIMENSION_LABELS["competition_advantage"],
                    score=round(float(row["competition_advantage"]), 1),
                    confidence=confidence,
                    evidence=[
                        f"已进入竞品品牌 {row['competitor_presence']} 个",
                        f"竞争密度 {row['competitor_density']}（反向计分）",
                    ],
                    components={
                        field: round(float(row[f"{field}__score"]), 1)
                        for field in internal["competition_advantage"]
                    },
                ),
            }
            top_dimensions = sorted(dimensions.values(), key=lambda item: item.score, reverse=True)[:2]
            warnings = []
            if int(row["is_estimated"]):
                warnings.append("该城市记录包含估算或分级替代数据")
            if int(row["data_year"]) < 2025:
                warnings.append(f"数据年份为 {int(row['data_year'])}，需注意时效性")
            results.append(
                MarketResult(
                    city_id=str(row["city_id"]),
                    city_name=str(row["city_name"]),
                    province=str(row["province"]),
                    city_tier=str(row["city_tier"]),
                    market_score=round(float(row["market_score"]), 1),
                    rank=index + 1,
                    dimensions=dimensions,
                    key_reasons=[f"{item.name} 得分 {item.score:.1f}" for item in top_dimensions],
                    data_warnings=warnings,
                )
            )
        return results
