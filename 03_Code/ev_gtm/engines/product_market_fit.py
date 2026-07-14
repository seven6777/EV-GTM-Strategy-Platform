from typing import Dict, List, Optional

import pandas as pd

from ..data.loaders import DataRepository
from ..data.normalizers import clamp, percentile_score
from ..domain.results import DimensionScore, ProductFitResult


POSITIONING_LABELS = {
    "premium_technology": "高端科技",
    "mainstream_value": "主流价值",
    "family_practical": "家庭实用",
}


class ProductMarketFitEngine:
    def __init__(self, repository: Optional[DataRepository] = None) -> None:
        self.repository = repository or DataRepository()
        self.config = self.repository.load_config("engine2_rules.json")
        if abs(sum(self.config["weights"].values()) - 1.0) > 1e-9:
            raise ValueError("Engine 2 权重之和必须为 1")

    @staticmethod
    def _range_score(powertrain: str, range_km: float) -> float:
        if powertrain == "BEV":
            if range_km >= 600:
                return 100.0
            if range_km >= 450:
                return 85.0
            if range_km >= 300:
                return 70.0
            return 50.0
        if range_km >= 200:
            return 100.0
        if range_km >= 100:
            return 80.0
        return 60.0

    @staticmethod
    def _overall_confidence(coverage: float) -> str:
        if coverage >= 0.85:
            return "high"
        if coverage >= 0.60:
            return "medium"
        return "low"

    def rank_for_market(
        self,
        city_id: str,
        markets: Optional[pd.DataFrame] = None,
        products: Optional[pd.DataFrame] = None,
    ) -> List[ProductFitResult]:
        bundle = self.repository.load()
        market_frame = markets.copy() if markets is not None else bundle.markets.copy()
        product_frame = products.copy() if products is not None else bundle.products.copy()
        matched = market_frame[market_frame["city_id"] == city_id]
        if matched.empty:
            raise KeyError(f"未找到城市 {city_id}")
        city = matched.iloc[0]

        market_frame["income_score"] = percentile_score(market_frame["income_per_capita"])
        city_income_score = float(market_frame.loc[market_frame["city_id"] == city_id, "income_score"].iloc[0])
        product_frame["price_midpoint"] = (
            product_frame["price_min"].astype(float) + product_frame["price_max"].astype(float)
        ) / 2.0
        product_frame["price_score"] = percentile_score(product_frame["price_midpoint"])
        market_frame["competition_presence_score"] = percentile_score(
            market_frame["competitor_presence"], higher_is_better=False
        )
        competition_presence_score = float(
            market_frame.loc[market_frame["city_id"] == city_id, "competition_presence_score"].iloc[0]
        )
        density_inverse = {"high": 25.0, "med": 60.0, "low": 100.0}
        weights = self.config["weights"]
        confidence_values = self.config["confidence_values"]

        preliminary: List[ProductFitResult] = []
        for _, product in product_frame.iterrows():
            # Directional compatibility: a market's relative purchasing power should align with
            # the product's relative price position. This avoids automatically favoring the
            # cheapest vehicle in every city.
            price_score = clamp(100.0 - abs(city_income_score - float(product["price_score"])))
            price_dimension = DimensionScore(
                name="Price Fit",
                score=round(price_score, 1),
                confidence="medium",
                evidence=[
                    f"城市收入百分位得分 {city_income_score:.1f}",
                    f"产品价格中位数 {product['price_midpoint']:.2f} 万元，价格百分位得分 {product['price_score']:.1f}",
                    "Price Fit 按收入位置与价格位置的接近度计算",
                ],
                data_gaps=["缺少家庭收入、购车预算和价格带销量分布"],
                components={"income_percentile": city_income_score, "price_percentile": float(product["price_score"])},
            )

            user_base = float(self.config["user_fit"][product["positioning"]][city["city_tier"]])
            if product["positioning"] == "premium_technology":
                user_base += (city_income_score - 50.0) * 0.20
            elif product["positioning"] == "family_practical":
                user_base += (city_income_score - 50.0) * 0.05
            user_score = clamp(user_base)
            user_dimension = DimensionScore(
                name="User Fit",
                score=round(user_score, 1),
                confidence="low",
                evidence=[
                    f"产品定位 {product['positioning']} 与城市层级 {city['city_tier']} 的规则匹配",
                    f"目标人群：{product['target_persona']}",
                ],
                data_gaps=["缺少城市级年龄、家庭结构、职业与用户偏好数据"],
                components={"positioning_city_tier_rule": round(user_score, 1)},
            )

            infra_level = str(city["charging_infrastructure_level"])
            if product["charging_type"] == "battery_swap":
                infrastructure_score = float(self.config["battery_swap_infrastructure"][infra_level])
            else:
                infrastructure_score = float(
                    self.config["powertrain_infrastructure"][product["powertrain"]][infra_level]
                )
            range_score = self._range_score(str(product["powertrain"]), float(product["range_km"]))
            usage_score = infrastructure_score * 0.75 + range_score * 0.25
            usage_dimension = DimensionScore(
                name="Usage Scenario Fit",
                score=round(usage_score, 1),
                confidence="medium",
                evidence=[
                    f"{product['powertrain']} / {product['charging_type']} 对应基建等级 {infra_level}",
                    f"标称续航 {product['range_km']} km",
                ],
                data_gaps=["缺少城市级通勤距离、气候、车型细分需求和实际补能设施数量"],
                components={"infrastructure_match": infrastructure_score, "range_adequacy": range_score},
            )

            competition_config = self.config["competition_weights"]
            density_score = density_inverse[str(city["competitor_density"])]
            competitive_score = (
                competition_presence_score * competition_config["presence"]
                + density_score * competition_config["density"]
            )
            competitive_dimension = DimensionScore(
                name="Competitive Fit",
                score=round(competitive_score, 1),
                confidence="low",
                evidence=[
                    f"城市竞品品牌数 {city['competitor_presence']}，反向百分位得分 {competition_presence_score:.1f}",
                    f"竞争密度 {city['competitor_density']}",
                    f"产品声明竞品：{product['competitors']}",
                ],
                data_gaps=["缺少城市级具体竞品车型销量、价格、门店覆盖和份额"],
                components={"competitor_presence_inverse": competition_presence_score, "density_inverse": density_score},
            )

            dimensions: Dict[str, DimensionScore] = {
                "price_fit": price_dimension,
                "user_fit": user_dimension,
                "usage_fit": usage_dimension,
                "competitive_fit": competitive_dimension,
            }
            fit_score = sum(dimensions[name].score * weight for name, weight in weights.items())
            coverage = sum(confidence_values[dimensions[name].confidence] * weight for name, weight in weights.items())
            all_gaps = list(dict.fromkeys(gap for item in dimensions.values() for gap in item.data_gaps))
            top_dimensions = sorted(dimensions.values(), key=lambda item: item.score, reverse=True)[:2]
            positioning = POSITIONING_LABELS.get(str(product["positioning"]), str(product["positioning"]))
            preliminary.append(
                ProductFitResult(
                    product_id=str(product["product_id"]),
                    product_name=str(product["product_name"]),
                    brand=str(product["brand"]),
                    city_id=str(city["city_id"]),
                    city_name=str(city["city_name"]),
                    fit_score=round(float(fit_score), 1),
                    rank=0,
                    confidence=self._overall_confidence(coverage),
                    evidence_coverage=round(float(coverage), 2),
                    dimensions=dimensions,
                    positioning_statement=(
                        f"{product['product_name']} 以{positioning}定位进入{city['city_name']}，"
                        f"当前模型判断为方向性适配，重点依据购买力、城市层级与补能条件。"
                    ),
                    sales_reasons=[f"{item.name} 得分 {item.score:.1f}" for item in top_dimensions],
                    data_gaps=all_gaps,
                )
            )

        preliminary.sort(key=lambda item: (-item.fit_score, item.product_id))
        return [
            ProductFitResult(**{**item.__dict__, "rank": index + 1})
            for index, item in enumerate(preliminary)
        ]
