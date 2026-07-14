from typing import Dict, List, Optional

import pandas as pd

from ..data.loaders import DataRepository
from ..data.normalizers import normalize_brand
from ..domain.models import CompanyCapability
from ..domain.results import ChannelRecommendation


CHANNELS = ("direct_sales", "dealer", "agent", "hybrid")
CHANNEL_LABELS = {
    "direct_sales": "直营模式",
    "dealer": "经销商模式",
    "agent": "代理模式",
    "hybrid": "混合模式",
}


class ChannelStrategyEngine:
    def __init__(self, repository: Optional[DataRepository] = None) -> None:
        self.repository = repository or DataRepository()
        self.config = self.repository.load_config("engine3_rules.json")
        self.aliases = self.repository.load_config("brand_aliases.json")
        if abs(sum(self.config["feature_weights"].values()) - 1.0) > 1e-9:
            raise ValueError("Engine 3 特征权重之和必须为 1")

    @staticmethod
    def _store_roles(channel: str) -> List[dict]:
        if channel == "direct_sales":
            return [
                {"store_type": "experience_center", "role": "品牌传播、产品体验、试驾和客户教育"},
                {"store_type": "sales_center", "role": "线上线索承接、订单转化和金融方案"},
                {"store_type": "delivery_center", "role": "集中交付、服务连接和车主运营"},
            ]
        if channel == "dealer":
            return [
                {"store_type": "dealership", "role": "本地获客、销售转化、金融与置换"},
                {"store_type": "delivery_and_service", "role": "属地交付、售后和客户维护"},
            ]
        if channel == "agent":
            return [
                {"store_type": "agent_store", "role": "轻资产覆盖、统一价格下的本地销售服务"},
                {"store_type": "regional_delivery_center", "role": "区域集中交付和质量控制"},
            ]
        return [
            {"store_type": "experience_center", "role": "品牌直营体验、试驾和用户运营"},
            {"store_type": "authorized_sales_center", "role": "授权伙伴覆盖、销售转化和属地经营"},
            {"store_type": "delivery_center", "role": "统一交付标准和服务连接"},
        ]

    def _match_cases(self, product: pd.Series, city: pd.Series, channels: pd.DataFrame) -> List[dict]:
        product_brand = normalize_brand(str(product["brand"]), self.aliases)
        matches: List[dict] = []
        for _, case in channels.iterrows():
            case_brand = normalize_brand(str(case["brand"]), self.aliases)
            score = 0
            reasons = []
            if product_brand == case_brand:
                score += 50
                reasons.append("同品牌")
            if product["brand_type"] == case["brand_type"]:
                score += 15
                reasons.append("同品牌类型")
            if product["positioning"] == case["product_positioning"]:
                score += 25
                reasons.append("同产品定位")
            if city["city_tier"] == case["city_type"]:
                score += 10
                reasons.append("同城市层级")
            matches.append(
                {
                    "case_id": str(case["case_id"]),
                    "brand": str(case["brand"]),
                    "channel_model": str(case["channel_model"]),
                    "similarity_score": score,
                    "match_reasons": reasons,
                    "applicable_scenario": str(case["applicable_scenario"]),
                    "notes": str(case["notes"]),
                }
            )
        matches.sort(key=lambda item: (-item["similarity_score"], item["case_id"]))
        return matches[:3]

    def recommend(
        self,
        product: pd.Series,
        city: pd.Series,
        capability: CompanyCapability,
        channels: Optional[pd.DataFrame] = None,
    ) -> ChannelRecommendation:
        channel_cases = channels.copy() if channels is not None else self.repository.load().channels.copy()
        feature_values = {
            "positioning": str(product["positioning"]),
            "city_tier": str(city["city_tier"]),
            **capability.as_dict(),
        }
        contributions: Dict[str, Dict[str, float]] = {channel: {} for channel in CHANNELS}
        totals = {channel: 0.0 for channel in CHANNELS}
        for feature, weight in self.config["feature_weights"].items():
            value = feature_values[feature]
            feature_scores = self.config["scores"][feature][value]
            for channel in CHANNELS:
                contribution = float(feature_scores[channel]) * float(weight)
                contributions[channel][feature] = contribution
                totals[channel] += contribution

        ordered = sorted(totals.items(), key=lambda item: (-item[1], CHANNELS.index(item[0])))
        recommended, recommended_score = ordered[0]
        alternative, alternative_score = ordered[1]
        reason_labels = {
            "positioning": f"产品定位为 {product['positioning']}",
            "city_tier": f"目标城市为 {city['city_tier']}",
            "direct_operation_capability": f"直营运营能力为 {capability.direct_operation_capability}",
            "capital_level": f"资本水平为 {capability.capital_level}",
            "brand_stage": f"品牌阶段为 {capability.brand_stage}",
            "channel_capability": f"渠道管理能力为 {capability.channel_capability}",
        }
        top_reasons = sorted(
            contributions[recommended].items(), key=lambda item: (-item[1], item[0])
        )[:4]
        matched_cases = self._match_cases(product, city, channel_cases)
        exact_brand = any("同品牌" in case["match_reasons"] for case in matched_cases)
        gaps = ["渠道案例库每个品牌仅保留代表性城市层级和主门店类型，不能视为完整网络数据"]
        if not exact_brand:
            gaps.append("无同品牌渠道案例，已使用品牌类型、产品定位和城市层级回退匹配")
        if matched_cases and matched_cases[0]["channel_model"] != recommended:
            gaps.append("规则推荐与最相似案例模式不同，应由业务人员复核差异原因")

        return ChannelRecommendation(
            recommended_channel=recommended,
            recommended_score=round(recommended_score, 1),
            alternative_channel=alternative,
            alternative_score=round(alternative_score, 1),
            channel_scores={key: round(value, 1) for key, value in totals.items()},
            decision_reasons=[
                f"{reason_labels[feature]}，对{CHANNEL_LABELS[recommended]}贡献 {contribution:.1f} 分"
                for feature, contribution in top_reasons
            ],
            matched_cases=matched_cases,
            store_roles=self._store_roles(recommended),
            data_gaps=gaps,
        )

