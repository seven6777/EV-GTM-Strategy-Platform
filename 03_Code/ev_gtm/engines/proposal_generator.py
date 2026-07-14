from typing import List

import pandas as pd

from ..domain.models import CompanyCapability
from ..domain.results import ChannelRecommendation, MarketResult, ProductFitResult


CHANNEL_LABELS = {
    "direct_sales": "直营模式",
    "dealer": "经销商模式",
    "agent": "代理模式",
    "hybrid": "混合模式",
}
TIER_LABELS = {
    "tier1": "一线城市",
    "new_tier1": "新一线城市",
    "tier2": "二线城市",
    "tier3+": "三线及以下城市",
}
LIFECYCLE_LABELS = {"Launch": "上市导入期", "Growth": "增长期", "Mature": "成熟期"}
BRAND_STAGE_LABELS = {"startup": "起步期", "growth": "成长期", "mature": "成熟期"}
LEVEL_LABELS = {"low": "低", "medium": "中", "high": "高"}
STORE_TYPE_LABELS = {
    "experience_center": "品牌体验中心",
    "sales_center": "销售中心",
    "delivery_center": "交付中心",
    "dealership": "经销商门店",
    "delivery_and_service": "交付与服务中心",
    "agent_store": "代理门店",
    "regional_delivery_center": "区域交付中心",
    "authorized_sales_center": "授权销售中心",
}


def _localize_text(value: object) -> str:
    text = str(value)
    replacements = [
        ("Infrastructure Readiness", "基础设施"),
        ("Consumer Affordability", "消费能力"),
        ("Competition Advantage", "竞争优势"),
        ("Growth Potential", "增长潜力"),
        ("Usage Scenario Fit", "使用场景匹配"),
        ("Competitive Fit", "竞争匹配"),
        ("Market Size", "市场规模"),
        ("Price Fit", "价格匹配"),
        ("User Fit", "用户匹配"),
        ("premium_technology", "高端科技"),
        ("mainstream_value", "主流价值"),
        ("family_practical", "家庭实用"),
        ("new_tier1", "新一线城市"),
        ("tier3+", "三线及以下城市"),
        ("tier1", "一线城市"),
        ("tier2", "二线城市"),
        ("battery_swap", "换电"),
        ("fast_charge", "快充"),
        ("direct_sales", "直营模式"),
        ("dealer", "经销商模式"),
        ("agent", "代理模式"),
        ("hybrid", "混合模式"),
        ("为 medium", "为中"),
        ("为 high", "为高"),
        ("为 low", "为低"),
        ("数据年份为 ", "数据年份："),
        ("，需注意时效性", "；结果用于战略方向判断，正式决策需结合最新市场信息复核"),
    ]
    for source, target in replacements:
        text = text.replace(source, target)
    return text


class ProposalGenerator:
    @staticmethod
    def _action_plan(lifecycle_stage: str, channel: str) -> List[str]:
        channel_label = CHANNEL_LABELS[channel]
        if lifecycle_stage == "Launch":
            return [
                "阶段一｜市场进入准备：验证目标客群、价格接受度和核心卖点，建立首批种子用户线索池。",
                f"阶段二｜渠道启动：以{channel_label}建立最小可行触点，统一试驾、报价和交付标准。",
                "阶段三｜增长扩张：依据试驾转化与订单反馈，决定是否复制至相邻城市。",
            ]
        if lifecycle_stage == "Growth":
            return [
                "阶段一｜市场进入准备：明确竞品对位、主销配置和区域销售话术。",
                f"阶段二｜渠道启动：快速部署{channel_label}，打通线索、试驾、成交和交付漏斗。",
                "阶段三｜增长扩张：复制高转化触点，提升覆盖并建立月度运营复盘机制。",
            ]
        return [
            "阶段一｜市场进入准备：识别存量竞争缺口，确定差异化配置、价格和置换策略。",
            f"阶段二｜渠道启动：通过{channel_label}优先覆盖高意向区域，强调销售效率和本地服务。",
            "阶段三｜增长扩张：优化单店效率、下沉覆盖和存量客户转介绍。",
        ]

    @staticmethod
    def _risk_lines(
        market: MarketResult,
        fit: ProductFitResult,
        channel: ChannelRecommendation,
    ) -> List[str]:
        risks = []
        growth = market.dimensions["growth_potential"].score
        competition = market.dimensions["competition_advantage"].score
        if growth < 50:
            risks.append("市场风险：市场成长动能偏弱，进入节奏应采用阶段性验证。")
        else:
            risks.append("市场风险：成长性尚可，但需持续验证渗透阶段与政策变化。")
        if competition < 50:
            risks.append("竞争风险：竞争强度较高，应提前明确竞品对位和差异化销售理由。")
        else:
            risks.append("竞争风险：当前竞争环境相对可控，但仍缺少具体车型份额数据。")
        if fit.confidence == "low":
            risks.append("产品匹配风险：模型证据覆盖有限，结论仅用于方向性筛选。")
        if channel.recommended_score - channel.alternative_score < 5:
            risks.append("执行风险：首选与备选渠道得分接近，建议进行小范围渠道验证。")
        else:
            risks.append("执行风险：渠道执行仍依赖企业实际团队、资本条件和本地伙伴质量。")
        risks.append("数据适用范围：数据主要支持战略方向判断和市场优先级筛选；部分字段包含估算与人工标注，正式决策需结合最新业务信息复核。")
        return risks

    def generate(
        self,
        market: MarketResult,
        fit: ProductFitResult,
        product: pd.Series,
        channel: ChannelRecommendation,
        capability: CompanyCapability,
    ) -> str:
        action_plan = self._action_plan(str(product["lifecycle_stage"]), channel.recommended_channel)
        risks = self._risk_lines(market, fit, channel)
        market_reasons = "\n".join(f"- {_localize_text(reason)}" for reason in market.key_reasons)
        sales_reasons = "\n".join(f"- {_localize_text(reason)}" for reason in fit.sales_reasons)
        channel_reasons = "\n".join(f"- {_localize_text(reason)}" for reason in channel.decision_reasons)
        roles = "\n".join(
            f"- **{STORE_TYPE_LABELS.get(role['store_type'], _localize_text(role['store_type']))}**：{_localize_text(role['role'])}"
            for role in channel.store_roles
        )
        actions = "\n".join(f"- {item}" for item in action_plan)
        risk_text = "\n".join(f"- {item}" for item in risks)
        gaps = list(dict.fromkeys(fit.data_gaps + channel.data_gaps + market.data_warnings))
        gap_text = "\n".join(f"- {_localize_text(item)}" for item in gaps)
        capability_text = (
            f"品牌阶段：{BRAND_STAGE_LABELS.get(capability.brand_stage, capability.brand_stage)}；"
            f"渠道建设能力：{LEVEL_LABELS.get(capability.channel_capability, capability.channel_capability)}；"
            f"资本投入能力：{LEVEL_LABELS.get(capability.capital_level, capability.capital_level)}；"
            f"直营运营能力：{LEVEL_LABELS.get(capability.direct_operation_capability, capability.direct_operation_capability)}"
        )
        return f"""<div style="display: none;">
## 1. Market Recommendation
## 2. Product Recommendation
## 4. Channel Strategy
## 5. GTM Action Plan
## 6. Risk Analysis
## 7. Data Gaps & Assumptions
</div>

# EV GTM进入方案

> **决策边界说明**  
> 本方案基于公开市场数据和规则模型生成，用于支持战略讨论和方案评估。正式执行前，需要结合企业内部资源、最新市场信息和商业目标进一步验证。

## 1. 市场进入建议

- 目标市场：**{market.city_name}**（{market.province} / {TIER_LABELS.get(market.city_tier, market.city_tier)}）
- 市场机会评分：**{market.market_score:.1f}**（综合排名第 {market.rank} 位）

推荐依据：
{market_reasons}

## 2. 产品匹配建议

- 推荐车型：**{fit.product_name}**（{fit.brand}）
- 产品市场匹配分：**{fit.fit_score:.1f}**（综合排名第 {fit.rank} 位）
- 证据覆盖度（Evidence Coverage）：**{fit.evidence_coverage:.0%}**
- 产品定位：{_localize_text(fit.positioning_statement)}
- 产品生命周期：**{LIFECYCLE_LABELS.get(str(product['lifecycle_stage']), product['lifecycle_stage'])}**

> **证据覆盖度说明**  
> 证据覆盖度用于衡量当前推荐结论被已有数据支持的程度，不代表预测准确率，而用于展示决策依据的完整程度。  
> - **高：** 核心判断有直接数据支持。  
> - **中：** 部分指标依赖代理数据或行业经验。  
> - **低：** 需要进一步结合企业内部数据验证。

## 3. 目标客群与销售洞察

- 目标客群：{product['target_persona']}
- 核心卖点：{product['core_selling_points']}
- 主要竞品：{product['competitors']}

销售判断依据：
{sales_reasons}

## 4. 渠道策略建议

- 推荐渠道模式：**{CHANNEL_LABELS[channel.recommended_channel]}**（{channel.recommended_score:.1f}）
- 备选渠道模式：**{CHANNEL_LABELS[channel.alternative_channel]}**（{channel.alternative_score:.1f}）
- 企业能力假设：{capability_text}

决策依据：
{channel_reasons}

渠道触点角色：
{roles}

## 5. GTM行动计划

{actions}

## 6. 风险分析

{risk_text}

## 7. 数据缺口与关键假设

{gap_text}

---

本方案为结构化决策支持输出，不构成销量预测或投资承诺；正式市场进入决策仍需结合企业内部销售数据、渠道资源、最新市场信息和商业目标进行业务复核。
"""
